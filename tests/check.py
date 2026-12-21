"""python3 tests/check.py -- headline text, slide picking, word timing and page layout. No voice or render needed."""
import array, itertools, json, math, os, pathlib, re, struct, sys, tempfile, types, wave
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from aso import banners, chrome, config, panorama, preview, rawstore, ribbon, shots, snap, sound, video, voice


def refuses(run):
    try:
        run()
    except SystemExit:
        return True
    return False


assert video.spoken("Log *feeds, sleep & diapers* in seconds") == "Log feeds, sleep and diapers in seconds."
assert video.spoken("Track *pumping*,\neach side") == "Track pumping, each side."
assert video.spoken("*Hard night?*") == "Hard night?"

assert video.spoken("**") == "" and video.spoken("Feeds &amp; sleep") == "Feeds and sleep."

assert video.pick(["a", "b", "c"], ["3", "1"]) == ["c", "a"]
for bad in (["0"], ["4"], ["en-US"], [None], []):
    try:
        video.pick(["a", "b", "c"], bad)
    except SystemExit:
        pass
    else:
        raise AssertionError("accepted %r" % bad)

# punctuation stays on its word, and a word runs from its first character to its last
assert voice.words([("H", 0, .2), ("i", 0, .2), (",", .2, .2), (" ", .2, .2), ("y", .3, .5), ("o", .3, .5)]) == \
    [["Hi,", 0, .2], ["yo", .3, .5]]

# other languages: exact times when sounds and words line up, shared out by length when they do not
assert voice.shared("a bb.", "x yy.", [4, 8, 4, 4, 4, 4, 9]) == [["a", .1, .3], ["bb.", .4, .7]]
assert [w for w, _, _ in voice.shared("en 24 horas", "x", [4, 10, 9])] == ["en", "24", "horas"]
# a sign without a sound must not shift the words after it
dot = types.SimpleNamespace(text="·", phonemes="", whitespace=" ")
assert voice.shared("¿a bb.", voice.sayable("¿x yy.", [dot], "xy. ")[0], [4, 8, 4, 4, 4, 4, 9]) == [["¿a", .1, .3], ["bb.", .4, .7]]
assert (dot.text, dot.whitespace) == ("· ", "")
assert video.spoken("Toma & siesta", "y") == "Toma y siesta." and video.language("pt-BR")[1] == "pf_dora"
assert refuses(lambda: video.language("de-DE"))

# the voice check: spelling and figures do not count, another word does
assert video.misheard("Sign in, Sunhopper.", "sign-in sun hopper") == []
assert video.misheard("Open Sunhopper now.", "Open bite links now") == [("Sunhopper", "bite links")]
assert video.misheard("Está aquí.", "Está") == [("aquí.", "")]
numbers = "zero one two three four five six seven".split()
for line, heard in (("Collect seven taxis.", "Collect 7 taxis"), ("Plan 7 days.", "Plan seven days"), ("1,396 bars.", "1396 bars"),
                    ("170+ first foods.", "170 plus 1st foods"), ("50% off, 24/7.", "50 percent off 247")):
    assert video.misheard(line, heard, numbers) == [], line
for line, heard, wrong in (("Sunhopper plans 7 dinners.", "Biddling's plan seven dinners", "Biddling's plan"),
                           ("Log 3 feeds.", "Log free feeds", "free"), ("Collect seven taxis.", "Collect 5 taxis", "five"),
                           ("Zone 2 Base.", "Zone to bass", "to bass")):
    assert [h for _, h in video.misheard(line, heard, numbers)] == [wrong], line

clips = [{"src": "0.wav", "seconds": 2.0, "words": [["<b>", .1, .4]]}, {"src": "1.wav", "seconds": 1.0, "words": [["App", 0, 1]]}]
theme = {"bg": "#000", "fg": "#fff", "accent": "#0f0", "font": "system-ui", "frame": "#eee,#ccc"}
page, total, calm_hits = video.compose(clips, ["a.png"], theme, icon="i.png", name="A & B")
assert abs(total - (3.0 + 2 * (video.LEAD + video.TAIL))) < 1e-6
assert "&lt;b&gt;" in page and "A &amp; B" in page and 'id="a1" src="1.wav" data-start="%.3f"' % (2.75 + video.LEAD) in page
# the preview: six scenes of an ad in one row, the seventh below, nothing outside the picture
spots, (wide, high) = preview.rows([(1080, 1920)] * 7, 28)
assert len({y for _, y, _ in spots[:6]}) == 1 and spots[6][:2] == (28, 2 * 28 + preview.HIGH) and max(x + w for x, _, w in spots) + 28 == wide
assert video.moments([{"seconds": 1}, {"seconds": 2}]) == [1.5, 1.5 + 2 + video.LEAD + video.TAIL]
assert video.ink("#FFD27A") == "#111" and video.ink("#0A3D91") == "#fff"

