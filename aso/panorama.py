"""One long picture cut into slides: phones and shapes cross the edges, so swiping joins them up.

Same config, captures and headlines as aso/shots.py. Each slide is drawn as its own page that also holds
its neighbours' phones and shapes, shifted by one picture width. Three looks, `shots.look`:

circles  three layouts take turns, and the headline moves with them: top left, bottom inside a circle, top centre
hills    one hill in the accent colour runs under all of them; straight phones, headline above and below in turn
ribbon   a silk band in the app's colour, large phones and headlines: aso/ribbon.py
"""
import math, os, sys

from . import config, ribbon, shots

# x, w and r in canvas widths, top and y in canvas heights; x is the phone's middle.
# top, w and r are wishes: place() lowers, narrows or widens them until everything fits.
PHONE = {"a": dict(x=.72, top=.19, w=.74, turn=-9, z=2),
         "b": dict(x=.55, top=.032, w=.74, turn=7, z=3),
         "c": dict(x=.50, top=.19, w=.76, turn=0, z=5),
         "u": dict(x=.50, top=.19, w=.76, turn=0, z=5),
         "d": dict(x=.50, top=.035, w=.76, turn=0, z=5)}
LOOKS = {"circles": "abc", "hills": "ud"}
HILL = dict(y=.57, high=.12, back=.06)      # its middle, how far it goes up and down, and how much higher the paler one behind is
HILL_ART = dict(w=.34, z=3)                 # on every cut, standing on the hill
CIRCLE = {"a": dict(x=.20, y=.62, r=.42, z=1, colour=0),     # under the headline, never behind it
          "b": dict(x=.5, y=.98, r=.42, z=4, colour=1)}
# where the app's own art goes (`shots.art`, transparent PNG or SVG), on every "a" and "b" slide, taking turns
ART = {"a": dict(x=.12, y=.83, w=.44, z=1),
       "b": dict(x=1.02, y=.665, w=.32, z=4)}
HEAD_WIDTH = {"a": .86, "b": .66, "c": .86, "u": .86, "d": .86}     # "b" has to stay inside its circle
HEAD_TOP = .06      # from the picture's edge, in canvas heights; on "b" and "d" from the bottom
HEAD = {"a": "top:%(top)dpx;left:%(side)dpx;right:%(side)dpx;text-align:left",
        "b": "bottom:%(top)dpx;left:%(side)dpx;right:%(side)dpx;text-align:center",
        "c": "top:%(top)dpx;left:%(side)dpx;right:%(side)dpx;text-align:center"}
HEAD.update(u=HEAD["c"], d=HEAD["b"])

PAGE = """<!doctype html><html lang="{locale}"><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{cw}px;height:{ch}px;overflow:hidden;background:{bg}}}
body{{position:relative;font-family:{font};color:{fg}}}
.head{{position:absolute;z-index:6;color:{line1};{head}}}
h1{{margin:0;white-space:nowrap;font-size:{h1}px;line-height:1.06;font-weight:800;letter-spacing:{ls}px}}
h1 span{{display:block;color:{line2};padding-bottom:6px}}
p{{margin:26px 0 0;font-size:{sub}px;line-height:1.3;color:{sub_colour};font-weight:500}} p:empty{{display:none}}
.circle{{position:absolute;border-radius:50%}}
.phone{{position:absolute;box-sizing:border-box;padding:{pad}px;border-radius:{rad}px;background:linear-gradient(145deg,{body});
  box-shadow:0 0 0 3px rgba(255,255,255,.14),0 60px 120px -30px rgba(0,0,0,.55)}}
.phone img{{display:block;width:100%;border-radius:{irad}px}}
</style></head><body>{things}
<div class="head"><h1>{l1}<span>{l2}</span></h1><p>{sub_text}</p></div>{script}
</body></html>"""


def layouts(count, look="circles"):
    """a b c a b c ... but never "a" last: its phone runs on into a next picture. Hills: u d u d ..."""
    kinds = LOOKS[look]
    out = [kinds[i % len(kinds)] for i in range(count)]
    if out[-1:] == ["a"]:
        out[-1] = "c"
    return out


def mix(colour, bg, share):
    pairs = zip(shots._rgb(colour).split(","), shots._rgb(bg).split(","))
    return "rgb(%s)" % ",".join(str(round(int(a) * share + int(b) * (1 - share))) for a, b in pairs)


