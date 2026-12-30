"""Fetch the two pinned Linux x86_64 CPython 3.11 wheels before the offline build."""
import hashlib
import json
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parent
cache = root / "wheelhouse"
cache.mkdir(exist_ok=True)
for line in (root / "requirements.lock").read_text().splitlines():
    req, digest = line.strip().split(" --hash=sha256:")
    name, version = req.split("==")
    with urllib.request.urlopen(f"https://pypi.org/pypi/{name}/{version}/json", timeout=60) as response:
        release = json.load(response)
    info, = (r for r in release["urls"] if r["digests"]["sha256"] == digest)
    filename = Path(info["filename"]).name
    path = cache / filename
    if not path.exists():
        with urllib.request.urlopen(info["url"], timeout=180) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise RuntimeError(f"Bad wheel for {req}")
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise RuntimeError(f"Remove mismatched wheel {path}")
    print(filename)