# the opening line comes first, shows the first phone, and stands still on the first frame; the slides keep their own capture
ad, longer, hits = video.compose([dict(clips[0], src="h.wav")] + clips, ["a.png"], theme, icon="i.png", name="A", ad=True, hook=True, focus={0: ([.1, .2, .9, .4], 2.0)})
assert abs(longer - total - 2 - video.LEAD - video.TAIL) < 1e-6 and 'id="s0" class="scene clip hook"' in ad and 'tl.from("#w0_0"' not in ad
assert 'class="tall ad"' in ad and 'class="tall"' in page and "blob" not in page and ad.count('class="blob"') == 2
assert ad.count('id="p1"') == 1 and "url(a.png)" in ad and 'id="p0"' not in ad and 'class="pop"' not in page
# a sound for each phone that comes in, the part that jumps out and the end card, all inside the video; none on the first frame
assert [w for _, w in sorted(hits)] == ["whoosh", "pop", "end", "pop"] and all(0 < s < longer for s, _ in hits)
assert [w for _, w in calm_hits] == ["end"] and '<audio id="bed0" src="m.wav"' in video.compose(clips, ["a.png"], theme, icon="i.png", name="A", sounds=[("m.wav", 1)])[0]
assert "y:90" in video.compose(clips, ["a.png", "b.png"], theme, ad=True, tone="bold")[0]
for tone in sound.TONES:        # every tone makes sound, as long as asked, and never louder than allowed
    tune, fx = sound.music(3, tone), sound.effects(3, [(1, "whoosh"), (1.5, "pop"), (2, "end")], tone)
    assert len(tune) == len(fx) == 3 * sound.RATE and max(map(abs, tune)) > .05 and max(map(abs, fx)) > .05
with tempfile.TemporaryDirectory() as d:
    sound.write(pathlib.Path(d) / "x.wav", sound.music(2, "bold"), .5)
    with wave.open(str(pathlib.Path(d) / "x.wav")) as f:
        pcm = array.array("h", f.readframes(f.getnframes()))
    assert f.getnframes() == 2 * sound.RATE and max(map(abs, pcm)) <= 32767 * .5 + 1 and pcm[0] == 0
# the App Store's own video: Apple's size, only the screens (no phone, no end card), a dissolve, longer scenes when it is too short
store, slow, none = video.compose(clips, ["a.png", "b.png"], theme, app_store=True, pad=1.5)
assert 'data-width="886" data-height="1920"' in store and 'class="phone"' not in store and "On the App Store" not in store and none == []
assert "linear-gradient(" not in store.split(".store .screen")[1] and "backdrop-filter" in store   # a label, no band: Apple rejects framing
assert 'tl.from("#s1",{opacity:0' in store and 'tl.from("#s0",{opacity:0' not in store and abs(slow - total - 3) < 1e-6
assert 'data-width="1920" data-height="886"' in video.compose(clips, ["a.png", "b.png"], theme, app_store=True, wide=True)[0]
assert video.moments(clips, 1.5)[0] == video.moments(clips)[0] + 1.5
# the enlarged part starts exactly on its place on the phone, stays in the picture and is never smaller than on the phone
for wide, tall in ((False, 2.17), (False, 1.78), (True, .46)):
    for box in ([0, 0, 1, 1], [.04, .6, .96, .86], [.7, .9, 1, 1], [0, 0, .2, .05]):
        style, back = video.popped(box, tall, wide)
        x, y, w, h = [float(v) for v in re.findall(r"(?:left|top|width|height):([\d.-]+)px", style)[:4]]
        dx, dy, k = [float(v) for v in re.findall(r":([\d.-]+)", back)]
        left, top, inner = (72, 752, 936) if wide else (242, 552, 596)
        assert abs(x + w / 2 + dx - w * k / 2 - left - box[0] * inner) < .2 and abs(y + h / 2 + dy - h * k / 2 - top - box[1] * inner * tall) < .2, (box, tall)
        assert 0 <= x and x + w <= 1080 and 0 <= y and y + h <= 1920 and k <= 1, (box, tall, wide)
        # and clear of TikTok's and Reels' own name, caption and buttons, unless it is no larger than on the phone
        assert k == 1 or (video.SAFE_TOP <= y and y + h <= video.SAFE_BOTTOM + .1 and x + w <= 1080 - video.SAFE_SIDE + .1), (box, tall, wide)
