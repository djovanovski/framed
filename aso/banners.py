"""The two wide pictures of an App Store page since iOS 27: the header on top of it, and the one in search results.

The store cuts them differently on each device, and only the safe area is always whole. So the headline and the
first phone stand there, and two more phones outside it.
"""
import math, pathlib, re, sys, tempfile

from . import chrome, config, panorama, rawstore, shots, video

# size and safe area (left, top, width, height), from Apple's page, read in December 2026:
# https://developer.apple.com/help/app-store-connect/reference/app-information/creative-assets-specifications/
KINDS = {"header": ((3840, 1646), (1097, 493, 1646, 661)),
         "search": ((3840, 2560), (836, 765, 2168, 1030))}

PAGE = """<!doctype html><html lang="{locale}" dir="{dir}"><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{cw}px;height:{ch}px;overflow:hidden;background:{bg}}}
body{{position:relative;font-family:{font};color:{fg}}}
.circle{{position:absolute;border-radius:50%}}
.phone{{position:absolute;box-sizing:border-box;background:linear-gradient(145deg,{body});
  box-shadow:0 0 0 3px rgba(255,255,255,.14),0 60px 140px -30px rgba(0,0,0,.6)}}
.phone img{{display:block;width:100%}}
.head{{position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;display:flex;align-items:center}}
h1{{margin:0;width:100%;font-size:{h1}px;line-height:1.06;font-weight:800;letter-spacing:-.025em;text-wrap:balance}}
h1 span{{display:block;text-wrap:balance;color:{accent}}}
</style></head><body>{things}
<div class="head"><h1>{l1} <span>{l2}</span></h1></div>
<script>const h=document.querySelector('h1');let s={h1};
while((h.scrollWidth>{w}||h.offsetHeight>{h}*.94)&&s>20)h.style.fontSize=(s-=2)+'px'</script>
</body></html>"""


def phone(s, tall, uri, x, top, wide, turn):
    """One phone, its middle at x; bezel and corners as on the store pictures."""
    p = s["phone"]
    k = wide / float(p["width"] + 2 * p["pad"])
    return ('<div class="phone" style="left:%dpx;top:%dpx;width:%dpx;padding:%dpx;border-radius:%dpx;transform:rotate(%ddeg)">'
            '<img src="%s" style="border-radius:%dpx"></div>' % (x - wide / 2, top, wide, p["pad"] * k, p["radius"] * k, turn, uri, p["inner_radius"] * k))


def build_html(s, locale, kind, l1, l2, captures):
    """`captures`: [(address, height by width)], the first one for the phone next to the headline."""
    (cw, ch), (x, y, w, h) = KINDS[kind]
    th, tall = s["theme"], captures[0][1]
    wide = w * (.36 if tall > 1.5 else .42 if tall > 1 else .5)
    top = y - .1 * h if tall > 1 else (ch - wide * tall) / 2       # upright: its top is in the safe area, the rest may be cut
    colours = panorama.shape_colours(th)
    things = ['<div class="circle" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:%s"></div>' % (cx * cw - r * cw, cy * ch - r * cw, 2 * r * cw, 2 * r * cw, c)
              for cx, cy, r, c in ((.1, .1, .24, colours[0]), (.86, 1., .27, colours[1]))]
    for (uri, t), turn in zip(captures[1:], (-9, 9)):
        side = wide * (1.05 if t > 1 else .9)
        half = side * (math.cos(math.radians(9)) + t * math.sin(math.radians(9))) / 2
        middle = min(x * .42, x - .03 * w - half)       # clear of the safe area, so clear of the headline
        things.append(phone(s, t, uri, middle if turn < 0 else cw - middle, (ch - side * t) / 2, side, turn))
    rtl = locale in s["rtl"]
    things.append(phone(s, tall, captures[0][0], x + wide * .5 if rtl else x + w - wide * .5, top, wide, 0))
    room = w - wide - .05 * w
    return PAGE.format(locale=locale, dir="rtl" if rtl else "ltr", cw=cw, ch=ch, bg=th["bg"], fg=th["fg"], accent=th["grad"][0], font=th["font"],
                       body=s["phone"]["body"], x=round(x + w - room if rtl else x), y=y, w=round(room), h=h, h1=round(h * .24),
                       l1=shots.shown(l1), l2=shots.shown(l2), things="\n".join(things))


def run(cfg, args, raw_root, out_root):
    args = list(args)
    locale = args.pop(0) if args and re.match(r"[A-Za-z]{2,3}(-\w+)*$", args[0]) else cfg.base_locale
    apple = [d for d in shots.devices(cfg) if d in ("iphone", "ipad")]
    if not apple:
        sys.exit("aso banners needs \"iphone\" or \"ipad\" in shots.devices")
    s = shots.for_device(shots._merged(cfg.get("shots")), apple[0])
    panorama.mixable(s["theme"], "aso banners")
    slides = shots.slides_for(cfg, s, locale)
    numbers = args or config.listed(cfg.get("shots", "banners", default=range(1, min(3, len(slides)) + 1)))
    chosen = video.pick(slides, numbers)[:3]
    folder = rawstore.folder(cfg, raw_root, apple[0], locale)
    captures = [folder / ("%s.png" % x[1]) for x in chosen]
    missing = [str(p) for p in captures if not p.exists()]
    if missing:
        sys.exit("missing: " + ", ".join(missing))
    shapes = [h / float(w) for w, h in [rawstore.size(p) or s["canvas"] for p in captures]]
    out = out_root / locale
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        fresh = tmp / "fresh"
        fresh.mkdir()
        for kind, ((cw, ch), _) in KINDS.items():
            doc = tmp / (kind + ".html")
            doc.write_text(build_html(s, locale, kind, chosen[0][2], chosen[0][3], list(zip([p.resolve().as_uri() for p in captures], shapes))), encoding="utf-8")
            chrome.render(doc, cw, ch, fresh / (kind + ".png"), "%s/chrome-%s" % (tmp, kind), virtual_time_budget=s["virtual_time_budget"])
        chrome.swap([out / (k + ".png") for k in KINDS if (out / (k + ".png")).exists()], fresh.glob("*.png"), out)
    for kind in KINDS:
        print("wrote", out / (kind + ".png"))