def shape_colours(th):
    """`theme.shapes`, or soft ones: a paler background if it is dark, a hint of the accents if it is light."""
    if th.get("shapes"):
        return config.listed(th["shapes"]) * 2      # one colour does for both circles
    dark = sum(map(int, shots._rgb(th["bg"]).split(","))) < 384
    return [mix(c, th["bg"], .28) for c in ([th["muted"]] * 2 if dark else th["grad"])]


def mixable(th, command):
    odd = [c for c in [th["bg"], th["muted"]] + th["grad"] if not shots.is_hex(c)]
    if odd and not th.get("shapes"):
        sys.exit("%s mixes its shapes from theme.bg, muted and grad, which have to be hex for that, not %s. "
                 "Or name two colours in theme.shapes." % (command, ", ".join(odd)))


def hill(x):
    """How far down the hill's edge is, in canvas heights, x picture widths along: lowest under an "u", highest under a "d"."""
    return HILL["y"] + HILL["high"] * math.sin(math.pi * x)


def hills(s, count, i):
    """Both hills, as wide as all the pictures and shifted so that picture i shows. The same drawing in every picture."""
    (cw, ch), th = s["canvas"], s["theme"]
    draw = lambda up: "M0 %d" % ch + "".join("L%d %.1f" % (x * cw / 40., (hill(x / 40.) - up) * ch) for x in range(40 * count + 1)) + "V%dZ" % ch
    return ('<svg style="position:absolute;z-index:1;left:%dpx;top:0" width="%d" height="%d"><path fill="%s" d="%s"/><path fill="%s" d="%s"/></svg>'
            % (-i * cw, count * cw, ch, shape_colours(th)[0], draw(HILL["back"]), th["grad"][0], draw(0)))


def place(s, kind, sub):
    """(top and width of the phone, radius of the circle) in px, for one slide.

    The phone is whole, so the app's tab bar shows, and clear of the headline and the circle. That depends
    on the picture, on the capture (`tall`, height by width) and on whether there is a `sub` line."""
    (cw, ch), ty, pad, tall, p = s["canvas"], s["type"], s["phone"]["pad"], s["tall"], PHONE[kind]
    gap, wide = ch * .02, p["w"] * cw
    text = 2 * 1.06 * ty["h1"] + 6 + (26 + 2 * 1.3 * ty["sub"] if sub else 0)       # two lines each is the most
    sin, cos = math.sin(math.radians(abs(p["turn"]))), math.cos(math.radians(p["turn"]))
    top, floor, r = p["top"] * ch, ch * .96, None
    if kind in CIRCLE:
        r = CIRCLE[kind]["r"] * cw
    if kind == "b":     # the circle holds the text: its corners, from the top of the first letters down
        y = CIRCLE["b"]["y"] * ch
        r = max(r, math.hypot(y - (ch * (1 - HEAD_TOP) - text + .2 * ty["h1"]), HEAD_WIDTH["b"] / 2 * cw))
        floor = y - r - gap
    elif kind == "d":
        floor = ch * (1 - HEAD_TOP) - text - gap
    else:               # a tilted phone has one corner above its top
        rise = (wide * sin - ((wide - 2 * pad) * tall + 2 * pad) * (1 - cos)) / 2
        top = max(top, HEAD_TOP * ch + text + gap + rise)
    fits = (2 * (floor - top) + 2 * pad * (tall - 1) * (1 + cos)) / (tall * (1 + cos) + sin)
    return top, min(wide, fits), r


