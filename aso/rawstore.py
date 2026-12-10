"""Where the raw captures live: $RAW, else `shots.raw` in aso.json, else marketing/raw.

Never in /tmp: macOS clears it, and without the captures no picture can be made again.
"""
import os, pathlib, struct, sys


def resolve(cfg):
    env = os.environ.get("RAW")
    if env:
        return pathlib.Path(os.path.expanduser(env)).absolute()
    return cfg.path_for("shots", "raw", default="marketing/raw")     # an absolute path wins


def for_device(raw, device):
    """iPhone captures sit in the folder itself, the others in a subfolder named after the device."""
    return raw if device == "iphone" else raw / device


def folder(cfg, raw, device, locale):
    """Where the captures for one device and language are. The base language has no folder of its own."""
    raw = for_device(raw, device)
    return raw if locale == cfg.base_locale else raw / locale


def size(png):
    """(width, height) from the file's first bytes, None if it is not a PNG."""
    with open(str(png), "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:]) if head[:8] == b"\x89PNG\r\n\x1a\n" and len(head) == 24 else None


def check_turn(captures, sideways, fix="or change shots.landscape"):
    """An upright screen in a sideways picture, or the other way round, would lose more than half of the app."""
    turned = [str(p) for p in captures if size(p) and (size(p)[0] > size(p)[1]) != sideways]
    if turned:
        sys.exit("these captures are %s and the pictures are not. Take them again, %s: %s"
                 % ("upright" if sideways else "sideways", fix, ", ".join(turned)))


def _dir_bytes(p):
    return sum(f.stat().st_size for f in p.rglob("*.png")) if p.exists() else 0


def status(cfg, locales=None):
    """What the store holds, and what is missing, per locale."""
    from . import shots as _shots
    raw = resolve(cfg)
    wanted = [x["raw"] for x in cfg.get("shots", "slides")]

    if locales is None:
        src = cfg.get("shots", "headlines", default=None)
        # the base language may have its text in shots.slides, and then no file here
        locales = sorted({cfg.base_locale} | ({p.stem for p in (cfg.root / src).glob("*.json")} if src else set()))

    rows = []
    for device in _shots.devices(cfg):
        for loc in locales:
            d = folder(cfg, raw, device, loc)
            present = [n for n in wanted if (d / ("%s.png" % n)).exists()]
            rows.append({
                "locale": loc if device == "iphone" else "%s/%s" % (device, loc), "dir": d,
                "present": len(present), "wanted": len(wanted),
                "missing": [n for n in wanted if n not in present],
            })
    return raw, rows, _dir_bytes(raw)
