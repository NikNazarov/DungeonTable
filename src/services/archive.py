import hashlib, json, os, zipfile
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write(path, state, assets):
    tmp = Path(str(path) + ".tmp")
    with zipfile.ZipFile(tmp, "w") as z:
        z.writestr(
            "party.json", json.dumps(state, ensure_ascii=False), zipfile.ZIP_DEFLATED
        )
        for key in {
            o["asset"] for o in state["items"] + state["library"] if o["asset"]
        }:
            z.writestr("assets/" + key, assets[key])
    os.replace(tmp, path)


def read(path):
    with zipfile.ZipFile(path) as z:
        if sum(i.file_size for i in z.infolist()) > 1500000000:
            raise ValueError("Archive > 1.5 GB")
        s = json.loads(z.read("party.json"))
        s.setdefault("grid_width", 1)
        if s["version"] != 1 or not 4 <= s["cell"] <= 2048:
            raise ValueError("Version / grid")
        assets = {}
        for o in s["items"] + s["library"]:
            if o["kind"] not in ("map", "actor", "text", "line", "circle", "cone"):
                raise ValueError("Object")
            key = o["asset"]
            if key and key not in assets:
                data = z.read("assets/" + key)
                if digest(data) != key:
                    raise ValueError("Image checksum")
                assets[key] = data
        return s, assets
