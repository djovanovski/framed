"""Store pictures: a two-colour headline above a phone, or beside it in a sideways app.

Everything that differs between apps is config: canvas, theme colours, font stack,
the auto-fit behaviour, the slide list and the headline source. The HTML template is
code; the tokens it interpolates are data.
"""
import html, json, pathlib, re, sys, tempfile

from . import chrome, config, rawstore

DEFAULTS = {
    "canvas": [1320, 2868],
    "theme": {
        "bg": "#0B0D0A",
        "fg": "#F4F6EF",
        "muted": "#9AA292",
        "grad": ["#C6F45A", "#7EE0B5"],
        "grad_alpha": [".38", ".16"],
        "font": "-apple-system,'SF Pro Rounded','SF Pro Display',system-ui,sans-serif",
    },
    "type": {
        "h1": 112, "h1_min": 64, "h1_max_width": 1180,
        "sub": 46, "sub_min": 32,
        "letter_spacing": "-2.5",
        "nowrap": True,       # a long line gets smaller; False lets it wrap
        "span_pad": 6,        # px below the gradient line, 0 for none
        "autofit": True,      # the shrink-to-fit script
    },
    "phone": {
        "top": 720, "width": 1040, "radius": 170, "inner_radius": 140, "pad": 30,
        "body": "#4a4d44,#141611 40%,#2e3029",
        "glow_alpha": ".5",
    },
    "sizes": {},              # {"iphone": [1320, 2868]}, for a store that changed its sizes
    "rtl": [],
    "landscape": False,       # the app runs sideways, so do the captures and the pictures
    "look": "circles",        # of `framed panorama`, see aso/panorama.py
    "html_attrs": True,       # dir and lang on <html>
    "virtual_time_budget": 2000,
}

# What changes when the same slides are drawn for another device. Colours and text stay the app's own;
# its own canvas, type and phone sizes count for the upright iPhone only.
# Android is 9:16 because Google Play asks for that (1080x1920 or more) before it promotes an app.
DEVICES = {
    "iphone": {"tag": "iphone69"},
    "ipad": {"tag": "ipad13", "canvas": [2064, 2752],
             "type": {"h1": 150, "h1_min": 84, "h1_max_width": 1924, "sub": 58, "sub_min": 40},
             "phone": {"top": 700, "width": 1480, "radius": 96, "inner_radius": 70, "pad": 30}},
    "android": {"tag": "android", "canvas": [1080, 1920],
                "type": {"h1": 88, "h1_min": 50, "h1_max_width": 940, "sub": 38, "sub_min": 26},
                "phone": {"top": 480, "width": 620, "radius": 76, "inner_radius": 56, "pad": 22}},
}
# The foldable, open and lying flat: wider than high, whichever way the app runs on other phones.
DEVICES["duo"] = {"tag": "duo", "canvas": [2853, 2007],
                  "type": {"h1": 150, "h1_min": 84, "h1_max_width": 2713, "sub": 58, "sub_min": 40},
                  "phone": {"top": 590, "width": 1800, "radius": 120, "inner_radius": 96, "pad": 28}}

# The same for an app that runs sideways: headline on the left of a phone, above an iPad.
LANDSCAPE = {
    "iphone": {"canvas": [2868, 1320],
               "type": {"h1": 124, "h1_min": 44, "h1_max_width": 800, "sub": 46, "sub_min": 32},
               "phone": {"beside": 800, "width": 1740, "radius": 130, "inner_radius": 100, "pad": 30}},
    "ipad": {"canvas": [2752, 2064],
             "type": {"h1": 150, "h1_min": 84, "h1_max_width": 2612, "sub": 58, "sub_min": 40},
             "phone": {"top": 620, "width": 1770, "radius": 90, "inner_radius": 64, "pad": 30}},
    "android": {"canvas": [1920, 1080],
                "type": {"h1": 84, "h1_min": 30, "h1_max_width": 540, "sub": 34, "sub_min": 24},
                "phone": {"beside": 540, "width": 1156, "radius": 76, "inner_radius": 56, "pad": 22}},
}
LANDSCAPE["duo"] = DEVICES["duo"]
BESIDE = """.head{{top:50%;left:{side}px;right:auto;width:{beside}px;padding:0;text-align:{align};transform:translateY(-50%)}}
.phone{{top:50%;left:auto;right:{side}px;transform:translateY(-50%)}}
"""

_SCRIPT = """
<script>
// Shrink the headline until every line fits; long-word languages get smaller type, never clipped text.
const h=document.querySelector('h1'), p=document.querySelector('p'); let s={h1};
const fits=()=>h.scrollWidth<={h1w} && h.offsetHeight<=2*s*1.06+12;
while(!fits() && s>{h1min}){{s-=2;h.style.fontSize=s+'px';h.style.letterSpacing=(s>90?{ls}:{ls}*.4)+'px';}}
let ps={sub}; while(p.offsetHeight>ps*1.3*2+4 && ps>{submin}){{ps-=2;p.style.fontSize=ps+'px';}}
document.title=s+'/'+ps;
</script>"""

