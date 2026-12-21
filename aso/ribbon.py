"""The third look of `framed panorama`, `shots.look: "ribbon"`: one silk band in the app's colour runs through all pictures.

The first picture is the opening: two phones, for the one sentence that says what the app is. After that one large phone each,
headline above it, and every fourth hangs down from the top with the headline below it. A slide can also have

focus  the part of the capture that comes out of the phone, larger, the same setting as for `framed ad`
tags   one or two short words on small labels, e.g. the proof on the first slide
art    one drawing or cut-out that stays whole inside this picture; `shots.art` is what floats on the cuts
"""
import json, math, os, re, sys

from . import config, rawstore, shots

HEAD_TOP, HEAD_WIDTH = .055, .90
BIG = 1.36              # the second headline line, against the other looks
SMALL = .62             # the first line, against the second
HALF, STRANDS, STEP = .105, 48, 24          # half the band's width in canvas heights, its threads, points in one picture
TAG_MAX = 26
CUT_ART, OWN_ART, EDGE = .24, .32, .03      # widths in canvas widths: art on a cut, art inside a picture, and its distance from the sides
SPOTS = ("top-left", "top-right", "bottom-left", "bottom-right")

PAGE = """<!doctype html><html lang="{locale}"><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{cw}px;height:{ch}px;overflow:hidden;background:{bg}}}
body{{position:relative;font-family:{font};color:{fg}}}
.head{{position:absolute;z-index:8;left:{side}px;right:{side}px;text-align:center;{head}}}
h1{{margin:0;white-space:nowrap;font-size:{h1}px;line-height:1.06;font-weight:800;letter-spacing:{ls}px}}
h1::first-line{{font-size:{small}em;font-weight:600}}
h1.one::first-line{{font-size:1em;font-weight:800}}
h1 span{{display:block}}
p{{margin:22px 0 0;font-size:{sub}px;line-height:1.3;color:{muted};font-weight:500}} p:empty{{display:none}}
.phone{{position:absolute;box-sizing:border-box;padding:{pad}px;border-radius:{rad}px;background:linear-gradient(145deg,{body});
  box-shadow:0 0 0 3px rgba(255,255,255,.14),0 {drop}px {blur}px -{pull}px rgba(0,0,0,.5)}}
.phone img{{display:block;width:100%;border-radius:{irad}px}}
.part{{position:absolute;z-index:6;overflow:hidden;box-shadow:0 0 0 2px rgba(0,0,0,.05),0 {drop}px {blur}px -{pull}px rgba(0,0,0,.6)}} .part img{{position:absolute}}
.tag{{position:absolute;white-space:nowrap;padding:.5em .8em;border-radius:2em;background:#fff;color:#111;font-size:{tag}px;line-height:1;font-weight:700;
  letter-spacing:-.01em;box-shadow:0 {pull}px {drop}px rgba(0,0,0,.22)}}
</style></head><body>{things}
<div class="head"><h1{one}>{l1}<span>{l2}</span></h1><p>{sub_text}</p></div>{script}
</body></html>"""


def layouts(count):
    """h r r v r r r v ...: the opening, phones from below, and every fourth from above."""
    return ["h" if i == 0 else "v" if i % 4 == 3 else "r" for i in range(count)]


def middle(x):
    """The middle of the band, in canvas heights, x picture widths along. It stays between the headlines above and below."""
    return .465 + .175 * math.sin(2.35 * x - .93)


def thread(s, x, v):
    """The place in px of thread v, -1 (upper edge) to 1 (lower), x picture widths along. The band turns as it goes, so it gets narrow and wide."""
    cw, ch = s["canvas"]
    slope = (middle(x + .01) - middle(x - .01)) * ch / (.02 * cw)
    turn = 1 - .62 * math.sin(1.35 * x + .5) ** 2
    off = v * turn * HALF * ch
    long = math.hypot(1, slope)
    return x * cw - off * slope / long, middle(x) * ch + off / long


def light(x, v):
    """-1 (deep shadow) to 1 (shine), on thread v: folds that travel along the band."""
    return max(-1, min(1, .62 * math.sin(2.1 * v + 2.3 * x + .6) + .38 * math.sin(4.6 * v - 1.6 * x) - .12 * v))


