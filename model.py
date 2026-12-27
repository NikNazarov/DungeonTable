import json, zipfile, uuid, hashlib, os
from pathlib import Path


def uid():
    return uuid.uuid4().hex


def party():
    return dict(
        version=1,
        items=[],
        library=[],
        grid=0,
        cell=64,
        alpha=95,
        color="#ffffff",
        snap=False,
        fog=False,
        strokes=[],
        history=[],
        combat=[],
        turn=0,
        round=1,
        template="",
        camera=[0, 0, 1],
    )


def item(kind, name, x, y, w=64, h=64, **extra):
    return dict(
        id=uid(),
        kind=kind,
        name=name,
        x=x,
        y=y,
        w=w,
        h=h,
        angle=0,
        group="",
        lock=False,
        hidden=False,
        asset="",
        **extra,
    )


def actor(name, x, y, role=0):
    return item(
        "actor",
        name,
        x,
        y,
        role=role,
        hp=12,
        maximum=12,
        temp=0,
        ac=12,
        initiative=0,
        color=["#43b9ae", "#619ff0", "#d3ac68", "#e36467"][role],
        body=0,
        notes="",
        status="",
        sheet="",
    )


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
