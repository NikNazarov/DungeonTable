from PySide6.QtCore import QObject, Signal
from copy import deepcopy
from math import sin, cos, radians
from model import *


class BoardVM(QObject):
    changed = Signal()

    def __init__(self):
        super().__init__()
        self.reset(party(), {})

    def reset(self, s, assets):
        self.s, self.assets = s, assets
        self.sel = set()
        self.undo, self.redo = [], []
        self.dirty = False
        self.changed.emit()

    @property
    def chosen(self):
        return [o for o in self.s["items"] if o["id"] in self.sel]

    def mark(self):
        self.undo.append(deepcopy(self.s))
        self.undo = self.undo[-80:]
        self.redo.clear()
        self.dirty = True

    def travel(self, back=True):
        a, b = (self.undo, self.redo) if back else (self.redo, self.undo)
        if a:
            b.append(self.s)
            camera = self.s["camera"]
            self.s = a.pop()
            self.s["camera"] = camera
            self.sel.clear()
            self.dirty = True
            self.changed.emit()

    def select(self, objects, toggle=False):
        groups = {o["group"] for o in objects if o["group"]}
        ids = {o["id"] for o in objects} | {
            o["id"] for o in self.s["items"] if o["group"] in groups
        }
        self.sel = self.sel ^ ids if toggle else ids
        self.changed.emit()

    def add(self, objects):
        if objects:
            self.mark()
            self.s["items"].extend(objects)
            self.select(objects)

    def change(self, **kwargs):
        self.mark()
        for o in self.chosen:
            o.update(kwargs)
        self.changed.emit()

    def delete(self):
        self.mark()
        self.s["items"] = [
            o for o in self.s["items"] if o["id"] not in self.sel or o["lock"]
        ]
        self.select([])

    def transform(self, dx=0, dy=0, k=1, angle=0, commit=True):
        objects = [o for o in self.chosen if not o["lock"]]
        if not objects:
            return
        if commit:
            self.mark()
        a = radians(angle)
        for axis in ["x", "y"]:
            values = [o[axis] for o in objects]
            if axis == "x":
                cx = (min(values) + max(values)) / 2
            else:
                cy = (min(values) + max(values)) / 2
        for o in objects:
            x, y = o["x"] - cx, o["y"] - cy
            o.update(
                x=cx + dx + k * (x * cos(a) - y * sin(a)),
                y=cy + dy + k * (x * sin(a) + y * cos(a)),
                w=o["w"] * k,
                h=o["h"] * k,
                angle=(o["angle"] + angle) % 360,
            )
        if commit:
            self.changed.emit()

    def resize_from(self, originals, ax, ay, k):
        """Uniform scaling from an immutable drag snapshot around a fixed anchor."""
        by_id = {o['id']: o for o in self.chosen if not o['lock']}
        for uid, x, y, w, h in originals:
            if uid in by_id:
                by_id[uid].update(x=ax+(x-ax)*k, y=ay+(y-ay)*k, w=w*k, h=h*k)

    def hurt(self, n):
        self.mark()
        for o in self.chosen:
            if o["kind"] != "actor":
                continue
            absorb = min(o["temp"], max(0, n))
            o["temp"] -= absorb
            o["hp"] = max(0, min(o["maximum"], o["hp"] - n + absorb))
            self.s["history"].append(
                f"{o['name']}  {-n:+} → {o['hp']} HP (+{o['temp']})"
            )
        self.changed.emit()

    def order(self):
        return sorted(
            [o for o in self.s["items"] if o["kind"] == "actor"],
            key=lambda o: -o["initiative"],
        )

    def advance(self):
        if self.order():
            self.mark()
            r, self.s["turn"] = divmod(self.s["turn"] + 1, len(self.order()))
            self.s["round"] += r
            self.select([self.order()[self.s["turn"]]])