assert video.focus_of({"name": "a"}) is None and video.focus_of({"name": "a", "focus": [0, 0, 1, .5]}) == [0, 0, 1, .5]
for bad in ([0, 0, 1], [.5, 0, .5, 1], [0, 0, 1206, 400], "top"):
    assert refuses(lambda: video.focus_of({"name": "a", "focus": bad}))

# one Simulator is used as is, several must be named, none is a clear error
on = lambda *names: {"devices": {"ios": [{"name": n, "udid": "id-" + n, "state": "Booted"} for n in names]}}
assert shots._merged({"rtl": "ar-SA"})["rtl"] == ["ar-SA"]
assert snap.choose(on("a")) == "id-a" and snap.choose(on("a", "b"), "b") == "id-b"
for listing, wanted in ((on(), None), (on("a", "b"), None), (on("a"), "c")):
    try:
        snap.choose(listing, wanted)
    except SystemExit:
        pass
    else:
        raise AssertionError("guessed a Simulator")

# other devices: their own canvas and frame, the app's own colours; iPhone stays exactly as configured
s = shots._merged({"theme": {"bg": "#123456"}, "canvas": [1, 2], "phone": {"body": "x"}})
assert shots.for_device(s, "iphone") == s
for device in ("ipad", "android"):
    d = shots.for_device(s, device)
    w, h = d["canvas"]
    assert d["type"]["h1_max_width"] == w - 140         # less, and every headline shrinks to the smallest size
    assert h * 9 <= w * 16 and d["theme"] == s["theme"] and d["phone"]["body"] == "x" and d["phone"]["width"] < w
# a whole 20:9 Android phone fits in its picture; the frame is drawn outside `width`
a = shots.for_device(s, "android")["phone"]
assert a["top"] + 2 * a["pad"] + a["width"] * 20 / 9.0 <= 1920

# sideways: the whole phone is in the picture, and beside the headline, not on it
side = shots._merged({"landscape": True})
for device, shape in (("iphone", 2868 / 1320.), ("ipad", 2752 / 2064.), ("android", 20 / 9.), ("duo", 2853 / 2007.)):
    d = shots.for_device(side, device)
    (w, h), ph = d["canvas"], d["phone"]
    wide, tall = ph["width"] + 2 * ph["pad"], ph["width"] / shape + 2 * ph["pad"]
    html = shots.build_html(d, "en-US", "a", "b", "", "x")
    assert w > h and ("text-align:left" in html) == ("beside" in ph)
    if "beside" in ph:      # as much space between the two as outside of them
        edge = int(re.search(r"right:(\d+)px;transform", html).group(1))
        assert abs(w - ph["beside"] - wide - 3 * edge) <= 2 and tall < h, device
    else:
        assert ph["top"] + tall + 50 <= h, device

# system fonts get through HyperFrames, an app's own font is left alone
assert "aso-ui,system-ui,system-ui" in page and "aso-ui" not in video.compose(clips, ["a.png"], dict(theme, font="Georgia"), icon="i.png", name="A")[0]

# French: "?" stays with the word before it
assert video.glued([["boue", 0, 1], ["?", 1, 1.2], ["Oui", 2, 3]]) == [["boue\u00a0?", 0, 1.2], ["Oui", 2, 3]]