def build_html(s, locale, slides, i, uri, art=()):
    th, ty, ph = s["theme"], s["type"], s["phone"]
    cw, ch = s["canvas"]
    look = s["look"]
    kinds, things = layouts(len(slides), look), [hills(s, len(slides), i)] if look == "hills" else []
    for n in range(max(0, i - 1), min(len(slides), i + 2)):
        shift, kind = (n - i) * cw, kinds[n]        # whole widths, so both sides of a cut round the same way
        c, p = CIRCLE.get(kind), PHONE[kind]
        top, wide, r = place(s, kind, slides[n][4])
        if c:
            things.append('<div class="circle" style="z-index:%d;left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:%s"></div>' % (
                c["z"], shift + round(c["x"] * cw - r), c["y"] * ch - r, 2 * r, 2 * r, shape_colours(th)[c["colour"]]))
        things.append('<div class="phone" style="z-index:%d;left:%dpx;top:%dpx;width:%dpx;transform:rotate(%ddeg)"><img src="%s"></div>' % (
            p["z"], shift + round(p["x"] * cw - wide / 2), top, wide, p["turn"], uri(slides[n][1])))
        if art and kind in ART and not (kind == "b" and n == len(slides) - 1):      # half of it is in the next picture
            a = ART[kind]
            things.append('<img alt="" src="%s" style="position:absolute;z-index:%d;width:%dpx;left:%dpx;top:%dpx;transform:translateY(-50%%)">' % (
                art[sum(k in ART for k in kinds[:n]) % len(art)], a["z"], a["w"] * cw, shift + round((a["x"] - a["w"] / 2) * cw), a["y"] * ch))
        if art and look == "hills" and n < len(slides) - 1:         # the cut after this picture
            wide = HILL_ART["w"] * cw
            things.append('<img alt="" src="%s" style="position:absolute;z-index:%d;width:%dpx;left:%dpx;top:%dpx;transform:translateY(-50%%)">' % (
                art[n % len(art)], HILL_ART["z"], wide, shift + round(cw - wide / 2), hill(n + 1) * ch - wide * .42))
    _, _, l1, l2, sub_text = slides[i]
    # colours that read well on the background do so the other way round too, so on the hill the text has the background's
    line1, line2, sub_colour = [th["bg"]] * 3 if kinds[i] == "d" else (th["fg"], th["grad"][0], th["muted"])
    side = round(cw * (1 - HEAD_WIDTH[kinds[i]]) / 2)
    room = cw - 2 * side
    return PAGE.format(
        locale=locale, cw=cw, ch=ch, bg=th["bg"], fg=th["fg"], font=th["font"], line1=line1, line2=line2, sub_colour=sub_colour,
        h1=ty["h1"], ls=ty["letter_spacing"], sub=ty["sub"], body=ph["body"],
        rad=ph["radius"], irad=ph["inner_radius"], pad=ph["pad"], things="\n".join(things),
        head=HEAD[kinds[i]] % {"top": round(ch * HEAD_TOP), "side": side}, l1=shots.shown(l1), l2=shots.shown(l2), sub_text=shots.shown(sub_text),
        script=shots._SCRIPT.format(ls=ty["letter_spacing"], h1=ty["h1"], h1w=room, h1min=min(ty["h1_min"], ty["h1_min"] * room // ty["h1_max_width"]),
                                    sub=ty["sub"], submin=ty["sub_min"]))


def run(cfg, locales, raw_root, out_root):
    if cfg.get("shots", "landscape", default=False):
        sys.exit("framed panorama is for portrait apps; use `framed shots` for this one")
    if "duo" in shots.devices(cfg):
        print("the iPhone Duo is left out, it lies flat: use `framed shots` for it")
        if shots.devices(cfg) == ["duo"]:
            sys.exit(1)
    s = shots._merged(cfg.get("shots"))
    rtl = [x for x in locales if x in s["rtl"]]
    if rtl:
        sys.exit("panorama does not do right-to-left languages yet: %s" % ", ".join(rtl))
    th, s["look"] = s["theme"], cfg.get("shots", "look", default="circles")
    if s["look"] not in list(LOOKS) + ["ribbon"]:
        sys.exit("shots.look: unknown %s -- known: %s" % (s["look"], ", ".join(list(LOOKS) + ["ribbon"])))
    mixable(th, "framed panorama")
    art = [(cfg.root / os.path.expanduser(p)) for p in config.listed(cfg.get("shots", "art", default=[])) if p]
    missing = [str(p) for p in art if not p.exists()]
    if missing:
        sys.exit("shots.art: missing " + ", ".join(missing))
    uris = [p.resolve().as_uri() for p in art]
    page = lambda *a: build_html(*a, art=uris)
    if s["look"] == "ribbon":
        from . import video         # it imports this file
        focus = [video.focus_of(x) for x in cfg.get("shots", "slides")]
        tags = {x: ribbon.tags_for(cfg, x) for x in locales}
        own, tall = ribbon.own_for(cfg), [ribbon.ratio(p) for p in art]
        page = lambda s, locale, *a: ribbon.build_html(s, locale, *a, art=uris, focus=focus, tags=tags[locale], own=own, tall=tall)
    shots.run(cfg, locales, raw_root, out_root, page=page, without=["duo"])