def shade(colours, x, v):
    """The band's colour there: the app's own, darker in a fold and nearly white in the shine."""
    a, b = [[int(n) for n in shots._rgb(c).split(",")] for c in colours]
    k, l = .5 + .5 * math.sin(.9 * x), light(x, v)
    mixed = [p * (1 - k) + q * k for p, q in zip(a, b)]
    return "rgb(%s)" % ",".join(str(int(round(c * (1 + .55 * l) if l < 0 else c + (255 - c) * .62 * l ** 1.4))) for c in mixed)


def band(s, i):
    """The band as picture i shows it. Every point and colour comes from where it is in the whole row, so the pictures join up."""
    cw, ch = s["canvas"]
    colours = (config.listed(s["theme"].get("shapes") or s["theme"]["grad"]) * 2)[:2]
    xs = [n / float(STEP) for n in range((i - 1) * STEP, (i + 2) * STEP + 1)]
    line = lambda v, points: "L".join("%.1f %.1f" % thread(s, x, v) for x in points)
    shape = lambda v, w: "M" + line(v, xs) + "L" + line(w, xs[::-1]) + "Z"
    left, wide = xs[0] * cw, (xs[-1] - xs[0]) * cw
    defs, paths = [], []
    for n in range(STRANDS):
        v, w = -1 + 2. * n / STRANDS, -1 + 2. * (n + 1) / STRANDS
        stops = "".join('<stop offset="%.4f" stop-color="%s"/>' % ((x * cw - left) / wide, shade(colours, x, (v + w) / 2)) for x in xs[::3])
        defs.append('<linearGradient id="t%d" gradientUnits="userSpaceOnUse" x1="%d" x2="%d" y1="0" y2="0">%s</linearGradient>' % (n, left, left + wide, stops))
        paths.append('<path fill="url(#t%d)" d="%s"/>' % (n, shape(v, min(1, w + .02))))        # a hair over the next one, so no gap shows
    look = '<svg style="position:absolute;z-index:1;left:0;top:0%s" width="%d" height="%d" viewBox="%d 0 %d %d">%s</svg>'
    return look % (";opacity:.22;filter:blur(%dpx);transform:translateY(%dpx)" % (ch * .016, ch * .022), cw, ch, i * cw, cw, ch,
                   '<path fill="%s" d="%s"/>' % (shade(colours, 0, 1), shape(-1, 1))) + look % (
        "", cw, ch, i * cw, cw, ch, "<defs>%s</defs>%s" % ("".join(defs), "".join(paths)))


def place(s, kind, sub):
    """(left, top, width) of the large phone in px. Whole if there is room; a high screen runs off the picture, but at least 88% of it is there."""
    (cw, ch), pad, tall = s["canvas"], s["phone"]["pad"], s["tall"]
    text = headline(s, sub)
    room = ch * (1 - HEAD_TOP - .105) - text                # from the headline to the other edge, with some band to see between
    wide = min(.74 * cw, (room / .88 - 2 * pad) / tall + 2 * pad)
    high = (wide - 2 * pad) * tall + 2 * pad
    top = ch - room if kind != "v" else room - high
    if kind == "v" and top > -pad:                          # a short screen would not reach the top edge
        top = -pad
    return (cw - wide) / 2, top, wide


def part(s, box, spot):
    """Where the enlarged part of the capture goes: (left, top, width, height, size against the phone)."""
    (cw, ch), pad, (left, top, wide) = s["canvas"], s["phone"]["pad"], spot
    w = wide - 2 * pad
    h = w * s["tall"]
    x0, y0, x1, y1 = box
    size = max(1, min(.92 * cw / ((x1 - x0) * w), .34 * ch / ((y1 - y0) * h), 1.5))
    bw, bh = (x1 - x0) * w * size, (y1 - y0) * h * size
    y = top + pad + (y0 + y1) / 2 * h - bh / 2
    low, high = max(top + pad, .02 * ch), min(.965 * ch, top + 2 * pad + h) - bh
    return (cw - bw) / 2, max(low, min(y, high)), bw, bh, size


def headline(s, sub):
    """The most height the headline takes, in px."""
    return (1 + SMALL) * 1.06 * BIG * s["type"]["h1"] + (22 + 2 * 1.3 * s["type"]["sub"] if sub else 0)