with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp).resolve()
    os.environ.pop("RAW", None)

    def app(voice=None, **shots_cfg):
        (root / "aso.json").write_text(json.dumps({"shots": dict({"raw": "raw"}, **shots_cfg), "video": {"voice": voice} if voice else {}}))
        return config.Config(root / "aso.json", root=root)

    # captures land where `framed shots` reads them, and odd names never reach a device
    assert snap.target(app(), "home", "iphone") == root / "raw/home.png" == snap.target(app(), "en-US/home", "iphone")
    assert snap.target(app(), "de-DE/home", "ipad") == root / "raw/ipad/de-DE/home.png"
    for bad in ("", "--help", "-h", "../x", "a/--x", "/etc/x"):
        assert refuses(lambda: snap.target(app(), bad, "iphone")), bad
    (root / "raw").mkdir()
    (root / "raw/01-today.png").write_bytes(b"")

    assert rawstore.resolve(app()) == root / "raw" and rawstore.resolve(app(raw="/x")) == pathlib.Path("/x")
    os.environ["RAW"] = "here"
    assert rawstore.resolve(app()).is_absolute()
    del os.environ["RAW"]

    # a settings file outside marketing/ belongs to its own folder, and a relative root counts from the file
    for where, text, home in (("a/marketing", "{}", "a"), ("b", "{}", "b"), ("c/d", '{"root": ".."}', "c")):
        (root / where).mkdir(parents=True)
        (root / where / "aso.json").write_text(text)
        assert config.Config(root / where / "aso.json").root == root / home, where

    assert video.phone(app(devices=["ipad", "android"])) == "android" and refuses(lambda: video.phone(app(devices=["ipad"])))
    assert str(config.Config(root / "aso.json", root=root).path_for("no", default="~/x")) == os.path.expanduser("~/x")
    assert shots.devices(app(devices="ipad")) == ["ipad"]

    # the end card names the store of the phone in the pictures, and the voice speaks the language of the headlines
    both = ["iphone", "android"]
    assert [video.end_card(app(devices=d), l) for d, l in ((both, "en-US"), (both[::-1], "en-US"), (both[::-1], "es-ES"), (both, "pt-BR"), (both, "fr-CA"))] \
        == ["On the App Store", "On Google Play", "Disponible en Google Play", "Disponível na App Store", "Disponible sur l’App Store"]
    assert video.voice_for(app("bf_emma"), "en-US") == "bf_emma" and video.voice_for(app("bf_emma"), "es-ES") == "ef_dora"
    assert refuses(lambda: video.voice_for(app("ef_dora"), "en-US"))
    men = app({"en-US": "am_michael", "es-ES": "em_alex", "it-IT": "am_puck"})
    assert [video.voice_for(men, l) for l in ("en-US", "es-ES", "fr-FR")] == ["am_michael", "em_alex", "ff_siwis"]
    assert refuses(lambda: video.voice_for(men, "it-IT"))
    # no voice installed, or none for the language: a silent film. A voice asked for by name is never dropped
    os.environ["ASO_VOICE_HOME"] = str(root / "nothing")
    assert video.no_voice(app(), "en-US") and video.no_voice(app(), "mk-MK") and not video.no_voice(app("bf_emma"), "en-US")
    (root / "nothing/venv/bin").mkdir(parents=True)
    (root / "nothing/venv/bin/python").write_text("")
    assert not video.no_voice(app(), "en-US") and video.no_voice(app(), "mk-MK")
    del os.environ["ASO_VOICE_HOME"]
    still = video.read_along("Се е тука .")
    assert [w for w, _, _ in still["words"]] == ["Се", "е", "тука\u00a0."] and still["seconds"] > still["words"][-1][2]
    assert "<audio" not in video.compose([still], ["a.png"], theme)[0] and video.end_card(app(devices=["android"]), "mk-MK") == "Google Play"

    # headlines go with their own captures, and text that is missing is never replaced by English
    inline = dict(slides=[{"name": "01", "raw": "01-today", "line1": "One", "line2": "two"}])
    assert video.slides(app(**inline), "en-US")[0] == [("One two", str(root / "raw/01-today.png"))]
    assert refuses(lambda: video.slides(app(**inline), "es-ES"))
    (root / "text").mkdir()
    (root / "text/es-ES.json").write_text(json.dumps([{"id": "01", "line1": "Uno", "line2": "dos"}]))
    assert [r["locale"] for r in rawstore.status(app(headlines="text", **inline))[1]] == ["en-US", "es-ES"]
    two = [{"name": n, "raw": "01-today"} for n in ("01", "02")]        # a translation that misses a slide says which
    try:
        shots.slides_for(app(headlines="text", slides=two), None, "es-ES")
        raise AssertionError("a missing headline got through")
    except SystemExit as e:
        assert "es-ES.json" in str(e) and "02" in str(e)
    assert video.slides(app(headlines="text", **inline), "es-ES")[0] == [("Uno dos", str(root / "raw/es-ES/01-today.png"))]

    # a capture that is turned the wrong way is refused before anything is drawn
    png = lambda w, h: b"\x89PNG\r\n\x1a\n" + bytes(8) + struct.pack(">II", w, h)
    (root / "raw/01-today.png").write_bytes(png(1206, 2622))
    assert refuses(lambda: shots.run(app(landscape=True, **inline), ["en-US"], root / "raw", root / "out"))
    assert refuses(lambda: panorama.run(app(theme={"bg": "navy"}, **inline), ["en-US"], root / "raw", root / "out"))
    assert refuses(lambda: panorama.run(app(look="waves", **inline), ["en-US"], root / "raw", root / "out"))
    assert not (root / "out").exists()

    # a run that stops half way leaves the pictures of the last one alone, and a full run replaces them
    two = app(slides=[{"name": "0%d_iphone69_x" % n, "raw": "01-today", "line1": "One"} for n in (1, 2)])

    def draw(page, w, h, out, *_, **__):
        if out.name.startswith(stop):
            raise SystemExit("chrome failed")
        out.write_bytes(b"new")

    real, chrome.render = chrome.render, draw
    for n, (make, cfg) in enumerate(((shots, two), (panorama, two))):
        folder = root / ("run%d" % n) / "en-US"
        folder.mkdir(parents=True)
        (folder / "09_iphone69_old.png").write_text("old")
        for stop, left in (("02", ["09_iphone69_old.png"]), ("-", ["01_iphone69_x.png", "02_iphone69_x.png"])):
            assert refuses(lambda: make.run(cfg, ["en-US"], root / "raw", folder.parent)) == (stop == "02")
            assert sorted(p.name for p in folder.glob("*iphone69*")) == left, (make.__name__, stop)
    # a "#" in the path of a project must not cost the capture
    (root / "My #1 app").mkdir()
    (root / "My #1 app/01-today.png").write_bytes(png(1206, 2622))
    pages = []

    def note(page, w, h, out, *_, **__):
        pages.append(page.read_text())

    chrome.render = note
    shots.run(app(**inline), ["en-US"], root / "My #1 app", root / "hash")
    assert "/My%20%231%20app/01-today.png" in pages[0]
    chrome.render = real

    # ffmpeg stops at the very end: the last good video stays, and no half one beside it
    def steps(command, **_):
        if command[0] == "ffmpeg":
            pathlib.Path(command[-1]).write_text("half")
        elif command[0] != "hyper":
            pathlib.Path(command[2], "voice.json").write_text(json.dumps([{"wav": "0.wav", "seconds": 1, "words": [["One", 0, 1]]}]))
        return types.SimpleNamespace(returncode=int(command[0] == "ffmpeg"), stdout="")

    good = root / "marketing/video/video.mp4"
    good.parent.mkdir(parents=True)
    good.write_text("good")
    real, tools = video.subprocess, video.tools
    video.subprocess, video.tools = types.SimpleNamespace(run=steps, PIPE=None, STDOUT=None), lambda voice: (root, "hyper")
    assert refuses(lambda: video.run(app(**inline), [])) and [p.read_text() for p in good.parent.iterdir()] == ["good"]
    video.subprocess, video.tools = real, tools

    # `framed snap`: the kind of Simulator counts, not its name, and an iPad never replaces an iPhone capture
    said = []

    class Simctl:
        PIPE = None

        def __init__(self, kind):
            self.kind = "com.apple.CoreSimulator.SimDeviceType." + kind

        def check_output(self, command):
            return json.dumps({"devices": {"ios": [{"name": "mine", "udid": "u", "state": "Booted", "deviceTypeIdentifier": self.kind}]}})

        def run(self, command, **_):
            said.append(command)
            if "part-" in command[-1]:
                pathlib.Path(command[-1]).write_bytes(b"\x89PNG\r\n\x1a\n" + bytes(8) + struct.pack(">II", *self.screen))
            return types.SimpleNamespace(returncode=0, stderr="")

    real = snap.subprocess
    for kind, cfg, lands in (("iPhone-17", {}, "raw/home.png"), ("iPad-Pro", {}, None), ("Apple-Watch-Ultra", {}, None),
                             ("iPad-Pro", {"landscape": True, "canvas": [2868, 1320]}, None),
                             ("iPad-Pro", {"canvas": [2064, 2752]}, "raw/home.png"),
                             ("iPad-Pro", {"devices": ["iphone", "ipad"]}, "raw/ipad/home.png")):
        snap.subprocess, said[:] = Simctl(kind), []
        assert refuses(lambda: snap.run(app(**cfg), ["home", "simulator"])) == (lands is None), (kind, cfg)
        assert [c[-1] for c in said if "screenshot" in c] == ([str(root / lands)] if lands else []), (kind, cfg)
        assert not said or ("discharging" in said[0] and said[-1][-1] == "clear")      # "charged" shows a green battery and a bolt

    # the iPhone Duo: only open and flat; folded, the picture is black, and the last good one has to stay
    lands = root / "raw/duo/home.png"
    for devices, screen, fine in ((["iphone"], (2853, 2007), False), (["iphone", "duo"], (2007, 2853), False), (["iphone", "duo"], (2853, 2007), True)):
        snap.subprocess = Simctl("iPhone-Duo")
        snap.subprocess.screen = screen
        assert refuses(lambda: snap.run(app(devices=devices), ["home"])) != fine and lands.exists() == fine
    assert refuses(lambda: snap.run(app(devices=["duo"]), ["home"])) is False and [p.name for p in lands.parent.iterdir()] == ["home.png"]
    snap.subprocess.screen = (2007, 2853)
    assert refuses(lambda: snap.run(app(devices=["duo"]), ["home"])) and rawstore.size(lands) == (2853, 2007)

    # Android's picture arrives whole, also behind the warning that a foldable writes in front of it
    os.environ.pop("ANDROID_SERIAL", None)
    tools, snap.shutil = snap.shutil, types.SimpleNamespace(which=lambda name: __file__)
    for sent in (b"\x89PNG..", b"[Warning] Multiple displays were found\n\x89PNG..", b"Failed to take screenshot\n"):
        snap.subprocess = types.SimpleNamespace(PIPE=None, check_output=lambda *a, **k: "List of devices attached\nx\tdevice\n",
            run=lambda argv, **k: types.SimpleNamespace(stdout=sent if "screencap" in argv else b"null"))
        assert refuses(snap.android_png) if b"PNG" not in sent else snap.android_png() == b"\x89PNG.."
    snap.subprocess, snap.shutil = real, tools

    # a voice counts only in the version that Kokoro reads; a file of another version would stop every video
    model = "hf/hub/models--hexgrad--Kokoro-82M/"
    for f in ("venv/bin/python", "node_modules/.bin/hyperframes", "chrome/chrome-headless-shell/1", model + "refs/main",
              model + "snapshots/old/config.json", model + "snapshots/old/kokoro-v1_0.pth", model + "snapshots/old/voices/af_heart.pt",
              model + "snapshots/new/voices/ef_dora.pt"):
        (root / f).parent.mkdir(parents=True, exist_ok=True)
        (root / f).write_text("old")
    os.environ.update(ASO_VOICE_HOME=str(root), HYPERFRAMES_CACHE_DIR=str(root))
    tools, video.shutil = video.shutil, types.SimpleNamespace(which=lambda name: name)
    assert video.tools("af_heart")[0] == root and refuses(lambda: video.tools("ef_dora")) and refuses(lambda: video.tools("../x"))
    video.shutil = tools
    del os.environ["ASO_VOICE_HOME"], os.environ["HYPERFRAMES_CACHE_DIR"]

