"""Voiced vertical video (1080x1920) from the same headlines and captures as the screenshots.

`framed video` is the calm one. One scene per slide: the headline is read aloud, each word lights up as it
is said, the capture stands in a phone below. An end card with icon, name and store closes it.

`framed ad` is the loud one. It opens with a question in big letters (`hook`), words jump in as they are
said, the phone swings in, and the part of the screen the line is about comes out of it, larger (`focus`).

Kokoro speaks (aso/voice.py), HyperFrames renders. Both are local and free.
Not installed, or a language Kokoro does not speak? Then it is a silent film: the words light up at reading speed, and
macOS draws and saves it (aso/film.swift), so nothing has to be installed.

Optional `video` section in aso.json:
    slides  slide numbers to use (default: the first four)
    hook    only `framed ad`: a short opening line for the person the app is for, e.g. "Who paid last time?"
    name    app name for the end card; with `icon`, a path to the app icon
    music   a quiet bed under the voice: a file the user has the rights to, or false for none. Not set: music made
            here for the tone (aso/sound.py)
    sounds  false: no sound effects. Or only some of them: ["whoosh", "pop", "end"] (a screen comes in, a part jumps out, the end card)
    tone    calm, playful or bold: the music, the sounds and, in the ad, how the words and phones move.
            Default: calm for `framed video`, playful for `framed ad`
    voice   a Kokoro voice (default af_heart), or one per locale: {"en-US": "am_michael", "es-ES": "em_alex"};
            other languages use the one in LANGUAGES. false: always without a voice
    out     where the mp4 goes (default marketing/video/video.mp4); the ad is ad.mp4 in the same folder

For `framed ad` a slide in `shots.slides` can have `focus`: [left, top, right, bottom], the part of its capture to
show larger, each from 0 to 1.

`framed app-preview` is the App Store's own video (App Previews): only the app's screens, full size, each line on top of its
screen, a dissolve between them, no phone and no end card. 886x1920 (1920x886 for a sideways app), 15 to 30 seconds,
into app-preview.mp4. Apple's rules: developer.apple.com/help/app-store-connect/reference/app-preview-specifications

`framed video es-ES` reads that locale's headlines, into video-es-ES.mp4. At the end macOS
listens to the voice (aso/ear.swift) and the lines it heard differently are listed.
"""
import difflib, html, json, os, pathlib, re, shlex, shutil, subprocess, sys, tempfile, unicodedata

from . import config, panorama, preview, rawstore, shots, sound

LEAD, TAIL = 0.3, 0.45      # silence before and after each line
TYPICAL = 4
# TikTok, Reels and Shorts draw their own name, caption and buttons over a vertical video: text to read stays between these
SAFE_TOP, SAFE_BOTTOM, SAFE_SIDE = 250, 1536, 140
# how the ad moves: the words come in with `ease` from `rise` px lower, the phones from `swing` px to the side, turned `turn` degrees
MOTION = {"calm": dict(ease="power2.out", rise=24, swing=520, turn=6),
          "playful": dict(ease="back.out(2)", rise=46, swing=900, turn=14),
          "bold": dict(ease="expo.out", rise=90, swing=1100, turn=20)}

# What Kokoro speaks with the packages we install: first letters of its voices, a good one, "and", the end card
# for either store. Japanese and Chinese need more packages, and their headlines have no spaces to light up word by word.
LANGUAGES = {
    "en": ("ab", "af_heart", "and", "On the App Store", "On Google Play"),
    "es": ("e", "ef_dora", "y", "Disponible en App Store", "Disponible en Google Play"),
    "fr": ("f", "ff_siwis", "et", "Disponible sur l’App Store", "Disponible sur Google Play"),
    "it": ("i", "if_sara", "e", "Disponibile su App Store", "Disponibile su Google Play"),
    "pt": ("p", "pf_dora", "e", "Disponível na App Store", "Disponível no Google Play"),
    "hi": ("h", "hf_alpha", "और", "App Store पर उपलब्ध", "Google Play पर उपलब्ध"),
}

TEMPLATE = """<!doctype html><html><head><meta charset="utf-8">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script><style>%(face)s
html,body{margin:0;width:%(w)dpx;height:%(h)dpx;overflow:hidden}
#root{position:relative;width:%(w)dpx;height:%(h)dpx;overflow:hidden;background:%(bg)s;color:%(fg)s;font-family:%(font)s}
.glow{position:absolute;left:-160px;top:-420px;width:1400px;height:1100px;background:radial-gradient(closest-side,rgba(%(glow)s,.13),rgba(%(glow)s,0))}
.scene{position:absolute;inset:0;text-align:center}
.head{position:absolute;left:80px;right:80px;top:250px;height:270px;display:flex;align-items:center;justify-content:center;
 font-size:84px;line-height:1.1;font-weight:800;letter-spacing:-.02em}
.head div{text-wrap:balance}
.w{opacity:.62}
.phone{position:absolute;left:250px;top:540px;width:556px;padding:12px;border-radius:84px;background:linear-gradient(145deg,%(frame)s);
 box-shadow:0 0 0 3px #ffffff40,0 50px 120px #000a}
.phone img{display:block;width:100%%;border-radius:72px}
.wide .head{top:340px;height:300px;font-size:100px;align-items:flex-end}.wide .phone{left:60px;top:740px;width:936px;border-radius:64px}.wide .phone img{border-radius:52px}
.end{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:48px}
.end img{width:300px;height:300px;border-radius:68px}
.end .name{font-size:104px;font-weight:800;letter-spacing:-.02em}
.end .store{font-size:46px;font-weight:700;padding:26px 54px;border-radius:60px;background:%(accent)s;color:%(on_accent)s}
%(more)s</style></head><body>
<div id="root" class="%(shape)s" data-composition-id="root" data-width="%(w)d" data-height="%(h)d" data-start="0" data-duration="%(total).3f"><div class="glow"></div>%(blobs)s
%(body)s
</div><script>
const tl=gsap.timeline({paused:true});
%(js)s
window.__timelines={root:tl};
</script></body></html>"""