def tag_box(s, k, y, text):
    """About where label k is: (left, top, right, bottom)."""
    cw, size = s["canvas"][0], 1.12 * s["type"]["sub"]
    wide = size * (1.8 + sum(1 if ord(c) > 0x2e7f else .62 for c in text))
    left = cw * .035 if k == 0 else cw * .965 - wide
    return left, y - .3 * size, left + wide, y + 2.4 * size         # it is tilted a little


def own_place(s, spot, tall, taken):
    """(left, top, width) of art inside a picture: from its corner towards the other end, the first place that is free. Smaller if there is none."""
    cw, ch = s["canvas"]
    gap, wide = .012 * ch, OWN_ART * cw
    while wide >= .16 * cw:
        high = wide * tall
        left = EDGE * cw if spot.endswith("left") else cw * (1 - EDGE) - wide
        steps = range(int(EDGE * cw), int(ch - EDGE * cw - high) + 1, 8)
        for y in steps if spot.startswith("top") else reversed(steps):
            if all(left >= r + gap or left + wide <= l - gap or y >= b + gap or y + high <= t - gap for l, t, r, b in taken):
                return left, y, wide
        wide *= .94


def build_html(s, locale, slides, i, uri, art=(), focus=(), tags=(), own=(), tall=()):
    th, ty, ph = s["theme"], s["type"], s["phone"]
    cw, ch = s["canvas"]
    kinds, things = layouts(len(slides)), [band(s, i)]
    phone = '<div class="phone" style="z-index:%d;left:%.1fpx;top:%.1fpx;width:%.1fpx;transform:rotate(%ddeg)"><img src="%s"></div>'
    label = 1.12 * ty["sub"]
    taken = [(0, 0, cw, ch * HEAD_TOP + headline(s, slides[i][4])) if kinds[i] != "v" else (0, ch * (1 - HEAD_TOP) - headline(s, slides[i][4]), cw, ch)]
    for n in range(max(0, i - 1), min(len(slides), i + 2)):         # the neighbours too: a phone or a shadow can cross the cut
        shift, kind, raw = (n - i) * cw, kinds[n], uri(slides[n][1])
        left, top, wide = spot = place(s, kind, slides[n][4])
        box = focus[n] if n < len(focus) and cw < .6 * ch else None         # measured on a phone's screen, an iPad's is laid out differently
        words = tags[n][:2] if n < len(tags) else ()
        ys = top - .9 * label, ch * .88 if kind == "r" else top + ch * .12
        if kind == "h":
            if len(slides) > 1:
                things.append(phone % (2, shift + cw * .45, top + ch * .05, wide * .86, 9, uri(slides[1][1])))
            left, top, wide = cw * .055, top - ch * .03, wide * .92
            things.append(phone % (4, shift + left, top, wide, -5, raw))
            ys = top - .2 * label, ch * .88
        else:
            things.append(phone % (4, shift + left, top, wide, 0, raw))
            if box:
                x, y, bw, bh, size = part(s, box, spot)
                w = (wide - 2 * ph["pad"]) * size
                things.append('<div class="part" style="left:%.1fpx;top:%.1fpx;width:%.1fpx;height:%.1fpx;border-radius:%dpx"><img src="%s" style="width:%.1fpx;left:%.1fpx;top:%.1fpx"></div>' % (
                    shift + x, y, bw, bh, ph["inner_radius"] * .36, raw, w, -box[0] * w, -box[1] * w * s["tall"]))
                ys = y - 1.5 * label, y + bh - .5 * label           # on the corners of the enlarged part
                if n == i:
                    taken.append((x, y, x + bw, y + bh))
        for k, text in enumerate(words):                            # the first on the left, the second lower on the right
            things.append('<div class="tag" style="z-index:7;%s:%dpx;top:%dpx;transform:rotate(%ddeg)">%s</div>' % (
                ("left", "right")[k], cw * .035 + (shift, -shift)[k], ys[k], (-4, 4)[k], shots.shown(text)))
            if n == i:
                taken.append(tag_box(s, k, ys[k], text))
    _, _, l1, l2, sub_text = slides[i]
    kind = kinds[i]
    if art:                                                 # one on every cut, floating on the band
        size = cw * CUT_ART
        for cut in (i, i + 1):
            if 0 < cut < len(slides):
                things.append('<img alt="" src="%s" style="position:absolute;z-index:5;width:%dpx;left:%dpx;top:%dpx;transform:translateY(-50%%)">' % (
                    art[(cut - 1) % len(art)], size, round((cut - i) * cw - size / 2), middle(cut) * ch - HALF * ch))
                x, y = (cut - i) * cw, (middle(cut) - HALF) * ch
                high = size * (tall[(cut - 1) % len(art)] if tall else 1)
                taken.append((x - size / 2, y - high / 2, x + size / 2, y + high / 2))
    if i < len(own) and own[i]:
        src, spot, ratio = own[i]
        found = own_place(s, spot, ratio, taken)
        if not found:
            sys.exit("art of slide %s: no free place on the %s side. Try the other side, a smaller focus or fewer tags" % (slides[i][0], spot.split("-")[1]))
        things.append('<img class="own" alt="" src="%s" style="position:absolute;z-index:5;left:%.1fpx;top:%.1fpx;width:%.1fpx">' % ((src,) + found))
    side = round(cw * (1 - HEAD_WIDTH) / 2)
    h1, room = round(ty["h1"] * BIG), cw - 2 * side
    return PAGE.format(
        locale=locale, cw=cw, ch=ch, bg=th["bg"], fg=th["fg"], muted=th["muted"], font=th["font"], side=side, small=SMALL,
        head="%s:%dpx" % ("bottom" if kind == "v" else "top", round(ch * HEAD_TOP)), one="" if l2 else ' class="one"',
        h1=h1, ls=ty["letter_spacing"], sub=ty["sub"], tag=round(label), body=ph["body"], rad=ph["radius"], irad=ph["inner_radius"], pad=ph["pad"],
        drop=round(ch * .018), blur=round(ch * .035), pull=round(ch * .008), things="\n".join(things),
        l1=shots.shown(l1), l2=shots.shown(l2), sub_text=shots.shown(sub_text),
        script=shots._SCRIPT.format(ls=ty["letter_spacing"], h1=h1, h1w=room, h1min=ty["h1_min"], sub=ty["sub"], submin=ty["sub_min"]))


