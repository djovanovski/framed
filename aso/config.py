"""Per-app configuration: marketing/aso.json in the app repo.

Code lives here, data lives in the app repo. Anything that differs between two
apps doing the same job is data.
"""
import json, os, pathlib

DEFAULT_NAME = "marketing/aso.json"


def find(start=None):
    """Locate the app's aso.json. $ASO_CONFIG wins, else walk up from cwd."""
    env = os.environ.get("ASO_CONFIG")
    if env:
        p = pathlib.Path(env).expanduser().resolve()
        if not p.exists():
            raise SystemExit("ASO_CONFIG points at a file that does not exist: %s" % p)
        return p
    here = pathlib.Path(start or os.getcwd()).resolve()
    for d in [here] + list(here.parents):
        p = d / DEFAULT_NAME
        if p.exists():
            return p
    raise SystemExit(
        "no %s found above %s (set ASO_CONFIG to point at one)" % (DEFAULT_NAME, here))


class Config(object):
    def __init__(self, path, root=None):
        self.path = pathlib.Path(path)
        self.data = json.loads(self.path.read_text())
        # the app's folder: above marketing/, or the file's own folder if $ASO_CONFIG names one elsewhere
        here = self.path.parent
        explicit = root or self.data.get("root")
        self.root = ((here / os.path.expanduser(explicit)).resolve() if explicit else
                     here.parent if here.name == "marketing" else here)

    @property
    def base_locale(self):
        """The language whose captures sit in the raw folder itself."""
        return self.get("shots", "base_locale", default="en-US")

    def get(self, *keys, **kw):
        """get('shots', 'canvas') -> value, or default= if absent."""
        node = self.data
        for k in keys:
            if not isinstance(node, dict) or k not in node:
                if "default" in kw:
                    return kw["default"]
                raise SystemExit("%s: missing key %s" % (self.path, ".".join(keys)))
            node = node[k]
        return node

    def path_for(self, *keys, **kw):
        v = self.get(*keys, **kw)
        return None if v is None else (self.root / os.path.expanduser(v))


def listed(value):
    """A list in aso.json, or one name or number written without the brackets."""
    return value if isinstance(value, (list, range)) else [value]


def load(start=None, root=None):
    return Config(find(start), root=root)
