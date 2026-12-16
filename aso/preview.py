"""`framed shots preview`, `framed ad preview` ...: everything in one small picture, to look at before the user says yes.

It goes into the temporary folder, and the agent opens it once it is right. The pictures and videos in the project stay as they are.
"""
import copy, pathlib, tempfile

from . import chrome, rawstore, shots

HIGH, WIDE = 760, 2800      # of one picture, and of a full row


def rows(sizes, gap):
    """Where each picture goes: ([(x, y, width)], width and height of the whole)."""
    spots, x, y, width = [], gap, gap, 0
    for w, h in sizes:
        w = int(round(w * HIGH / float(h)))
        if x > gap and x + w > WIDE:
            x, y = gap, y + HIGH + gap
        spots.append((x, y, w))
        x += w + gap
        width = max(width, x)
    return spots, (width, y + HIGH + gap)


def show(cfg, name, pictures, gap=28):
    """Draw the pictures side by side."""
    spots, (w, h) = rows([rawstore.size(p) for p in pictures], gap)
    out = pathlib.Path(tempfile.gettempdir()) / ("%s-%s-preview.png" % (cfg.root.name, name))
    with tempfile.TemporaryDirectory() as tmp:
        page = pathlib.Path(tmp) / "preview.html"
        page.write_text('<!doctype html><meta charset="utf-8"><body style="margin:0;background:#8a8a90">' + "".join(
            '<img src="%s" style="position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx">' % (p.resolve().as_uri(), x, y, wide, HIGH)
            for p, (x, y, wide) in zip(pictures, spots)), encoding="utf-8")
        chrome.render(page, w, h, out, tmp + "/chrome")
    print("preview:", out)


def drawn(cfg, name, draw, gap=28, every=False):
    """Let a command draw into a temporary folder, for the first device only unless `every`, and show that."""
    small = copy.copy(cfg)
    small.data = copy.deepcopy(cfg.data)
    if not every:
        small.data["shots"]["devices"] = shots.devices(cfg)[:1]
    with tempfile.TemporaryDirectory() as tmp:
        draw(small, pathlib.Path(tmp))
        show(cfg, name, sorted(pathlib.Path(tmp).rglob("*.png")), gap)
