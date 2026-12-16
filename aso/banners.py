"""The wide pictures: the header and the search results picture of the App Store (since iOS 27), and the feature graphic of Google Play.

A store cuts them differently in each place, and only the safe area is always whole. So the headline and the
first phone stand there, and two more phones outside it. Google advises against devices, so there it is only the screens.
"""
import math, pathlib, re, sys, tempfile

from . import chrome, config, panorama, rawstore, shots, video

# size and safe area (left, top, width, height), from Apple's page, read in December 2026:
# https://developer.apple.com/help/app-store-connect/reference/app-information/creative-assets-specifications/
KINDS = {"header": ((3840, 1646), (1097, 493, 1646, 661)),
         "search": ((3840, 2560), (836, 765, 2168, 1030)),
# Google Play wants 1024x500 without transparency and says to keep to the middle, but gives no numbers, so this safe area is our own:
# https://support.google.com/googleplay/android-developer/answer/9866151
         "feature": ((1024, 500), (172, 50, 680, 400))}

PAGE = """<!doctype html><html lang="{locale}" dir="{dir}"><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{cw}px;height:{ch}px;overflow:hidden;background:{bg}}}
body{{position:relative;font-family:{font};color:{fg}}}
.circle{{position:absolute;border-radius:50%}}
.phone{{position:absolute;box-sizing:border-box;background:linear-gradient(145deg,{body});
  box-shadow:0 0 0 {line}px rgba(255,255,255,.14),0 {drop}px {blur}px -{less}px rgba(0,0,0,.6)}}
.phone img{{display:block;width:100%}}
.head{{position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;display:flex;align-items:center}}
h1{{margin:0;width:100%;font-size:{h1}px;line-height:1.06;font-weight:800;letter-spacing:-.025em;text-wrap:balance}}
h1 span{{display:block;text-wrap:balance;color:{accent}}}
</style></head><body>{things}
<div class="head"><h1>{l1} <span>{l2}</span></h1></div>
<script>const h=document.querySelector('h1');let s={h1};
while((h.scrollWidth>{w}||h.offsetHeight>{h}*.94)&&s>20)h.style.fontSize=(s-=2)+'px'</script>
</body></html>"""


def phone(s, tall, uri, x, top, wide, turn, bare):
    """One phone, its middle at x; bezel and corners as on the store pictures. `bare`: only its screen."""
    p = dict(s["phone"], pad=0, radius=s["phone"]["inner_radius"]) if bare else s["phone"]
    k = wide / float(p["width"] + 2 * p["pad"])
    return ('<div class="phone" style="left:%dpx;top:%dpx;width:%dpx;padding:%dpx;border-radius:%dpx;transform:rotate(%ddeg)">'
            '<img src="%s" style="border-radius:%dpx"></div>' % (x - wide / 2, top, wide, p["pad"] * k, p["radius"] * k, turn, uri, p["inner_radius"] * k))


def build_html(s, locale, kind, l1, l2, captures):
    """`captures`: [(address, height by width)], the first one for the phone next to the headline."""
    (cw, ch), (x, y, w, h) = KINDS[kind]
    th, tall, bare, k = s["theme"], captures[0][1], kind == "feature", cw / 3840.
    wide = w * (.36 if tall > 1.5 else .42 if tall > 1 else .5)
    top = y - .1 * h if tall > 1 else (ch - wide * tall) / 2       # upright: its top is in the safe area, the rest may be cut
    if bare:        # seen small, so as much of the screen as fits, from its top
        top = max(top + .06 * h, (ch - wide * tall) / 2)
    colours = panorama.shape_colours(th)
    things = ['<div class="circle" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:%s"></div>' % (cx * cw - r * cw, cy * ch - r * cw, 2 * r * cw, 2 * r * cw, c)
              for cx, cy, r, c in ((.1, .1, .24, colours[0]), (.86, 1., .27, colours[1]))]
    for (uri, t), turn in zip(captures[1:], (-9, 9)):
        side = wide * (1.05 if t > 1 else .9)
        half = side * (math.cos(math.radians(9)) + t * math.sin(math.radians(9))) / 2
        middle = min(x * .42, x - .03 * w - half)       # clear of the safe area, so clear of the headline
        things.append(phone(s, t, uri, middle if turn < 0 else cw - middle, (ch - side * t) / 2, side, turn, bare))
    rtl = locale in s["rtl"]
    things.append(phone(s, tall, captures[0][0], x + wide * .5 if rtl else x + w - wide * .5, top, wide, 0, bare))
    room = w - wide - .05 * w
    return PAGE.format(locale=locale, dir="rtl" if rtl else "ltr", cw=cw, ch=ch, bg=th["bg"], fg=th["fg"], accent=th["grad"][0], font=th["font"],
                       body=s["phone"]["body"], x=round(x + w - room if rtl else x), y=y, w=round(room), h=h, h1=round(h * (.17 if bare else .24)),
                       line=max(1, round(3 * k)), drop=round(60 * k), blur=round(140 * k), less=round(30 * k),
                       l1=shots.shown(l1), l2=shots.shown(l2), things="\n".join(things))


def run(cfg, args, raw_root, out_root):
    args = list(args)
    locale = args.pop(0) if args and re.match(r"[A-Za-z]{2,3}(-\w+)*$", args[0]) else cfg.base_locale
    wanted = shots.devices(cfg)
    jobs = [(d, kinds) for d, kinds in ((next((d for d in wanted if d in ("iphone", "ipad")), None), ("header", "search")),
                                        ("android" if "android" in wanted else None, ("feature",))) if d]
    if not jobs:
        sys.exit("framed banners needs \"iphone\", \"ipad\" or \"android\" in shots.devices")
    pages, missing = [], []
    for device, kinds in jobs:
        s = shots.for_device(shots._merged(cfg.get("shots")), device)
        panorama.mixable(s["theme"], "framed banners")
        slides = shots.slides_for(cfg, s, locale)
        numbers = args or config.listed(cfg.get("shots", "banners", default=range(1, min(3, len(slides)) + 1)))
        chosen = video.pick(slides, numbers)[:3]
        folder = rawstore.folder(cfg, raw_root, device, locale)
        captures = [folder / ("%s.png" % x[1]) for x in chosen]
        missing += [str(p) for p in captures if not p.exists()]
        pages.append((s, kinds, chosen[0], captures))
    if missing:
        sys.exit("missing: " + ", ".join(missing))
    out = out_root / locale
    out.mkdir(parents=True, exist_ok=True)
    made = [kind for _, kinds in jobs for kind in kinds]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        fresh = tmp / "fresh"
        fresh.mkdir()
        for s, kinds, first, captures in pages:
            shapes = [h / float(w) for w, h in [rawstore.size(p) or s["canvas"] for p in captures]]
            for kind in kinds:
                (cw, ch), _ = KINDS[kind]
                doc = tmp / (kind + ".html")
                doc.write_text(build_html(s, locale, kind, first[2], first[3], list(zip([p.resolve().as_uri() for p in captures], shapes))), encoding="utf-8")
                chrome.render(doc, cw, ch, fresh / (kind + ".png"), "%s/chrome-%s" % (tmp, kind), virtual_time_budget=s["virtual_time_budget"])
        chrome.swap([out / (k + ".png") for k in made if (out / (k + ".png")).exists()], fresh.glob("*.png"), out)
    for kind in made:
        print("wrote", out / (kind + ".png"))
