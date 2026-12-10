"""Speak lines with Kokoro and report when each word is said.

Runs inside the voice environment (Python 3.12 + kokoro), not the system Python
that runs `aso`, so nothing here imports the rest of the package.

    python voice.py <out_dir> <voice>   < lines.json   -> out_dir/<n>.wav, out_dir/voice.json
"""
import json, pathlib, sys

RATE = 24000


def words(chars):
    """[(char, start, end)] -> [[word, start, end]], split on whitespace."""
    out, fresh = [], True
    for ch, a, b in chars:
        if ch.isspace():
            fresh = True
        elif fresh:
            out.append([ch, a, b])
            fresh = False
        else:
            out[-1][0] += ch
            out[-1][2] = b
    return out


def shared(text, phonemes, frames):
    """Word times for the languages Kokoro gives none for, from how long it held each sound.

    frames: one length per sound, plus a pause at each end; 40 to the second."""
    said, groups = text.split(), phonemes.split()
    ends = [0]
    for f in frames:
        ends.append(ends[-1] + f)
    if len(groups) == len(said) and len(frames) == len(phonemes) + 2 and " ".join(groups) == phonemes:
        spots, at = [], 1
        for g in groups:
            spots.append((ends[at], ends[at + len(g)]))
            at += len(g) + 1
    else:               # shortcut: numbers and joined words do not line up, so share the time out by length
        start, room, total, done = ends[1], ends[-2] - ends[1], float(sum(map(len, said))), 0
        spots = []
        for w in said:
            spots.append((start + room * done / total, start + room * (done + len(w)) / total))
            done += len(w)
    return [[w, a / 40.0, b / 40.0] for w, (a, b) in zip(said, spots)]


def sayable(phonemes, tokens, known):
    """Leave out what Kokoro has no sound for ("¿", "[", a lone "·") before it counts: each would shift the words after it."""
    for t in tokens or ():
        t.phonemes = "".join(p for p in t.phonemes or "" if p in known)
        if not t.phonemes:
            t.text, t.whitespace = t.text + t.whitespace, ""
    return "".join(p for p in phonemes if p in known), tokens


def speak(pipe, text, voice):
    """-> (samples, words). Punctuation carries no time of its own, so it takes the previous word's end."""
    import numpy as np
    audio, chars, others, offset, last = [], [], [], 0.0, 0.0
    for r in pipe(text, voice=voice):
        if r.tokens is None:
            others += [[w, offset + a, offset + b] for w, a, b in shared(r.graphemes, r.phonemes, r.pred_dur.tolist())]
        for t in r.tokens or ():
            a = last if t.start_ts is None else offset + t.start_ts
            last = a if t.end_ts is None else offset + t.end_ts
            chars += [(ch, a, last) for ch in t.text + t.whitespace]
        audio.append(r.audio.numpy())
        offset += len(audio[-1]) / RATE
    return np.concatenate(audio), others or words(chars)


def main():
    import soundfile
    from kokoro import KPipeline
    out, voice = pathlib.Path(sys.argv[1]), sys.argv[2]
    pipe = KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M", device="cpu")
    g2p = pipe.g2p
    pipe.g2p = lambda text: sayable(*g2p(text), pipe.model.vocab)
    clips = []
    for i, text in enumerate(json.load(sys.stdin)):
        samples, timed = speak(pipe, text, voice)
        wav = out / ("%d.wav" % i)
        soundfile.write(str(wav), samples, RATE)
        clips.append({"wav": str(wav), "seconds": len(samples) / RATE, "words": timed})
    (out / "voice.json").write_text(json.dumps(clips))


if __name__ == "__main__":
    main()