# Chrome gets a false keychain and no network, and a profile of its own, never the user's
keep = chrome.subprocess, chrome.binary
# and a Chrome that hangs is stopped and tried again, and no profile stays behind
ran = []
chrome.binary = lambda: sys.executable
with tempfile.TemporaryDirectory() as tmp:
    def hangs_once(command, timeout, **_):
        ran.append(command)
        os.mkdir(tmp + "/x-%d" % (len(ran) - 1))
        if len(ran) == 1:
            raise keep[0].TimeoutExpired(command, timeout)
        return types.SimpleNamespace(returncode=0)

    chrome.subprocess = types.SimpleNamespace(run=hangs_once, TimeoutExpired=keep[0].TimeoutExpired)
    chrome.render(__file__, 9, 9, __file__, tmp + "/x")
    assert len(ran) == 2 and os.listdir(tmp) == []
assert {"--user-data-dir=" + tmp + "/x-0", "--use-mock-keychain", "--host-resolver-rules=MAP * ~NOTFOUND"} <= set(ran[0])
# no Chrome is one clear line, and a "<" in a headline is drawn
chrome.binary = lambda: "/nowhere/chrome"
assert refuses(lambda: chrome.render("x.html", 9, 9, "x.png", "x"))
chrome.subprocess, chrome.binary = keep
for page in (shots.build_html(shots._merged({}), "en-US", "Ready in", "<an hour", "Salt &amp; pepper & more", "x"),
             panorama.build_html(dict(shots._merged({}), tall=2), "en-US", [("01", "x", "Ready in", "<an hour", "Salt &amp; pepper & more")], 0, str)):
    assert "(s>90?-2.5:-2.5*.4)" in page        # the app's own letter spacing, also when the headline shrinks
    assert "<span>&lt;an hour</span>" in page and "<p>Salt &amp; pepper &amp; more</p>" in page