AD = """.ad .w{display:inline-block;opacity:1}.ad .first .w{opacity:.62}.ad .hook .w{opacity:1}
.blob{position:absolute;left:-450px;top:-450px;width:900px;height:900px;border-radius:50%%}
.stage{position:absolute;inset:0}
.hook .head{top:300px;height:700px}
.pop{position:absolute;border-radius:40px;box-shadow:0 0 0 5px %(accent)s,0 40px 110px #000c;background-repeat:no-repeat}
.shade{position:absolute;inset:12px;border-radius:72px;background:#000;opacity:0}.wide .shade{border-radius:52px}
.tall.ad .phone{left:230px;width:596px}
.tall .end{justify-content:flex-start;padding-top:220px;box-sizing:border-box}
.ad .end .phone{width:406px;border-radius:66px}.ad .end .phone img{width:100%%;height:auto;border-radius:54px}
"""


STORE = """.store .screen{position:absolute;inset:0;width:100%%;height:100%%;object-fit:cover;transform-origin:50%% 65%%}
.store .head{top:150px;left:50px;right:50px;height:auto;font-size:66px}
.store .head div{padding:22px 34px;border-radius:40px;background:rgba(%(bg_rgb)s,.82);-webkit-backdrop-filter:blur(18px);backdrop-filter:blur(18px)}
.store.wide .head{top:50px;left:300px;right:300px;font-size:56px}
"""
PREVIEW_SIZE = {False: (886, 1920), True: (1920, 886)}      # App Previews for every iPhone, upright and sideways
PREVIEW_SECONDS = (15, 30)


def language(locale):
    try:
        return LANGUAGES[locale.split("-")[0]]
    except KeyError:
        sys.exit("Framed cannot speak %s. It speaks: %s. For a video without a voice, set video.voice to false" % (locale, ", ".join(sorted(LANGUAGES))))


def spoken(headline, joined="and"):
    """'Log *feeds, sleep & diapers*\\nin seconds' -> 'Log feeds, sleep and diapers in seconds.'"""
    t = " ".join(html.unescape(headline).replace("*", "").replace("\\n", " ").replace("&", " %s " % joined).split())
    return t if not t or t[-1] in ".?!।…" else t + "."


def slides(cfg, locale):
    """[(headline, capture)] in screenshot order, plus the colours to use.

    The captures are those of the first phone in `shots.devices`."""
    s = shots._merged(cfg.get("shots"))
    th = s["theme"]
    mixable = th.get("shapes") or all(shots.is_hex(c) for c in [th["bg"], th["muted"]] + th["grad"])
    shapes = panorama.shape_colours(th) if mixable else None        # the circles of `framed panorama`
    raw = rawstore.folder(cfg, rawstore.resolve(cfg), phone(cfg), locale)
    return ([("%s %s" % (a, b), str(raw / (r + ".png"))) for _, r, a, b, _ in shots.slides_for(cfg, s, locale)],
            {"bg": s["theme"]["bg"], "fg": s["theme"]["fg"],
             "accent": s["theme"]["grad"][0], "font": s["theme"]["font"], "frame": s["phone"]["body"], "shapes": shapes})


def sideways(cfg):
    return bool(cfg.get("shots", "landscape", default=False))


def phone(cfg):
    """The video shows a phone, so an iPad is skipped."""
    phones = [d for d in shots.devices(cfg) if d != "ipad"]
    if not phones:
        sys.exit("framed video needs iPhone or Android captures; shots.devices has neither")
    return phones[0]


def no_voice(cfg, locale):
    """Why this video is a silent film, or None. A voice that was asked for by name is never left out."""
    asked = cfg.get("video", "voice", default=None)
    if asked is False:
        return "video.voice is false"
    if asked is None and locale.split("-")[0] not in LANGUAGES:
        return "there is no voice for %s" % locale
    if asked is None and not (voice_home() / "venv/bin/python").exists():
        return "the voice is not installed. To add one, see guide/setup-video.md"


def read_along(text):
    """A clip without sound: when each word lights up for someone who reads along."""
    words, t = [], 0.0
    for w in text.split():
        words.append([w, t, t + .14 + .05 * len(w)])
        t = words[-1][2] + .04
    return {"words": glued(words), "seconds": max(1.8, t + .4)}


def voice_home():
    return pathlib.Path(os.environ.get("ASO_VOICE_HOME", "~/.aso-voice")).expanduser()