TEMPLATE = """<!doctype html><html{html_attrs}><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{cw}px;height:{ch}px;overflow:hidden;background:{bg}}}
body{{font-family:{font};color:{fg};position:relative;
  background:radial-gradient(1100px 900px at 85% -5%,rgba({g0rgb},{ga0}),transparent 70%),
             radial-gradient(900px 700px at 0% 30%,rgba({g1rgb},{ga1}),transparent 70%),{bg}}}
.head{{position:absolute;top:150px;left:0;right:0;text-align:center;padding:0 70px}}
h1{{margin:0;{h1nowrap}font-size:{h1}px;line-height:1.06;font-weight:800;letter-spacing:{ls}px}}
h1 span{{display:block;{spannowrap}background:linear-gradient(90deg,{g0},{g1});-webkit-background-clip:text;color:transparent{spanpad}}}
p{{margin:34px 0 0;font-size:{sub}px;line-height:1.3;color:{muted};font-weight:500}}
.phone{{position:absolute;left:50%;top:{ptop}px;width:{pw}px;transform:translateX(-50%);
  padding:{ppad}px;border-radius:{prad}px;background:linear-gradient(145deg,{pbody});
  box-shadow:0 0 0 3px rgba(255,255,255,.14),0 80px 160px -40px rgba(0,0,0,.9),0 40px 120px -40px rgba({g0rgb},{glow})}}
.phone img{{display:block;width:100%;height:auto;border-radius:{pirad}px}}
</style></head><body>
<div class="head"><h1>{l1}<span>{l2}</span></h1><p>{sub_text}</p></div>
<div class="phone"><img src="{img}"></div>{script}
</body></html>"""


def is_hex(colour):
    return bool(re.match(r"#([0-9a-fA-F]{3}){1,2}$", colour))


