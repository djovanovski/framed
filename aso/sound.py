"""Music and sound effects for the videos, made here from sine waves and noise: nothing to download, nothing to license.

One tune (I V vi IV, in C), played three ways, one for each tone:
calm     slow, a soft pad and a few plucked notes
playful  plucked notes in eighths, a bass and a light beat
bold     faster, a pad, a bass in eighths, a kick on every beat, claps and hi-hats

The effects follow the picture: a whoosh when a scene comes in, a pop when a part of the screen jumps out, a last sound for the end card.
"""
import array, math, random, wave

RATE = 24000        # a bed under the voice, so this is plenty, and it keeps plain Python fast
TONES = ("calm", "playful", "bold")
EFFECTS = ("whoosh", "pop", "end")     # when a screen comes in, when a part jumps out, on the end card
BPM = {"calm": 76, "playful": 108, "bold": 124}
CHORDS = [(48, 60, 64, 67), (43, 59, 62, 67), (45, 60, 64, 69), (41, 60, 65, 69)]      # a bass note, then three


def hz(note):
    return 440 * 2 ** ((note - 69) / 12.0)


def seconds_of(n):
    return n / float(RATE)


def pluck(note, length, decay=7.0):
    w = 2 * math.pi * hz(note) / RATE
    return [(math.sin(w * i) + .4 * math.sin(2 * w * i) + .12 * math.sin(3 * w * i)) * min(1, i / 120.0) * math.exp(-decay * i / RATE)
            for i in range(int(length * RATE))]


def pad(notes, length):
    ws = [2 * math.pi * hz(n) * d / RATE for n in notes for d in (.9975, 1.0025)]
    n, edge = int(length * RATE), .35 * RATE
    return [sum(math.sin(w * i) for w in ws) / len(ws) * min(1, i / edge, (n - i) / edge) for i in range(n)]


def bass(note, length):
    w = 2 * math.pi * hz(note) / RATE
    return [(math.sin(w * i) + .3 * math.sin(2 * w * i)) * min(1, i / 80.0) * math.exp(-4 * i / RATE) for i in range(int(length * RATE))]


def kick():
    out, phase = [], 0.0
    for i in range(int(.3 * RATE)):
        phase += 2 * math.pi * (45 + 75 * math.exp(-i / (.03 * RATE))) / RATE
        out.append(math.sin(phase) * math.exp(-i / (.09 * RATE)))
    return out


def noise(length, decay, seed):
    rnd, last, out = random.Random(seed), 0.0, []
    for i in range(int(length * RATE)):
        x = rnd.uniform(-1, 1)
        out.append((x - last) * math.exp(-decay * i / RATE))      # x - last: only the bright part
        last = x
    return out


def whoosh(length=.42, seed=1):
    """Noise that swells and fades while it gets brighter and darker again."""
    rnd, low, out, n = random.Random(seed), 0.0, [], int(length * RATE)
    for i in range(n):
        p = i / float(n)
        low += (.03 + .35 * math.sin(math.pi * p)) * (rnd.uniform(-1, 1) - low)
        out.append(low * math.sin(math.pi * p) ** 2)
    return out


def pop():
    out, phase = [], 0.0
    for i in range(int(.12 * RATE)):
        phase += 2 * math.pi * (350 + 650 * math.exp(-i / (.02 * RATE))) / RATE
        out.append(math.sin(phase) * math.exp(-i / (.025 * RATE)))
    return out


def chime():
    return [sum(math.sin(2 * math.pi * hz(n) * i / RATE) * math.exp(-(2.5 + k) * i / RATE) for k, n in enumerate((88, 95, 100))) / 3
            * min(1, i / 60.0) for i in range(int(1.6 * RATE))]


def add(into, part, at, gain=1.0):
    start = int(at * RATE)
    for k, v in enumerate(part[:max(0, len(into) - start)]):
        if start + k >= 0:
            into[start + k] += v * gain


def music(length, tone):
    out, beat = [0.0] * int(length * RATE), 60.0 / BPM[tone]
    made = {}

    def once(key, make):        # the same note sounds many times: make it once
        if key not in made:
            made[key] = make()
        return made[key]

    bars = int(length / (4 * beat)) + 1
    for b in range(bars):
        start, (low, *chord) = b * 4 * beat, CHORDS[b % len(CHORDS)]
        if tone != "playful":
            add(out, once(("pad", low), lambda: pad(chord, 4 * beat)), start, .5 if tone == "calm" else .3)
        steps = 4 if tone == "calm" else 8
        for s in range(steps):
            at = start + s * 4 * beat / steps
            if tone == "calm":
                if s % 2 == 0:
                    n = chord[s // 2 % 3] + 12
                    add(out, once(("pluck", n), lambda: pluck(n, 2 * beat, 3)), at, .22)
            elif tone == "playful":
                n = (chord + [c + 12 for c in chord])[(s * 2) % 6]
                add(out, once(("pluck", n), lambda: pluck(n, beat)), at, .3)
                if s % 4 == 0:
                    add(out, once(("bass", low), lambda: bass(low, 2 * beat)), at, .5)
                    add(out, once("kick", kick), at, .55)
                if s % 2:
                    add(out, once("hat", lambda: noise(.05, 70, 2)), at, .1)
            else:
                add(out, once(("bass", low), lambda: bass(low, beat / 2)), at, .5)
                if s % 2 == 0:
                    add(out, once("kick", kick), at, .8)
                if s in (2, 6):
                    add(out, once("clap", lambda: noise(.18, 22, 3)), at, .35)
                add(out, once("hat", lambda: noise(.05, 70, 2)), at, .09 if s % 2 else .05)
    return out


def effects(length, hits, tone):
    """`hits`: [(second, "whoosh" | "pop" | "end")]."""
    out = [0.0] * int(length * RATE)
    soft = .5 if tone == "calm" else 1.0
    for at, what in hits:
        if what == "whoosh":
            add(out, whoosh(seed=int(at * 100)), at - .21, .8 * soft)
        elif what == "pop" and tone != "calm":
            add(out, pop(), at, .7)
        elif what == "end":
            add(out, chime() if tone != "bold" else kick(), at, .7 if tone != "bold" else 1.0)
    return out


def write(path, samples, peak):
    """16-bit mono WAV, as loud as `peak` at most, faded in and out so it never clicks."""
    top = max(1e-9, max(abs(v) for v in samples) if samples else 1)
    n, fade = len(samples), int(1.2 * RATE)
    pcm = array.array("h", (int(32767 * peak * v / top * min(1, i / 240.0, (n - i) / float(fade))) for i, v in enumerate(samples)))
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(pcm.tobytes())