def ratio(path):
    """Height by width of a PNG or an SVG."""
    if path.suffix.lower() == ".svg":
        box = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', path.read_text())
        return float(box.group(2)) / float(box.group(1)) if box else 1
    w, h = rawstore.size(path) or (1, 1)
    return h / float(w)


def own_for(cfg):
    """The art inside each picture, (address, spot, height by width) or None, from the slide's own `art`."""
    out = []
    for slide in cfg.get("shots", "slides"):
        art = slide.get("art")
        if art is None:
            out.append(None)
            continue
        if not (isinstance(art, dict) and isinstance(art.get("src"), str) and art.get("spot", SPOTS[3]) in SPOTS):
            sys.exit('art of slide %s has to be {"src": a PNG or SVG, "spot": %s}, not %s' % (slide["name"], " or ".join(SPOTS), json.dumps(art)))
        path = cfg.root / os.path.expanduser(art["src"])
        if not path.is_file():
            sys.exit("art of slide %s: missing %s" % (slide["name"], path))
        out.append((path.resolve().as_uri(), art.get("spot", SPOTS[3]), ratio(path)))
    return out


def tags_for(cfg, locale):
    """The labels of each slide in this language: from its headlines file, or from aso.json for the app's own."""
    slides, src = cfg.get("shots", "slides"), cfg.get("shots", "headlines", default=None)
    path = cfg.root / src / ("%s.json" % locale) if src else None
    if path and path.exists():
        texts = {x.get("id"): x for x in json.loads(path.read_text())}
        found = [texts.get(x["name"], {}).get("tags", []) for x in slides]
    else:
        found = [x.get("tags", []) for x in slides]
    found = [config.listed(t) for t in found]
    for slide, tags in zip(slides, found):
        if len(tags) > 2 or not all(isinstance(t, str) and 0 < len(t) <= TAG_MAX for t in tags):
            sys.exit("tags of slide %s has to be one or two short texts, up to %d letters, not %s" % (slide["name"], TAG_MAX, json.dumps(tags, ensure_ascii=False)))
    return found