# panorama: the same things are drawn on both sides of a cut, exactly one picture width apart
assert panorama.layouts(6) == list("abcabc") and panorama.layouts(4)[-1] == "c" and panorama.layouts(1) == ["c"]
wide = dict(shots._merged({}), tall=2622 / 1206.)
deck = [("%02d" % n, "cap%d" % n, "L", "M", "") for n in range(7)]
least = [int(re.search(r"s>(\d+)\)", panorama.build_html(wide, "en-US", deck, i, str)).group(1)) for i in (0, 1)]
assert least == [61, 47]        # in the narrow circle a long headline may get smaller than above a phone
for device in ("iphone", "ipad", "android"):      # the Duo lies flat, so it is left out of these
    s = dict(shots.for_device(wide, device), tall=2)
    seen = [{(a, int(x) + i * s["canvas"][0], b) for a, x, b in re.findall(r"(<\w+ [^<]*)left:(-?\d+)px;(top:.*)", panorama.build_html(s, "en-US", deck, i, str, ["sun", "moon"]))}
            for i in range(len(deck))]
    for i, two in enumerate(zip("abcabc", "bcabcc")):
        assert len(seen[i] & seen[i + 1]) == sum(1 + (k in panorama.CIRCLE) + (k in panorama.ART) for k in two), (device, i)