def _rgb(hex_colour):
    h = hex_colour.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "%d,%d,%d" % (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _merged(cfg_shots):
    out = {}
    for k, v in DEFAULTS.items():
        if isinstance(v, dict):
            merged = dict(v)
            merged.update(cfg_shots.get(k, {}) or {})
            out[k] = merged
        else:
            out[k] = cfg_shots.get(k, v)
    out["rtl"] = config.listed(out["rtl"])
    return out


def devices(cfg):
    """The devices this app wants pictures for, `shots.devices`; iPhone alone if it does not say."""
    wanted = config.listed(cfg.get("shots", "devices", default=["iphone"]))
    bad = [d for d in wanted if d not in DEVICES]
    if bad or not wanted:
        sys.exit("shots.devices: unknown %s -- known: %s" % (", ".join(map(str, bad)) or "(empty)", ", ".join(DEVICES)))
    return wanted


def for_device(s, device):
    preset = LANDSCAPE[device] if s["landscape"] else DEVICES[device]
    canvas, ty, ph = preset.get("canvas", s["canvas"]), dict(s["type"], **preset.get("type", {})), dict(s["phone"], **preset.get("phone", {}))
    size = s["sizes"].get(device)
    if size:        # everything grows or shrinks with the picture
        if not (isinstance(size, list) and len(size) == 2 and all(type(n) is int and n > 0 for n in size)) or (size[0] > size[1]) != (canvas[0] > canvas[1]):
            sys.exit("shots.sizes: %s has to be [width, height] in pixels, %s, not %s" % (device, "wider than high" if canvas[0] > canvas[1] else "higher than wide", json.dumps(size)))
        wide, high = size[0] / float(canvas[0]), size[1] / float(canvas[1])
        k = min(wide, high)
        ty.update({n: round(ty[n] * k) for n in ("h1", "h1_min", "sub", "sub_min")}, h1_max_width=round(ty["h1_max_width"] * wide))
        ph.update({n: round(ph[n] * k) for n in ("width", "radius", "inner_radius", "pad")}, **{n: round(ph[n] * r) for n, r in (("top", high), ("beside", wide)) if n in ph})
        canvas = size
    return dict(s, canvas=canvas, type=ty, phone=ph)


def shown(text):
    """A headline is text, not HTML: "<" is drawn, and "&amp;" still means "&"."""
    return html.escape(html.unescape(text or ""), quote=False)


def build_html(s, locale, l1, l2, sub_text, img_uri):
    """The exact HTML that gets screenshotted. Pure function,
    so it can be tested without launching Chrome."""
    th, ty, ph = s["theme"], s["type"], s["phone"]
    cw, ch = s["canvas"]
    g0, g1 = th["grad"]
    ga0, ga1 = th["grad_alpha"]
    script = _SCRIPT.format(ls=ty["letter_spacing"], h1=ty["h1"], h1w=ty["h1_max_width"], h1min=ty["h1_min"],
                            sub=ty["sub"], submin=ty["sub_min"]) if ty["autofit"] else ""
    attrs = (' dir="%s" lang="%s"' % ("rtl" if locale in set(s["rtl"]) else "ltr", locale)
             if s["html_attrs"] else "")
    beside = ph.get("beside")       # the headline's width when it sits next to the phone
    return (TEMPLATE.replace("</style>", BESIDE + "</style>") if beside else TEMPLATE).format(
        beside=beside, side=(cw - (beside or 0) - ph["width"] - 2 * ph["pad"]) // 3, align="right" if locale in s["rtl"] else "left",
        html_attrs=attrs, cw=cw, ch=ch,
        bg=th["bg"], fg=th["fg"], muted=th["muted"], font=th["font"],
        g0=g0, g1=g1, g0rgb=_rgb(g0), g1rgb=_rgb(g1), ga0=ga0, ga1=ga1,
        h1=ty["h1"], ls=ty["letter_spacing"], sub=ty["sub"],
        h1nowrap="white-space:nowrap;" if ty["nowrap"] else "",
        spannowrap="white-space:nowrap;" if ty["nowrap"] else "",
        spanpad=(";padding-bottom:%dpx" % ty["span_pad"]) if ty["span_pad"] else "",
        ptop=ph["top"], pw=ph["width"], prad=ph["radius"],
        pirad=ph["inner_radius"], ppad=ph["pad"], pbody=ph["body"], glow=ph["glow_alpha"],
        l1=shown(l1), l2=shown(l2), sub_text=shown(sub_text), img=img_uri, script=script,
    )


def slides_for(cfg, s, locale):
    slides = cfg.get("shots", "slides")
    base = [(x["name"], x["raw"], x.get("line1", ""), x.get("line2", ""), x.get("sub", ""))
            for x in slides]
    src = cfg.get("shots", "headlines", default=None)
    if src is None:
        if locale != cfg.base_locale:
            sys.exit("no headlines for %s: shots.headlines is not set in aso.json, so there is only the text in shots.slides" % locale)
        return base
    path = cfg.root / src / ("%s.json" % locale)
    if not path.exists():
        # base locale may carry its text inline in the slide list
        if locale == cfg.base_locale:
            return base
        sys.exit("%s: no headlines at %s" % (locale, path))
    texts = {x.get("id"): x for x in json.loads(path.read_text())}
    missing = [x[0] for x in base if x[0] not in texts]
    if missing:
        sys.exit("%s has no headline with the id %s" % (path, ", ".join(missing)))
    return [(name, raw, *(texts[name].get(k, "") for k in ("line1", "line2", "sub")))
            for name, raw, _, _, _ in base]


def one_page(s, locale, slides, i, uri):
    _, raw, l1, l2, sub_text = slides[i]
    return build_html(s, locale, l1, l2, sub_text, uri(raw))


def render_locale(cfg, locale, raw_root, out_root, tmp, device="iphone", page=one_page):
    s = for_device(_merged(cfg.get("shots")), device)
    cw, ch = s["canvas"]
    raw_dir = rawstore.folder(cfg, raw_root, device, locale)
    slides = slides_for(cfg, s, locale)

    tag = DEVICES[device]["tag"]
    if device != "iphone":
        odd = [x[0] for x in slides if "iphone69" not in x[0]]
        if odd:
            sys.exit("slide names need iphone69 in them to be drawn for %s: %s" % (device, ", ".join(odd)))
        slides = [(x[0].replace("iphone69", tag, 1),) + x[1:] for x in slides]

    missing = [raw for _, raw, _, _, _ in slides if not (raw_dir / ("%s.png" % raw)).exists()]
    if missing:
        sys.exit("%s: missing raw captures in %s: %s" % (locale, raw_dir, ", ".join(missing)))
    captures = [raw_dir / ("%s.png" % raw) for _, raw, _, _, _ in slides]
    rawstore.check_turn(captures, cw > ch, "with the iPhone Duo open and flat" if device == "duo" else "or change shots.landscape")
    s["tall"] = max(h / float(w) for w, h in [rawstore.size(p) or (cw, ch) for p in captures])

    out_dir = out_root / locale
    out_dir.mkdir(parents=True, exist_ok=True)
    if device == "iphone":
        stale = out_dir.glob(cfg.get("shots", "clean_glob", default="*_iphone69_*.png"))
    else:       # by position: another device's slide may have this word in its name
        stale = [p for p in out_dir.glob("*.png") if re.match(r"[^_]+_%s_" % tag, p.name)]

    fresh = pathlib.Path(tempfile.mkdtemp(dir=tmp))
    for i, (name, _, _, _, _) in enumerate(slides):
        doc = pathlib.Path(tmp) / ("%s-%s.html" % (locale, name))
        doc.write_text(page(s, locale, slides, i, lambda raw: (raw_dir / ("%s.png" % raw)).as_uri()))
        chrome.render(doc, cw, ch, fresh / ("%s.png" % name),
                      "%s/chrome-%s-%s" % (tmp, locale, name),
                      virtual_time_budget=s["virtual_time_budget"])
    chrome.swap(stale, fresh.glob("*.png"), out_dir)
    print("wrote", locale, "" if device == "iphone" else device, flush=True)


def run(cfg, locales, raw_root, out_root=None, page=one_page, without=()):
    out_root = out_root or cfg.path_for("shots", "out", default="marketing/screenshots")
    with tempfile.TemporaryDirectory() as tmp:
        for locale in locales:
            for device in [d for d in devices(cfg) if d not in without]:
                render_locale(cfg, locale, raw_root, out_root, tmp, device, page)
