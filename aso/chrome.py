"""Headless Chrome render primitive.

Chrome exits 2 at random, so a failed page is tried again with a fresh profile.
"""
import os, pathlib, shutil, subprocess

PATIENCE = 60       # seconds for one picture; it takes about one
DEFAULT_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def binary():
    return os.environ.get("CHROME") or DEFAULT_CHROME


def render(html_path, width, height, out_path, profile_dir, attempts=3,
           virtual_time_budget=2000):
    """Screenshot html_path at width x height into out_path.

    A fresh --user-data-dir per attempt: Chrome exits 2 now and then and a
    reused profile makes it stick.
    """
    out_path = pathlib.Path(out_path)
    html_path = pathlib.Path(html_path)
    if not shutil.which(binary()):
        raise SystemExit("no Google Chrome at %s. Install it, or set $CHROME to your copy." % binary())
    said = ""
    for attempt in range(attempts):
        profile = "%s-%d" % (profile_dir, attempt)
        cmd = [
            binary(), "--headless=new", "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--window-size=%d,%d" % (width, height),
            "--allow-file-access-from-files",
            "--user-data-dir=" + profile,
            # no keychain: if Chrome cannot open it, it hangs when it closes and then exits 2
            "--use-mock-keychain",
            # no network: a fresh profile calls Google for every picture, and these pages need nothing from the web
            "--host-resolver-rules=MAP * ~NOTFOUND",
            "--virtual-time-budget=%d" % virtual_time_budget,
            "--screenshot=%s" % out_path,
            html_path.as_uri(),
        ]
        try:
            last = subprocess.run(cmd, capture_output=True, text=True, timeout=PATIENCE)
            if last.returncode == 0 and out_path.exists():
                return
            said = last.stderr or ""
        except subprocess.TimeoutExpired:
            said = "no answer after %d seconds" % PATIENCE
        finally:        # a few MB each, and a big run has hundreds
            shutil.rmtree(profile, ignore_errors=True)
    raise SystemExit("chrome failed on %s: %s" % (out_path.name, said[-400:]))


def swap(old, new, folder):
    """The pictures of the last run go only when every new one is drawn."""
    for p in list(old):
        p.unlink()
    for p in list(new):
        shutil.move(str(p), str(folder / p.name))