# hills: one drawing for all pictures, each shows its own part; the last picture has no cut after it, so no art there
hilly = dict(wide, look="hills")
drawn = [panorama.build_html(hilly, "en-US", deck, i, str, ["sun", "moon"]) for i in range(len(deck))]
assert panorama.layouts(5, "hills") == list("ududu") and len({re.search("<svg.*</svg>", d).group().replace("left:%dpx" % (-i * 1320), "") for i, d in enumerate(drawn)}) == 1
for i, two in enumerate(zip(drawn, drawn[1:])):
    left, right = [{(a, int(x) + (i + n) * 1320, b) for a, x, b in re.findall(r"(<\w+ [^<]*)left:(-?\d+)px;(top:[^>]*>)", d)} for n, d in enumerate(two)]
    assert len(left & right) == 4 + (i < len(deck) - 2), (i, left & right)     # hills, two phones' frames, the art of the cuts both can see
assert all(("color:#0B0D0A" in d) == (i % 2 == 1) for i, d in enumerate(drawn))        # on the hill the text is as dark as the background

# ribbon: both sides of a cut show the same band, phones and labels, and no headline is on the band
assert ribbon.layouts(6) == list("hrrvrr")
silk, focus = dict(wide, look="ribbon"), [None, [.05, .4, .95, .6]] * 3
for device in ("iphone", "ipad", "android"):
    s = dict(shots.for_device(silk, device), tall=1.6)
    (cw, ch), drawn = s["canvas"], [ribbon.build_html(s, "en-US", deck[:6], i, str, ["sun"], focus, [["one", "two"]] * 6) for i in range(6)]
    for i, two in enumerate(zip(drawn, drawn[1:])):
        points, things = [], []
        for n, d in enumerate(two):
            points.append(set(re.findall(r"-?[\d.]+ -?[\d.]+", d[d.index("<path"):])))
            things.append({(a, round(float(x) + (i + n) * cw), b) for a, x, b in re.findall(r"(<\w+ [^<]*?)left:(-?[\d.]+)px;(top:[^>]*>)", d) if "svg" not in a})
        assert {"%.1f %.1f" % ribbon.thread(s, i + 1, v / 24.) for v in range(-24, 25)} <= points[0] & points[1], (device, i)
        assert len(things[0] & things[1]) >= (4 if device == "ipad" else 5), (device, i)     # two phones, two labels, an enlarged part
    assert ('class="part"' in drawn[1]) == (device != "ipad")
    for x, y in (ribbon.thread(s, n / 40., v) for n in range(400) for v in (-1, 1)):
        assert .17 * ch < y < .79 * ch, (device, x, y)
    for kind, box in itertools.product("rv", ([0, 0, 1, 1], [.05, .4, .95, .6], [.8, .95, 1, 1], [0, 0, .1, .05])):
        x, y, w, h, size = ribbon.part(s, box, ribbon.place(s, kind, ""))
        assert size == 1 or size > 1 and x >= 0 and y >= 0 and y + h <= ch and h <= .341 * ch, (device, kind, box)
    # a slide's own art is whole in its picture, only there, larger than on a cut, and clear of the card
    for spot, tall in itertools.product(ribbon.SPOTS, (1, 1.6)):
        own = [None, ("watch.png", spot, tall)] + [None] * 4
        pages = [ribbon.build_html(s, "en-US", deck[:6], i, str, ["sun"], focus, [["one"]] * 6, own, [1]) for i in range(6)]
        assert ["watch.png" in d for d in pages] == [False, True] + [False] * 4 and "sun" in pages[1]
        x, y, w = map(float, re.search(r'class="own".*?left:([\d.]+)px;top:([\d.]+)px;width:([\d.]+)px', pages[1]).groups())
        assert x >= 0 and x + w <= cw and y >= ch * ribbon.HEAD_TOP + ribbon.headline(s, "") and y + w * tall <= ch, (device, spot, tall)
        assert w > ribbon.CUT_ART * cw, (device, spot, tall, w / cw)
        card = re.search(r'class="part" style="left:([\d.]+)px;top:([\d.]+)px;width:([\d.]+)px;height:([\d.]+)px', pages[1])
        if card:
            top, high = float(card.group(2)), float(card.group(4))
            assert y >= top + high or y + w * tall <= top, (device, spot, tall)
    assert ribbon.own_place(s, "top-left", 1, [(0, 0, cw, ch)]) is None
