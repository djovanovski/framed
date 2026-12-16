"""Save the Simulator's or an Android device's screen into the raw capture folder, with a clean status bar."""
import json, os, pathlib, re, shutil, subprocess, sys

from . import rawstore, shots


def choose(listing, wanted=None):
    """`simctl list devices booted -j` -> one udid. Refuses to guess between several."""
    on = [d for group in listing["devices"].values() for d in group if d["state"] == "Booted"]
    hits = [d for d in on if wanted in (None, d["udid"], d["name"])]
    if len(hits) == 1:
        return hits[0]["udid"]
    if not on:
        sys.exit("no Simulator is running -- open the app in one first")
    sys.exit("which Simulator? Add one of these after the screen name:\n" +
             "\n".join("  %s  %s" % (d["udid"], d["name"]) for d in on))


def android_png():
    """The screen of the one connected Android device or emulator, as PNG bytes."""
    sdk = os.environ.get("ANDROID_HOME", "~/Library/Android/sdk")
    adb = shutil.which("adb") or os.path.expanduser(sdk + "/platform-tools/adb")
    if not pathlib.Path(adb).exists():
        sys.exit("no adb at %s -- install Android Studio, or set $ANDROID_HOME" % adb)
    on = [l.split()[0] for l in subprocess.check_output([adb, "devices"], universal_newlines=True).splitlines()[1:]
          if l.split()[1:] == ["device"]]
    asked = os.environ.get("ANDROID_SERIAL")
    if asked and asked not in on:
        sys.exit("$ANDROID_SERIAL is %s, which is not connected. Connected: %s" % (asked, ", ".join(on) or "none"))
    on = [asked] if asked else on
    if len(on) != 1:
        sys.exit("need exactly one Android device, found %d. With several, set $ANDROID_SERIAL: %s" % (len(on), ", ".join(on)))

    def sh(*words):
        return subprocess.run([adb, "-s", on[0], "exec-out"] + list(words), stdout=subprocess.PIPE, check=True).stdout

    def demo(*words):       # Android's own "demo mode" for a tidy status bar
        sh("am", "broadcast", "-a", "com.android.systemui.demo", "-e", "command", *words)

    before = sh("settings", "get", "global", "sysui_demo_allowed").decode().strip()
    sh("settings", "put", "global", "sysui_demo_allowed", "1")
    try:
        demo("enter")
        demo("clock", "-e", "hhmm", "0941")
        demo("battery", "-e", "level", "100", "-e", "plugged", "false")
        demo("network", "-e", "wifi", "show", "-e", "level", "4")
        demo("notifications", "-e", "visible", "false")
        png = sh("screencap", "-p")
    finally:
        try:
            demo("exit")
        finally:
            sh(*(["settings", "delete", "global", "sysui_demo_allowed"] if before == "null"
                 else ["settings", "put", "global", "sysui_demo_allowed", before]))
    start = png.find(b"\x89PNG")        # on a foldable Android writes a warning about its two screens first
    if start < 0:
        sys.exit("the Android device gave no picture; some apps block screenshots")
    return png[start:]


def target(cfg, wanted, device):
    """'home' or 'de-DE/home' -> the file that `framed shots` will read for that device and locale."""
    ok = re.match(r"^(?:([A-Za-z]{2,3}(?:-\w+)*)/)?(\w[\w-]*)$", wanted)
    if not ok:
        sys.exit("usage: framed snap [locale/]<screen-name> [simulator name or id | android], e.g. `framed snap home` or `framed snap de-DE/home`")
    locale, name = ok.groups()
    return rawstore.folder(cfg, rawstore.resolve(cfg), device, locale or cfg.base_locale) / (name + ".png")


def run(cfg, args):
    if not 1 <= len(args) <= 2:
        args = [""]
    if args[1:] == ["android"]:
        out = target(cfg, args[0], "android")
        png = android_png()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(png)
        print("wrote", out)
        if "android" not in shots.devices(cfg):
            print("`framed shots` does not draw it yet: add \"android\" to shots.devices in aso.json")
        return
    target(cfg, args[0], "iphone")       # a bad name stops here, before any Simulator is touched
    listing = json.loads(subprocess.check_output(["xcrun", "simctl", "list", "devices", "booted", "-j"]))
    udid = choose(listing, args[1] if args[1:] not in ([], ["simulator"]) else None)
    name, kind = next((d["name"], d["deviceTypeIdentifier"])      # people rename their Simulators
                      for group in listing["devices"].values() for d in group if d["udid"] == udid)
    if "iPhone" not in kind and "iPad" not in kind:
        sys.exit("%s is not an iPhone or an iPad, so it has no place in the pictures" % name)
    duo = "Duo" in kind
    if duo and "duo" not in shots.devices(cfg):
        sys.exit("%s is an iPhone Duo. Add \"duo\" to shots.devices in aso.json first, or it would replace the iPhone capture." % name)
    device = "duo" if duo else "ipad" if "iPad" in kind and "ipad" in shots.devices(cfg) else "iphone"
    canvas = shots.for_device(shots._merged(cfg.get("shots")), "iphone")["canvas"]
    if "iPad" in kind and device == "iphone" and min(canvas) / float(max(canvas)) < .6:
        sys.exit("%s is an iPad. Add \"ipad\" to shots.devices in aso.json first, or it would replace the iPhone capture." % name)
    out = target(cfg, args[0], device)
    out.parent.mkdir(parents=True, exist_ok=True)
    bar = ["xcrun", "simctl", "status_bar", udid]
    subprocess.run(bar + ["override", "--time", "9:41", "--batteryState", "discharging", "--batteryLevel", "100",
                          "--wifiBars", "3", "--cellularBars", "4"], check=True)
    try:
        fresh = out.with_name("part-" + out.name) if duo else out
        shot = subprocess.run(["xcrun", "simctl", "io", udid, "screenshot", str(fresh)], stderr=subprocess.PIPE, universal_newlines=True)
    finally:
        subprocess.run(bar + ["clear"])
    if shot.returncode:
        sys.exit("no screenshot: " + shot.stderr.strip())
    if duo:     # folded, its inner screen is still the one that is saved: black, and higher than wide
        w, h = rawstore.size(fresh) or (0, 0)
        if w <= h:
            fresh.unlink()
            sys.exit("open %s flat first, it is folded or turned: only its wide inner screen is used" % name)
        os.replace(str(fresh), str(out))
    print("wrote", out)