def voice_for(cfg, locale):
    """`video.voice`, unless it speaks another language: it would keep its accent."""
    letters, own = language(locale)[:2]
    asked = cfg.get("video", "voice", default=own)
    each = isinstance(asked, dict)
    if each:
        asked = asked.get(locale, own)
    if asked[:1] in letters:
        return asked
    if each or locale == cfg.base_locale:
        sys.exit("video.voice %r does not speak %s" % (asked, locale))
    return own


def end_card(cfg, locale):
    """Where to get the app, in that language: Google Play if the pictures show an Android phone."""
    android = phone(cfg) == "android"
    if locale.split("-")[0] not in LANGUAGES:
        return "Google Play" if android else "App Store"
    return language(locale)[4 if android else 3]


def glued(words):
    """French puts a space before ? and !, and a sign on its own must not light up or start a new line."""
    out = []
    for w, a, b in words:
        if out and not any(c.isalnum() for c in w):
            out[-1] = [out[-1][0] + "\u00a0" + w, out[-1][1], b]
        else:
            out.append([w, a, b])
    return out


def pick(every, numbers):
    """1-based slide numbers -> slides, refusing ones that do not exist."""
    try:
        wanted = [int(n) for n in numbers]
    except (TypeError, ValueError):
        wanted = []
    if not wanted:
        sys.exit("slides are numbers, e.g. `1 2 5` after the command, or [1, 2, 5] in aso.json")
    bad = [n for n in wanted if not 1 <= n <= len(every)]
    if bad:
        sys.exit("no slide %s -- this app has 1 to %d" % (", ".join(map(str, bad)), len(every)))
    return [every[n - 1] for n in wanted]


def focus_of(slide):
    """The `focus` of one entry in shots.slides, or None."""
    box = slide.get("focus")
    if box is None:
        return None
    if not (isinstance(box, list) and len(box) == 4 and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in box)
            and box[0] < box[2] and box[1] < box[3]):
        sys.exit("focus of slide %s has to be [left, top, right, bottom], each from 0 to 1, not %s" % (slide["name"], json.dumps(box)))
    return box


def ink(colour):
    """Black or white, whichever reads better on this hex colour."""
    r, g, b = [(int(c) / 255.0) ** 2.2 for c in shots._rgb(colour).split(",")]
    return "#111" if .2126 * r + .7152 * g + .0722 * b > .18 else "#fff"


def popped(box, tall, wide=False):
    """The part of the capture that is shown larger: (its style, how to move and shrink it back onto the phone)."""
    left, top, width = (60, 740, 960) if wide else (230, 540, 620)
    w = width - 24.0
    h = w * tall
    x0, y0, x1, y1 = box
    bw, bh = (x1 - x0) * w, (y1 - y0) * h
    size = max(1, min((1080 - 2 * SAFE_SIDE) / bw, 900 / bh, 1.9))      # clear of the buttons on the right
    x, y = left + 12 + (x0 + x1) / 2 * w, top + 12 + (y0 + y1) / 2 * h      # its middle, on the phone
    middle = max(SAFE_TOP + bh * size / 2, min(y, SAFE_BOTTOM - bh * size / 2))     # and of the caption below
    style = "left:%.1fpx;top:%.1fpx;width:%.1fpx;height:%.1fpx;background-size:%.1fpx %.1fpx;background-position:%.1fpx %.1fpx" % (
        540 - bw * size / 2, middle - bh * size / 2, bw * size, bh * size, w * size, h * size, -x0 * w * size, -y0 * h * size)
    return style, "x:%.1f,y:%.1f,scale:%.4f" % (x - 540, y - middle, 1 / size)


def calm_scenes(clips, images, theme, icon, name, store):
    """The scenes of `framed video`: (html, javascript, seconds, [(second, what the sound effect is for)])."""
    body, js, t, hits = [], [], 0.0, []
    for i, clip in enumerate(clips):
        length, at = LEAD + clip["seconds"] + TAIL, t + LEAD
        if i < len(images):
            inner = '<div class="head"><div>%s</div></div><div class="phone"><img src="%s"></div>' % (
                " ".join('<span class="w" id="w%d_%d">%s</span>' % (i, k, html.escape(w))
                         for k, (w, _, _) in enumerate(clip["words"])), images[i])
            for k, (_, a, b) in enumerate(clip["words"]):
                js.append('tl.to("#w%d_%d",{opacity:1,color:"%s",duration:.08},%.3f);' % (i, k, theme["accent"], at + a))
                js.append('tl.to("#w%d_%d",{color:"%s",duration:.25},%.3f);' % (i, k, theme["fg"], at + b))
            if i:       # the first frame is the thumbnail, so nothing animates in on it
                js.append('tl.from("#s%d .phone",{y:80,duration:.4,ease:"power3.out"},%.3f);' % (i, t))
                hits.append((t, "whoosh"))
            cls = "scene clip"
        else:
            inner = ('<img src="%s"><div class="name">%s</div><div class="store">%s</div>'
                     % (icon, html.escape(name), store))
            js.append('tl.from("#s%d img",{scale:.8,duration:.4,ease:"power3.out"},%.3f);' % (i, t))
            hits.append((t, "end"))
            cls = "scene end clip"
        body.append('<div id="s%d" class="%s" data-start="%.3f" data-duration="%.3f">%s</div>' % (i, cls, t, length, inner))
        if clip.get("src"):
            body.append('<audio id="a%d" src="%s" data-start="%.3f" data-duration="%.3f"></audio>' % (i, clip["src"], at, clip["seconds"]))
        t += length
    return body, js, t, hits