with tempfile.TemporaryDirectory() as tmp:
    pathlib.Path(tmp, "marketing").mkdir()
    for tags, fine in ((["Works offline"], True), ("One", True), (["a", "b", "c"], False), (["x" * 27], False), ([4.8], False)):
        path = pathlib.Path(tmp, "marketing/aso.json")
        path.write_text(json.dumps({"shots": {"slides": [{"name": "01", "tags": tags}]}}))
        assert bool(refuses(lambda: ribbon.tags_for(config.Config(path), "en-US"))) != fine, tags
    pathlib.Path(tmp, "a.svg").write_text('<svg viewBox="0 0 100 150"/>')
    for art, fine in (({"src": "a.svg", "spot": "top-left"}, True), ({"src": "a.svg"}, True), ("a.svg", False), ({"src": "b.svg"}, False), ({"src": "a.svg", "spot": "middle"}, False)):
        path.write_text(json.dumps({"shots": {"slides": [{"name": "01", "art": art}]}}))
        assert bool(refuses(lambda: ribbon.own_for(config.Config(path)))) != fine, art
        assert not fine or ribbon.own_for(config.Config(path))[0][2] == 1.5

# on every device, with any screen and any text, the phone is whole and clear of the headline and the circle
for s, shapes in ((shots._merged({}), (2622 / 1206., 1334 / 750.)), (shots.for_device(shots._merged({}), "ipad"), (4 / 3., 2266 / 1488.)),
                  (shots.for_device(shots._merged({}), "android"), (16 / 9., 20 / 9., 21 / 9.))):
    (cw, ch), ty, pad = s["canvas"], s["type"], s["phone"]["pad"]
    for tall, sub, (kind, p) in itertools.product(shapes, ("", "More."), panorama.PHONE.items()):
        top, outer, r = panorama.place(dict(s, tall=tall), kind, sub)
        high, t = (outer - 2 * pad) * tall + 2 * pad, math.radians(abs(p["turn"]))
        reach = (outer * math.sin(t) + high * math.cos(t)) / 2         # from its middle to its highest and lowest corner
        text = 2.12 * ty["h1"] + (26 + 2.6 * ty["sub"] if sub else 0)
        roof, floor = (panorama.HEAD_TOP * ch + text, ch) if kind not in "bd" else (0, panorama.CIRCLE["b"]["y"] * ch - r if r else ch * (1 - panorama.HEAD_TOP) - text)
        assert roof <= top + high / 2 - reach and top + high / 2 + reach <= floor and outer > cw * .5, (s["canvas"], tall, sub, kind)
        if kind == "b":
            corner = panorama.CIRCLE["b"]["y"] * ch - (ch * (1 - panorama.HEAD_TOP) - text) - .2 * ty["h1"]
            assert math.hypot(corner, panorama.HEAD_WIDTH["b"] * cw / 2) <= r + 6, (s["canvas"], sub)
# the wide pictures: both phones beside it stay out of the safe area, headline and first phone stand in it
for kind, ((cw, ch), (x, y, w, h)) in banners.KINDS.items():
    assert banners.KINDS["feature"][0] == (1024, 500) and (2 * x + w, 2 * y + h) in ((cw, ch), (cw, ch + 1), (cw, ch + 2))      # Apple's safe areas sit in the middle
    for tall in (2868 / 1320., 2752 / 2064., 1320 / 2868.):
        page = banners.build_html(shots.for_device(shots._merged({}), "iphone"), "en-US", kind, "A <b>", "B", [("a.png", tall), ("b.png", tall), ("c.png", tall)])
        left, right, first = [(int(a), int(b)) for a, b in re.findall(r'class="phone" style="left:(-?\d+)px;top:-?\d+px;width:(\d+)px', page)]
        assert left[0] + left[1] < x and right[0] > x + w and x <= first[0] and first[0] + first[1] <= x + w + 1 and "&lt;b&gt;" in page, (kind, tall)
        assert ('padding:0px' in page) == (kind == "feature")        # Google advises against phones, so no frame there

# a store that changes its sizes: shots.sizes, and everything grows with the picture
plain, twice = shots.for_device(shots._merged({}), "ipad"), shots.for_device(shots._merged({"sizes": {"ipad": [4128, 5504]}}), "ipad")
assert twice["canvas"] == [4128, 5504] and twice["type"]["h1"] == 2 * plain["type"]["h1"] and twice["phone"]["top"] == 2 * plain["phone"]["top"]
assert all(refuses(lambda: shots.for_device(shots._merged({"sizes": {"iphone": x}}), "iphone")) for x in ([2868, 1320], [1320], "1320x2868", [0, 5]))

print("OK")
