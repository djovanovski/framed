"""The README's moving long pictures: the real `framed panorama` pages, side by side, that build themselves and are then cut.

python3 joined.py <aso.json> <page.html>
node film.mjs <page.html> 1760 640 <folder> 25 && cd <folder> && img2webp -loop 0 -kmin 20 -kmax 60 -lossy -q 72 -d 40 0*.png -o <repo>/assets/<name>.webp
Without film.mjs the page just plays.
"""
import html, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from aso import config, panorama, rawstore, shots    # noqa: E402

PAGE = """<!doctype html><meta charset="utf-8"><style>
html,body{margin:0;background:transparent;overflow:hidden}iframe{border:0;position:absolute;left:0;top:0;transform-origin:0 0}
.cut{position:absolute;top:0;overflow:hidden}</style>%s<script>
const LENGTH = 7, STILL = 4.5, CW = %d, CH = %d, W = 1760, GAP = 10
const cuts = [...document.querySelectorAll(".cut")], N = cuts.length, w = (W - GAP * (N - 1)) / N, scale = w / CW, h = CH * scale
const clamp = x => Math.min(1, Math.max(0, x)), part = (t, a, b) => clamp((t - a) / (b - a)), out = k => 1 - (1 - k) ** 4, both = k => k < .5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2
const back = (k, s = 1.4) => 1 + (s + 1) * (k - 1) ** 3 + s * (k - 1) ** 2
let things
function find() {        // a thing that crosses a cut is in two pages: its place in the long picture gives both the same time
  things = cuts.flatMap((cut, i) => {
    const doc = cut.firstChild.contentDocument
    return [...doc.querySelectorAll(".circle,.phone,body>img,body>svg,.head")].map(el => {
      const kind = el.tagName == "svg" ? "hill" : el.tagName == "IMG" ? "art" : el.className
      return { el, kind, turn: el.style.transform, at: kind == "hill" ? 0 : kind == "head" ? i : (el.offsetLeft + el.offsetWidth / 2) / CW + i - .5 }
    })
  })
}
function seek(t) {
  if (!things) find()
  const gone = part(t, 6.6, 6.95), split = out(part(t, 2.75, 3.3))
  cuts.forEach((c, i) => {
    const x = i * (w + GAP), tight = (W - w * N) / 2 + i * w
    Object.assign(c.style, { left: tight + (x - tight) * split + "px", width: w + .6 * (1 - split) + "px", height: h + "px", borderRadius: 16 * split + "px", opacity: part(t, 0, .25) * (1 - gone) })
    c.firstChild.style.transform = `scale(${scale})`
  })
  for (const { el, kind, turn, at } of things) {
    const from = { hill: .1, circle: .15, phone: .4, art: .95, head: .8 }[kind] + at * .16, k = part(t, from, from + (kind == "hill" ? 1 : .65))
    const s = el.style
    if (kind == "hill") s.transform = `translateY(${(1 - out(k)) * CH * .62}px)`
    if (kind == "circle") s.transform = `scale(${Math.max(0, back(k))})`
    if (kind == "phone") s.transform = `translateY(${(1 - back(k, .9)) * CH}px) ${turn}`
    if (kind == "art") s.transform = `${turn} scale(${Math.max(0, back(k, 2))}) rotate(${(1 - out(k)) * -120}deg)`
    if (kind == "head") { s.transform = `translateY(${(1 - out(k)) * 90}px)`; s.opacity = k }
  }
}
addEventListener("load", () => { if (!location.hash) { const t0 = performance.now(); (function play() { seek((performance.now() - t0) / 1000 %% LENGTH); requestAnimationFrame(play) })() } })
</script>"""

cfg = config.Config(sys.argv[1])
s = shots._merged(cfg.get("shots"))
raw = rawstore.folder(cfg, rawstore.resolve(cfg), "iphone", cfg.base_locale)
slides = shots.slides_for(cfg, s, cfg.base_locale)
uri = lambda name: (raw / (name + ".png")).resolve().as_uri()
s["tall"] = max(h / float(w) for w, h in (rawstore.size(raw / (x[1] + ".png")) for x in slides))
art = [(cfg.root / p).resolve().as_uri() for p in cfg.get("shots", "art", default=[])]
cw, ch = s["canvas"]
pages = "".join('<div class="cut"><iframe width="%d" height="%d" srcdoc="%s"></iframe></div>' % (
    cw, ch, html.escape(panorama.build_html(s, cfg.base_locale, slides, i, uri, art))) for i in range(len(slides)))
pathlib.Path(sys.argv[2]).write_text(PAGE % (pages, cw, ch), encoding="utf-8")