def store_scenes(clips, images, theme, pad=0.0):
    """The scenes of `framed app-preview`: only the app's own screens, full size, the line on top, a dissolve between them.
    `pad` seconds more on each, so the whole is long enough for the App Store."""
    body, js, t = [], [], 0.0
    for i, clip in enumerate(clips):
        length, at, last = LEAD + clip["seconds"] + TAIL + pad, t + LEAD, i == len(clips) - 1
        inner = '<img class="screen" src="%s"><div class="head"><div>%s</div></div>' % (images[i], " ".join(
            '<span class="w" id="w%d_%d">%s</span>' % (i, k, html.escape(w)) for k, (w, _, _) in enumerate(clip["words"])))
        for k, (_, a, b) in enumerate(clip["words"]):
            js.append('tl.to("#w%d_%d",{opacity:1,color:"%s",duration:.08},%.3f);' % (i, k, theme["accent"], at + a))
            js.append('tl.to("#w%d_%d",{color:"%s",duration:.25},%.3f);' % (i, k, theme["fg"], at + b))
        js.append('tl.fromTo("#s%d .screen",{scale:1},{scale:1.04,duration:%.3f,ease:"none"},%.3f);' % (i, length + .5, t))
        if i:       # the first frame is the poster, so it does not fade in
            js.append('tl.from("#s%d",{opacity:0,duration:.5,ease:"sine.inOut"},%.3f);' % (i, t))
        body.append('<div id="s%d" class="scene clip" style="z-index:%d" data-start="%.3f" data-duration="%.3f">%s</div>' % (
            i, i + 1, t, length + (0 if last else .5), inner))       # stays under the next one while that fades in
        if clip.get("src"):
            body.append('<audio id="a%d" src="%s" data-start="%.3f" data-duration="%.3f"></audio>' % (i, clip["src"], at, clip["seconds"]))
        t += length
    return body, js, t, []


def ad_scenes(clips, images, theme, icon, name, store, wide, hook, focus, tone="playful"):
    """The scenes of `framed ad`, the same way. With `hook` the first clip is the opening line."""
    body, js, t, hits, m = [], [], 0.0, [], MOTION[tone]
    phone = '<div class="phone"%s><img src="%s"><div class="shade"></div></div>'
    peek = "y:%d,rotation:-7" % (560 if wide else 760)          # the first phone waits here, under the opening line
    for n, clip in enumerate(clips):
        length, at, i = LEAD + clip["seconds"] + TAIL, t + LEAD, n - hook
        opening, ending, side = i < 0, i >= len(images), (-1, 1)[n % 2]
        for b, (x, y) in enumerate((((150, 250), (1000, 1500)), ((980, 420), (60, 1650)), ((540, 60), (900, 1750)))[n % 3]):
            js.append('tl.to("#b%d",{x:%d,y:%d,duration:%s,ease:"power2.inOut"},%.3f);' % (b, x, y, .9 if n else .01, max(0, t - .2)))
        if not ending:
            words, size = [w for w, _, _ in clip["words"]], ""
            if opening:
                size = ' style="font-size:%dpx"' % min(150 if len(" ".join(words)) <= 26 else 116, 1500 // max(map(len, words)))
            inner = '<div class="head"%s><div>%s</div></div><div class="stage">%s' % (size,
                " ".join('<span class="w" id="w%d_%d">%s</span>' % (n, k, html.escape(w)) for k, w in enumerate(words)),
                phone % ("", images[max(i, 0)]))
            for k, (_, a, b) in enumerate(clip["words"]):
                if n:       # the first frame is the thumbnail, so there every word is already in its place
                    js.append('tl.from("#w%d_%d",{opacity:0,y:%d,scale:.8,duration:.26,ease:"%s"},%.3f);' % (n, k, m["rise"], m["ease"], max(t, at + a - .08)))
                js.append('tl.to("#w%d_%d",{%scolor:"%s",duration:.08},%.3f);' % (n, k, "" if n else "opacity:1,", theme["accent"], at + a))
                js.append('tl.to("#w%d_%d",{color:"%s",duration:.25},%.3f);' % (n, k, theme["fg"], at + b))
            if opening:
                js.append('tl.fromTo("#s0 .phone",{%s},{%s,duration:%.3f,ease:"none"},0);' % (peek.replace("y:", "y:60+"), peek, length))
            elif n == 1 and hook:
                js.append('tl.fromTo("#s1 .phone",{%s},{y:0,rotation:0,duration:.6,ease:"power3.out"},%.3f);' % (peek, t))
                hits.append((t, "whoosh"))
            elif n:
                js.append('tl.from("#s%d .phone",{x:%d,y:160,rotation:%d,duration:.6,ease:"power4.out"},%.3f);' % (n, side * m["swing"], side * m["turn"], t))
                hits.append((t, "whoosh"))
            if not opening:
                js.append('tl.fromTo("#s%d .stage",{scale:1},{scale:1.035,duration:%.3f,ease:"none"},%.3f);' % (n, length, t))
            if focus and not opening and focus.get(i):
                style, back = popped(*focus[i], wide=wide)
                inner += '<div class="pop" id="p%d" style="%s;background-image:url(%s)"></div>' % (n, style, images[i])
                out = at + max(.45, .35 * clip["seconds"])
                js.append('tl.set("#p%d",{opacity:0,%s},0);tl.set("#p%d",{opacity:1},%.3f);' % (n, back, n, out))
                js.append('tl.to("#p%d",{x:0,y:0,scale:1,duration:.5,ease:"back.out(1.5)"},%.3f);tl.to("#s%d .shade",{opacity:.5,duration:.4},%.3f);' % (n, out, n, out))
                hits.append((out, "pop"))
            inner += "</div>"
            if n < len(clips) - 1:
                leave = t + length - .2
                js.append('tl.to("#s%d .head",{opacity:0,y:-60,duration:.2,ease:"power2.in"},%.3f);' % (n, leave))
                if not opening:     # out on the side where the next one does not come from
                    js.append('tl.to("#s%d .stage",{x:%d,rotation:%d,opacity:0,duration:.2,ease:"power2.in"},%.3f);' % (n, side * 500, side * 5, leave))
            cls = "scene clip" + (" hook" if opening else "" if n else " first")
        else:
            inner = ('<img src="%s"><div class="name">%s</div><div class="store">%s</div>'
                     % (icon, html.escape(name), store))
            if not wide:
                fan = [(325, 1010, 0, 2), (30, 1130, -9, 1), (620, 1130, 9, 1)][:len(images)]
                inner += "".join(phone % (' style="left:%dpx;top:%dpx;transform:rotate(%ddeg);z-index:%d"' % f, images[k]) for k, f in enumerate(fan))
                js.append('tl.from("#s%d .phone",{y:1000,rotation:0,duration:.7,stagger:.08,ease:"back.out(1.2)"},%.3f);' % (n, t))
            js.append('tl.from("#s%d>img",{scale:.3,rotation:-20,duration:.5,ease:"back.out(1.8)"},%.3f);' % (n, t))
            js.append('tl.from("#s%d .name",{y:60,opacity:0,duration:.35,ease:"power3.out"},%.3f);' % (n, t + .15))
            js.append('tl.from("#s%d .store",{scale:0,duration:.45,ease:"back.out(2)"},%.3f);' % (n, t + .4))
            js.append('tl.to("#s%d .store",{scale:1.07,duration:.28,yoyo:true,repeat:1,ease:"sine.inOut"},%.3f);' % (n, t + 1.2))
            hits += [(t, "end"), (t + .4, "pop")]
            cls = "scene end clip"
        body.append('<div id="s%d" class="%s" data-start="%.3f" data-duration="%.3f">%s</div>' % (n, cls, t, length, inner))
        if clip.get("src"):
            body.append('<audio id="a%d" src="%s" data-start="%.3f" data-duration="%.3f"></audio>' % (n, clip["src"], at, clip["seconds"]))
        t += length
    return body, js, t, hits


def compose(clips, images, theme, icon=None, name=None, sounds=(), store="On the App Store", wide=False, ad=False, hook=False, focus=None, tone="playful",
            app_store=False, pad=0.0):
    """The HyperFrames page, its length and when the sound effects go. Clips beyond the images are the end card; `ad`, `hook`, `focus`
    and `tone` are for `framed ad`. `focus`: {image number: (box, height by width)}. `sounds`: [(src, volume)] that play from the start.
    `app_store`: the App Store's own video, `pad` seconds longer each scene. Pure, so it can be tested."""
    body, js, t, hits = (store_scenes(clips, images, theme, pad) if app_store
                         else ad_scenes(clips, images, theme, icon, name, store, wide, hook, focus, tone) if ad
                         else calm_scenes(clips, images, theme, icon, name, store))
    for k, (src, volume) in enumerate(sounds):
        body.append('<audio id="bed%d" src="%s" data-start="0" data-duration="%.3f" data-volume="%s" data-fade-out="1.2"></audio>' % (k, src, t, volume))
    js.append("tl.set({},{},%.3f);" % t)
    face = ""
    if re.match(r"-apple-system|BlinkMacSystemFont|system-ui", theme["font"]):
        # HyperFrames swaps a leading system font for Inter. A name it does not know keeps San Francisco.
        face = '@font-face{font-family:"aso-ui";src:local("aso-ui")}'
        theme = dict(theme, font="aso-ui,system-ui," + theme["font"])
    more = blobs = ""
    if app_store:
        more = STORE % dict(theme, bg_rgb=shots._rgb(theme["bg"]))   # a label on the capture, never a band: Apple rejects framing
    elif ad:
        more = AD % theme
        blobs = "".join('<div class="blob" id="b%d" style="background:%s"></div>' % (i, c) for i, c in enumerate(
            (config.listed(theme.get("shapes") or []) or ["rgba(%s,.1)" % shots._rgb(theme["accent"])] * 2) * 2) if i < 2)
    return TEMPLATE % dict(theme, shape=("wide" if wide else "tall") + (" store" if app_store else " ad" if ad else ""),
                           w=PREVIEW_SIZE[wide][0] if app_store else 1080, h=PREVIEW_SIZE[wide][1] if app_store else 1920, more=more, blobs=blobs, face=face, glow=shots._rgb(theme["accent"]), on_accent=ink(theme["accent"]), total=t, body="\n".join(body), js="\n".join(js)), t, hits


def tools(voice):
    """The voice environment and HyperFrames live outside this repo. $ASO_VOICE_HOME and $HYPERFRAMES move them."""
    home = voice_home()
    hyper = os.path.expanduser(os.environ.get("HYPERFRAMES", str(home / "node_modules/.bin/hyperframes")))
    for what, path in (("voice environment", home / "venv/bin/python"), ("HyperFrames", pathlib.Path(hyper))):
        if not path.exists():
            sys.exit("no %s at %s -- see guide/setup-video.md" % (what, path))
    cache = pathlib.Path(os.environ.get("HYPERFRAMES_CACHE_DIR", "~/.cache/hyperframes")).expanduser()
    if not (os.environ.get("HYPERFRAMES_BROWSER_PATH") or list(cache.glob("chrome/chrome-headless-shell/*"))):
        sys.exit("HyperFrames has no browser yet, and would download it without asking -- see guide/setup-video.md")
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is not installed (brew install ffmpeg)")
    if not re.match(r"[a-z][fm]_\w+$", voice):
        sys.exit("video.voice %r is not a Kokoro voice, e.g. af_heart or bf_emma" % voice)
    model = home / "hf/hub/models--hexgrad--Kokoro-82M"
    if not (model / "refs/main").exists():
        sys.exit("no voice model in %s -- see guide/setup-video.md" % model)
    version = (model / "refs/main").read_text()     # Kokoro looks in this one only, so another voice has to join it
    parts = [p for p in ("config.json", "kokoro-v1_0.pth", "voices/%s.pt" % voice) if not (model / "snapshots" / version / p).exists()]
    if parts:
        sys.exit("not downloaded yet: %s (a voice is 0.5 MB, kokoro-v1_0.pth 330 MB). Run:\n  HF_HUB_CACHE=%s %s -c "
                 "\"from huggingface_hub import hf_hub_download as d; [d('hexgrad/Kokoro-82M', f, revision='%s') for f in %s]\""
                 % (", ".join(parts), shlex.quote(str(home / "hf/hub")), shlex.quote(str(home / "venv/bin/python")), version, parts))
    return home, hyper


def plain(text):
    """Only the letters and digits, so 'sign-in.' and 'Sign in' count as the same."""
    return "".join(c for c in unicodedata.normalize("NFC", text).lower() if unicodedata.category(c)[0] in "LNM")


def aloud(text, numbers):
    """The words of a line with its figures spelled out, and signs as words of their own: macOS writes 7 or seven."""
    text = re.sub(r"(?<=[0-9])([.,\s](?=[0-9]{3}(?![0-9]))|/(?=[0-9]))", "", text)        # 1,396 and 24/7
    text = re.sub(r"\b(1st|2nd|3rd)\b", lambda m: {"1st": "first", "2nd": "second", "3rd": "third"}[m.group()], text)
    text = re.sub("[0-9]+", lambda m: numbers[int(m.group())] if int(m.group()) < len(numbers) else m.group(), text)
    return re.sub("([+%$£€°])", r" \1 ", text).split()


def misheard(line, heard, numbers=()):
    """[(written, heard)] where the two differ; [] if they say the same. `numbers`: zero, one, two ... in words."""
    if plain(line) == plain(heard):
        return []
    a, b = aloud(line, numbers), aloud(heard, numbers)
    parts = difflib.SequenceMatcher(None, [plain(w) for w in a], [plain(w) for w in b], autojunk=False).get_opcodes()
    return [(" ".join(a[i:j]), " ".join(b[k:m])) for what, i, j, k, m in parts
            if what != "equal" and plain("".join(a[i:j])) != plain("".join(b[k:m]))
            and not (a[i:j] and not plain("".join(a[i:j])) and m - k == 1)]      # a "+" is read as one word, "plus"


def listen(lines, wavs, locale):
    """Let macOS write down what it hears. It is a help, not proof, so nothing here stops the video."""
    ask = "Listen to the video yourself, above all to the app's name."
    try:
        done = subprocess.run(["swift", str(pathlib.Path(__file__).with_name("ear.swift")), locale] + wavs, timeout=180,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        why = (done.stderr.strip().splitlines() or ["?"])[-1]
    except (OSError, subprocess.TimeoutExpired) as e:
        done, why = None, str(e)
    try:
        numbers, *heard = [json.loads(l) for l in done.stdout.splitlines()] if done and not done.returncode else [[]]
    except ValueError:
        numbers, heard, why = [], [], "its answer makes no sense"
    if len(heard) != len(lines):
        print("the voice was not checked (%s). %s" % (why, ask))
        if done and done.returncode == 4:
            print("To have it checked, let macOS download that language once (English is 150 MB), then make the video again:\n  swift %s --install %s"
                  % (shlex.quote(str(pathlib.Path(__file__).with_name("ear.swift"))), locale))
        return
    odd = [(line, h, misheard(line, h, numbers)) for line, h in zip(lines, heard)]
    odd = [x for x in odd if x[2]]
    for line, h, parts in odd:
        print("CHECK THE VOICE: \"%s\" sounded like \"%s\" (%s)" % (
            line, h, "; ".join("%s -> %s" % (a or "nothing", b or "nothing") for a, b in parts)))
    print(ask if odd else "macOS heard every line as written. " + ask)


def speak(home, assets, voice, lines):
    """Kokoro reads the lines: one clip each, with when every word is said."""
    env = dict(os.environ, HF_HOME=str(home / "hf"), HF_HUB_CACHE=str(home / "hf/hub"), HF_HUB_OFFLINE="1", PYTHONWARNINGS="ignore")
    done = subprocess.run([str(home / "venv/bin/python"), str(pathlib.Path(__file__).with_name("voice.py")), str(assets), voice],
                          input=json.dumps(lines), universal_newlines=True, env=env)
    if done.returncode:
        sys.exit("Kokoro could not speak, its message is above")
    clips = json.loads((assets / "voice.json").read_text())
    for c in clips:
        c.update(src="assets/" + pathlib.Path(c["wav"]).name, words=glued(c["words"]))
    return clips


def moments(clips, pad=0.0):
    """A time for each scene when everything is in its place, just before it leaves."""
    out, t = [], 0.0
    for c in clips:
        t += LEAD + c["seconds"] + TAIL + pad
        out.append(t - .25)
    return out


def hyperframes(hyper, tmp):
    # its own Chrome stays: the installed one hangs
    env = dict(os.environ, HYPERFRAMES_NO_TELEMETRY="1", HYPERFRAMES_NO_UPDATE_CHECK="1")
    done = subprocess.run([hyper, "render", str(tmp), "-o", str(tmp / "raw.mp4"), "-q", "delivery", "-w", "4",
                           "--no-best-effort"], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    if done.returncode:     # it logs hundreds of lines, so only the end, and only when it fails
        sys.exit("HyperFrames failed:\n" + done.stdout[-2000:])
    if "shortened to the media length" in done.stdout:
        print("WARNING: the music is shorter than the video, so it stops early")


def film(*args):
    """Run film.swift: it needs only what macOS has."""
    try:
        done = subprocess.run(["swift", "-suppress-warnings", str(pathlib.Path(__file__).with_name("film.swift"))] + [str(a) for a in args],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    except OSError:
        sys.exit("macOS needs its command line tools for this. Run: xcode-select --install")
    if done.returncode:
        sys.exit("macOS could not make the video:\n" + done.stderr[-2000:])
    print(done.stdout, end="")


def louder(raw, part, app_store=False):
    # the App Store wants H.264 High up to level 4.0 at 10 to 12 Mbps, and stereo AAC at 256 kbps
    picture = ["-c:v", "libx264", "-profile:v", "high", "-level", "4.0", "-b:v", "11M", "-maxrate", "12M", "-bufsize", "24M",
               "-r", "30", "-pix_fmt", "yuv420p"] if app_store else ["-c:v", "copy"]
    done = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw)] + picture + ["-af",
                           "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "256k" if app_store else "160k",
                           "-movflags", "+faststart", str(part)])
    if done.returncode:
        sys.exit("ffmpeg could not finish the video, its message is above")


def run(cfg, args, ad=False, app_store=False):
    base = cfg.base_locale
    args = list(args)
    draft = "preview" in args
    if draft:
        args.remove("preview")
    locale = args.pop(0) if args and re.match(r"[A-Za-z]{2,3}(-\w+)*$", args[0]) else base
    numbers = args
    quiet = no_voice(cfg, locale)
    if quiet and locale in (cfg.get("shots", "rtl", default=None) or []):
        sys.exit("framed video cannot write from right to left yet")
    voice = None if quiet else voice_for(cfg, locale)
    joined = LANGUAGES.get(locale.split("-")[0], (None, None, "&"))[2]
    every, theme = slides(cfg, locale)
    if app_store and phone(cfg) == "android":
        sys.exit("Google Play shows a YouTube video, not its own: make `framed ad` or `framed video` and put that on YouTube")
    if not shots.is_hex(theme["accent"]):
        sys.exit("framed video needs the accent colour as hex, e.g. #FFD27A, not %s" % theme["accent"])
    numbers = list(numbers or config.listed(cfg.get("video", "slides", default=range(1, min(TYPICAL, len(every)) + 1))))
    chosen = pick(every, numbers)
    boxes = pick([focus_of(x) for x in cfg.get("shots", "slides")], numbers) if ad else []
    hook = cfg.get("video", "hook", default="") if ad else ""
    if isinstance(hook, dict):      # {"en-US": "...", "es-ES": "..."}
        hook = hook.get(locale, "")
    elif locale != base:
        hook = ""
    silent = [str(n) for n, (h, _) in zip(numbers, chosen) if not spoken(h, joined)]
    if silent:
        sys.exit("no headline to read on slide %s" % ", ".join(silent))
    icon = None if app_store else cfg.path_for("video", "icon", default=None)       # an App Preview shows only the app
    name = cfg.get("video", "name") if icon else None
    music = cfg.get("video", "music", default=None)
    built = music is None                   # not set: music made here
    music = None if built or music is False else cfg.root / os.path.expanduser(music)
    tone = cfg.get("video", "tone", default="playful" if ad else "calm")
    if tone not in sound.TONES:
        sys.exit("video.tone: unknown %s -- known: %s" % (tone, ", ".join(sound.TONES)))
    wanted = cfg.get("video", "sounds", default=True)
    kinds = sound.EFFECTS if wanted is True else [] if wanted is False else config.listed(wanted)
    if set(kinds) - set(sound.EFFECTS):
        sys.exit("video.sounds: true, false or some of %s, not %s" % (", ".join(sound.EFFECTS), json.dumps(wanted)))
    effects = bool(kinds) and not app_store       # one dissolve after another: nothing to whoosh
    missing = [str(p) for p in [c for _, c in chosen] + [icon, music] if p and not pathlib.Path(p).exists()]
    if missing:
        sys.exit("missing: " + ", ".join(missing))
    rawstore.check_turn([c for _, c in chosen], sideways(cfg))
    sizes = [rawstore.size(pathlib.Path(c)) or (0, 0) for _, c in chosen]
    if not (quiet or draft):
        home, hyper = tools(voice)  # last, so nobody downloads a voice for a video that cannot be made yet
    store = end_card(cfg, locale)
    lines = [spoken(hook, joined)] * bool(hook) + [spoken(h, joined) for h, _ in chosen] + (["%s %s" % (spoken(name, joined), spoken(store))] if icon else [])
    out = cfg.path_for("video", "out", default="marketing/video/video.mp4")
    if ad or app_store:
        out = out.with_name(("ad" if ad else "app-preview") + out.suffix)
    if locale != base:
        out = out.with_name("%s-%s%s" % (out.stem, locale, out.suffix))

    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        assets = tmp / "assets"
        assets.mkdir()
        clips = [read_along(line) for line in lines] if quiet or draft else speak(home, assets, voice, lines)
        pad, total = 0.0, sum(LEAD + c["seconds"] + TAIL for c in clips)
        if app_store:
            least, most = PREVIEW_SECONDS
            if total > most - .2:
                sys.exit("an App Preview is %d seconds at most, this is %.1f: use fewer slides or shorter lines" % (most, total))
            pad = max(0.0, least + .3 - total) / len(clips)        # too short: each screen stays a little longer

        def asset(path, stem):
            return "assets/" + pathlib.Path(shutil.copy(str(path), str(assets / (stem + pathlib.Path(path).suffix)))).name

        beds = ([(asset(music, "music"), 1 if quiet else .12)] if music else [("assets/music.wav", 1)] if built else []) + [("assets/sfx.wav", 1)] * effects
        page, seconds, hits = compose(clips, [asset(c, "img%d" % i) for i, (_, c) in enumerate(chosen)], theme,
                                      icon=icon and asset(icon, "icon"), name=name, sounds=beds, store=store, wide=sideways(cfg), ad=ad, hook=bool(hook),
                                      focus={i: (box, high / float(w)) for i, (box, (w, high)) in enumerate(zip(boxes, sizes)) if box and w}, tone=tone,
                                      app_store=app_store, pad=pad)
        (tmp / "index.html").write_text(page, encoding="utf-8")
        if built and not draft:     # under a voice it is a quiet bed; without one, it is the sound
            sound.write(assets / "music.wav", sound.music(seconds, tone), .7 if quiet else .07)
        if effects and not draft:
            sound.write(assets / "sfx.wav", sound.effects(seconds, [h for h in hits if h[1] in kinds], tone), .45 if quiet else .3)
        if draft:
            film("--stills", tmp / "index.html", tmp, *["%.3f" % t for t in moments(clips, pad)])
            return preview.show(cfg, "app-preview" if app_store else "ad" if ad else "video", [tmp / ("still%d.png" % i) for i in range(len(clips))])
        print("rendering, this takes a minute or two ...", flush=True)
        if quiet:
            film(tmp / "index.html", "%.3f" % seconds, tmp / "raw.mp4", *[tmp / src for src, _ in beds])
        else:
            hyperframes(hyper, tmp)
        out.parent.mkdir(parents=True, exist_ok=True)
        part = out.with_name("part-" + out.name)        # an interrupted run must not cost the last good video
        try:
            if quiet:
                shutil.copy(str(tmp / "raw.mp4"), str(part))
            else:
                louder(tmp / "raw.mp4", part, app_store)
            os.replace(str(part), str(out))
        finally:
            part.unlink(missing_ok=True)
        film("--stills", tmp / "index.html", tmp, "0")        # the first frame is made to be the cover: a picture of it, to upload
        shutil.copy(str(tmp / "still0.png"), str(out.with_suffix(".png")))
        for line in lines:
            print("  " + line)
        print("wrote %s (%.1fs) and its cover, %s" % (out, seconds, out.with_suffix(".png").name), flush=True)
        if quiet:
            print("It has no voice: %s." % quiet)
        else:
            listen(lines, [c["wav"] for c in clips], locale)
