from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
from math import *
from src.models.party import item, shows_combat_stats


def rect(o):
    return QRectF(-o["w"] / 2, -o["h"] / 2, o["w"], o["h"])


def matrix(o):
    return QTransform().translate(o["x"], o["y"]).rotate(o["angle"])


def bounds(o):
    return matrix(o).mapRect(rect(o))


def pen(c, w=1):
    p = QPen(QColor(c), w)
    p.setCosmetic(True)
    return p


class Board(QWidget):
    def __init__(self, host):
        super().__init__()
        self.host = host
        self.v = host.v
        self.cache = {}
        self.mode = 0
        self.public = False
        self.drag = ""
        self.setFocusPolicy(Qt.StrongFocus)
        self.setMouseTracking(True)

    @property
    def s(self):
        return self.v.s

    def camera(self):
        x, y, z = self.s["camera"]
        return (
            QTransform()
            .translate(self.width() / 2, self.height() / 2)
            .scale(z, z)
            .translate(-x, -y)
        )

    def world(self, p):
        return self.camera().inverted()[0].map(p)

    def zoom(self, k, p=None):
        if p is None:
            p = QPointF(self.rect().center())
        a = self.world(p)
        c = self.s["camera"]
        c[2] = min(40, max(0.001, c[2] * k))
        d = a - self.world(p)
        c[0] += d.x()
        c[1] += d.y()
        self.update()

    def fit(self, objs):
        r = QRectF()
        for o in objs:
            r = r.united(bounds(o))
        if r.isEmpty():
            self.s["camera"] = [0, 0, 1]
        else:
            self.s["camera"] = [
                r.center().x(),
                r.center().y(),
                max(
                    0.001,
                    min(
                        10,
                        0.91 * self.width() / r.width(),
                        0.91 * self.height() / r.height(),
                    ),
                ),
            ]
        self.update()

    def wheelEvent(self, e):
        self.zoom(1.18 ** (e.angleDelta().y() / 120), e.position())

    def ordered(self):
        return sorted(
            [o for o in self.s["items"] if not (self.public and o["hidden"])],
            key=lambda o: dict(map=0, actor=2).get(o["kind"], 1),
        )

    def picture(self, key, soft):
        if (key, soft) not in self.cache:
            im = QImage.fromData(self.v.assets[key]).convertToFormat(
                QImage.Format_ARGB32_Premultiplied
            )
            if soft and not im.isNull():
                p = QPainter(im)
                p.setCompositionMode(QPainter.CompositionMode_DestinationIn)
                for x, y in [(im.width(), 0), (0, im.height())]:
                    g = QLinearGradient(0, 0, x, y)
                    for t, a in [(0, 0), (0.055, 255), (0.945, 255), (1, 0)]:
                        g.setColorAt(t, QColor(0, 0, 0, a))
                    p.fillRect(im.rect(), g)
                p.end()
            self.cache[key, soft] = im
        return self.cache[key, soft]

    def grid(self, p, r):
        s = self.s
        d = s["cell"]
        if not s["grid"] or d * s["camera"][2] < 12:
            return
        c = QColor(s["color"])
        c.setAlpha(s["alpha"])
        p.setPen(pen(c, s["grid_width"]))
        if s["grid"] == 1:
            for i in range(floor(r.left() / d), ceil(r.right() / d)):
                p.drawLine(QLineF(i * d, r.top(), i * d, r.bottom()))
            for i in range(floor(r.top() / d), ceil(r.bottom() / d)):
                p.drawLine(QLineF(r.left(), i * d, r.right(), i * d))
        else:
            h = d * sqrt(3) / 2
            for j in range(floor(r.top() / h) - 1, ceil(r.bottom() / h) + 1):
                for i in range(floor(r.left() / d) - 1, ceil(r.right() / d) + 1):
                    p.drawPolyline(
                        QPolygonF(
                            [
                                QPointF(
                                    (i + j % 2 / 2) * d + sin(k * pi / 3) * d / sqrt(3),
                                    j * h + cos(k * pi / 3) * d / sqrt(3),
                                )
                                for k in range(4)
                            ]
                        )
                    )

    def actor_stats(self, actor: dict) -> str:
        if not shows_combat_stats(actor["role"]):
            return ""
        total = self.initiative_totals.get(actor["id"])
        initiative = str(total) if total is not None else f"{actor['initiative']:+}"
        return f"{self.host.t('КБ|AC')} {actor['ac']}   {self.host.t('ИНЦ|INIT')} {initiative}"

    def draw(self, p, o):
        p.save()
        p.translate(o["x"], o["y"])
        p.rotate(o["angle"])
        if o["hidden"]:
            p.setOpacity(0.48)
        r = rect(o)
        k = o["kind"]
        if k == "map":
            p.drawImage(r, self.picture(o["asset"], o["id"] in self.soft))
        elif k == "actor":
            p.save()
            p.scale(o["w"] / 64, o["h"] / 64)
            c = QColor(o["color"])
            p.setBrush(c.darker(215))
            p.setPen(pen(c, 3))
            p.drawEllipse(QRectF(-29, -29, 58, 58))
            if o["asset"]:
                path = QPainterPath()
                path.addEllipse(QRectF(-26, -26, 52, 52))
                p.setClipPath(path)
                p.drawImage(path.boundingRect(), self.picture(o["asset"], False))
            else:
                p.setPen(Qt.NoPen)
                p.setBrush(c)
                p.drawEllipse(QPointF(0, -14), 8, 8)
                b = [11, 17, 8][o["body"]]
                p.drawRoundedRect(QRectF(-b, -4, 2 * b, 18), 5, 5)
                for i in [-1, 1]:
                    p.drawRoundedRect(QRectF(i * 6 - 3, 10, 6, 12), 2, 2)
            p.restore()
            p.rotate(-o["angle"])
            w = o["w"]
            p.scale(w / 64, w / 64)
            p.fillRect(QRectF(-30, 31, 60, 6), QColor("#542e39"))
            p.fillRect(
                QRectF(-30, 31, 60 * o["hp"] / o["maximum"], 6), QColor("#59e1ac")
            )
            p.setFont(QFont("Segoe UI", 9))
            label = o["name"] + (
                "" if self.public else f" {o['hp']}/{o['maximum']} " + o["status"]
            )
            box = QRectF(
                -p.fontMetrics().horizontalAdvance(label) / 2 - 4,
                -51,
                p.fontMetrics().horizontalAdvance(label) + 8,
                19,
            )
            p.fillRect(box, QColor("#18212b"))
            p.setPen(Qt.white)
            p.drawText(box, Qt.AlignCenter, label)
            if not self.public and (stats := self.actor_stats(o)):
                width = p.fontMetrics().horizontalAdvance(stats) + 8
                badge = QRectF(-width / 2, 38, width, 19)
                p.fillRect(badge, QColor("#18212b"))
                p.setPen(QColor("#ffcf7e"))
                p.drawText(badge, Qt.AlignCenter, stats)
        elif k == "text":
            p.fillRect(r, QColor("#be182330"))
            p.setPen(QColor("#ffe1a0"))
            p.setFont(QFont("Segoe UI", max(1, int(o["h"] / 4))))
            p.drawText(r, Qt.AlignCenter | Qt.TextWordWrap, o["name"])
        else:
            p.setPen(QPen(QColor("#f6c875"), 3))
            p.setBrush(QColor(241, 171, 62, 65))
            if k == "circle":
                p.drawEllipse(r)
            elif k == "cone":
                p.drawPolygon(
                    QPolygonF([QPointF(r.left(), 0), r.topRight(), r.bottomRight()])
                )
            else:
                p.drawPolyline(
                    QPolygonF(
                        [QPointF(x * r.width(), y * r.height()) for x, y in o["pts"]]
                    )
                )
        p.restore()
        if not self.public and o["id"] in self.v.sel:
            p.setBrush(Qt.NoBrush)
            p.setPen(pen("#ffcf7e", 2))
            p.drawPolygon(matrix(o).map(QPolygonF(r)))

    def resize_frame(self):
        objects = self.v.chosen
        if self.public or self.mode != 0 or not objects or any(o['lock'] for o in objects):
            return None
        if len(objects) == 1:
            o = objects[0]
            return list(matrix(o).map(QPolygonF(rect(o))))[:4]
        r = bounds(objects[0])
        for o in objects[1:]:
            r = r.united(bounds(o))
        return list(QPolygonF(r))[:4]

    def resize_hit(self, pos):
        corners = self.resize_frame()
        if corners:
            for i, corner in enumerate(corners):
                if QLineF(pos, self.camera().map(corner)).length() <= 10:
                    return corners, i
        return None

    def paintEvent(self, e):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#101820"))
        p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        p.setTransform(self.camera())
        r = self.camera().inverted()[0].mapRect(QRectF(self.rect()))
        objs = self.ordered()
        self.initiative_totals = {
            entry["id"]: entry["roll"] + entry["modifier"] for entry in self.s["combat"]
        }
        self.soft = set()
        maps = []
        for o in objs:
            if o["kind"] == "map":
                box = bounds(o)
                if any(box.intersects(old) for old in maps):
                    self.soft.add(o["id"])
                maps.append(box)
        for o in objs:
            if o["kind"] == "map" and bounds(o).intersects(r):
                self.draw(p, o)
        self.grid(p, r)
        for o in objs:
            if o["kind"] != "map":
                self.draw(p, o)
        if self.s["fog"] or self.s["strokes"]:
            mask = QImage(self.size(), QImage.Format_ARGB32_Premultiplied)
            mask.fill(QColor("#0a1018") if self.s["fog"] else Qt.transparent)
            q = QPainter(mask)
            q.setTransform(self.camera())
            for hide, size, points in self.s["strokes"]:
                q.setCompositionMode(
                    QPainter.CompositionMode_SourceOver
                    if hide
                    else QPainter.CompositionMode_Clear
                )
                q.setPen(
                    QPen(
                        QColor("#0a1018"), size, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin
                    )
                )
                q.drawPolyline(QPolygonF([QPointF(*a) for a in points]))
            q.end()
            p.resetTransform()
            p.setOpacity(1 if self.public else 0.64)
            p.drawImage(0, 0, mask)
            p.setOpacity(1)
            p.setTransform(self.camera())
        if self.drag in ("box", "tool"):
            p.setPen(pen("#ffd277", 2))
            p.setBrush(QColor(238, 184, 100, 35))
            if self.drag == "box":
                p.drawRect(QRectF(self.a, self.b).normalized())
            elif self.mode == 5:
                p.drawPolyline(QPolygonF(self.points))
            else:
                length = QLineF(self.a, self.b).length()
                p.drawLine(self.a, self.b)
                if self.mode == 3:
                    p.drawEllipse(self.a, length, length)
                if self.mode == 4:
                    self.draw(p, self.shape())
                p.resetTransform()
                p.drawText(16, 28, f"{5 * length / self.s['cell']:.1f} ft")
        corners = self.resize_frame()
        if corners:
            p.resetTransform()
            points = [self.camera().map(c) for c in corners]
            p.setPen(pen("#ffcf7e", 1))
            p.setBrush(Qt.NoBrush)
            p.drawPolygon(QPolygonF(points))
            p.setBrush(QColor("#ffcf7e"))
            for c in points:
                p.drawRect(QRectF(c.x()-4, c.y()-4, 8, 8))
        p.end()

    def shape(self):
        l = QLineF(self.a, self.b)
        a = self.a if self.mode == 3 else l.center()
        d = l.length()
        o = item(
            "circle" if self.mode == 3 else "cone",
            "◯" if self.mode == 3 else "▷",
            a.x(),
            a.y(),
            d * 2 if self.mode == 3 else d,
            d * 2 if self.mode == 3 else d,
        )
        o["angle"] = -l.angle()
        return o

    def mousePressEvent(self, e):
        self.setFocus()
        self.a = self.b = self.world(e.position())
        self.prev = e.position()
        self.ctrl = bool(e.modifiers() & Qt.ControlModifier)
        if e.button() == Qt.LeftButton and not self.ctrl:
            hit = self.resize_hit(e.position())
            if hit:
                corners, i = hit
                self.resize_anchor = corners[(i+2)%4]
                self.resize_vector = corners[i] - self.resize_anchor
                self.resize_start = self.a
                self.resize_objects = [(o['id'], o['x'], o['y'], o['w'], o['h']) for o in self.v.chosen]
                self.drag = "resize-ready"
                return
        if self.public and e.button() == Qt.LeftButton:
            for o in reversed(self.ordered()):
                if (
                    o["kind"] == "actor"
                    and not o["lock"]
                    and not o["group"]
                    and rect(o).contains(matrix(o).inverted()[0].map(self.a))
                ):
                    self.v.select([o])
                    self.drag = "ready"
                    return
        if (
            self.public
            or e.button() == Qt.MiddleButton
            or self.mode == 8
            and e.button() == Qt.LeftButton
        ):
            self.drag = "pan"
            return
        hit = next(
            (
                o
                for o in reversed(self.ordered())
                if rect(o).contains(matrix(o).inverted()[0].map(self.a))
                and (not o["lock"] or e.button() == Qt.RightButton)
            ),
            None,
        )
        if e.button() == Qt.RightButton:
            if hit and hit["id"] not in self.v.sel:
                self.v.select([hit])
            self.host.context(e.globalPosition().toPoint())
        elif self.mode in (6, 7):
            self.v.mark()
            a = self.a.toTuple()
            self.s["strokes"].append(
                [self.mode == 7, self.s["cell"] * 2, [a, (a[0] + 0.01, a[1])]]
            )
            self.drag = "fog"
            self.update()
        elif self.mode in (2, 3, 4, 5):
            self.points = [self.a]
            self.drag = "tool"
        elif self.mode == 1 or not hit:
            self.drag = "box"
        else:
            if self.ctrl or hit["id"] not in self.v.sel:
                self.v.select([hit], self.ctrl)
            if hit["id"] in self.v.sel:
                self.drag = "ready"

    def mouseMoveEvent(self, e):
        pos = e.position()
        t = self.world(pos)
        if self.drag in ("resize-ready", "resize"):
            d = self.resize_vector
            delta = t - self.resize_start
            denom = QPointF.dotProduct(d, d)
            if denom > 0:
                k = max(0.01, min(100, 1 + QPointF.dotProduct(delta, d)/denom))
                if self.drag == "resize-ready":
                    if abs(k-1) < 1e-6:
                        return
                    self.v.mark()
                    self.drag = "resize"
                self.v.resize_from(self.resize_objects, self.resize_anchor.x(), self.resize_anchor.y(), k)
        elif self.drag == "pan":
            d = (pos - self.prev) / self.s["camera"][2]
            self.s["camera"][0] -= d.x()
            self.s["camera"][1] -= d.y()
        elif self.drag in ("ready", "move"):
            if self.drag == "ready":
                self.v.mark()
                self.drag = "move"
            self.v.transform(t.x() - self.b.x(), t.y() - self.b.y(), commit=False)
        elif self.drag == "fog":
            self.s["strokes"][-1][2].append(t.toTuple())
        elif self.drag == "tool":
            self.points.append(t)
        if not self.drag:
            hit = self.resize_hit(pos)
            if hit:
                corners, i = hit
                d = corners[i] - corners[(i+2)%4]
                self.setCursor(Qt.SizeFDiagCursor if d.x()*d.y() >= 0 else Qt.SizeBDiagCursor)
            else:
                self.unsetCursor()
        self.prev = pos
        self.b = t
        if self.drag:
            self.update()

    def mouseReleaseEvent(self, e):
        if self.drag == "box":
            box = QRectF(self.a, self.b).normalized()
            self.v.select(
                [
                    o
                    for o in self.ordered()
                    if not o["lock"] and box.contains(bounds(o))
                ],
                self.ctrl,
            )
        elif self.drag == "move" and self.s["snap"] and self.v.chosen:
            o = self.v.chosen[0]
            d = self.s["cell"]
            x, y = o["x"], o["y"]
            if self.s["grid"] == 2:
                h = d * sqrt(3) / 2
                j = round(y / h)
                tx = (round(x / d - j % 2 / 2) + j % 2 / 2) * d
                ty = j * h
            else:
                tx, ty = (floor(x / d) + 0.5) * d, (floor(y / d) + 0.5) * d
            self.v.transform(tx - x, ty - y, commit=False)
        elif self.drag == "tool" and self.mode in (3, 4) and self.a != self.b:
            self.v.add([self.shape()])
        elif self.drag == "tool" and self.mode == 5 and len(self.points) > 1:
            r = QPolygonF(self.points).boundingRect().adjusted(-2, -2, 2, 2)
            a = r.center()
            self.v.add(
                [
                    item(
                        "line",
                        "✎",
                        a.x(),
                        a.y(),
                        r.width(),
                        r.height(),
                        pts=[
                            ((t.x() - a.x()) / r.width(), (t.y() - a.y()) / r.height())
                            for t in self.points
                        ],
                    )
                ]
            )
        was_resize = self.drag == "resize"
        self.drag = ""
        if was_resize:
            self.v.changed.emit()
        self.update()

    def keyPressEvent(self, e):
        arrows = {
            Qt.Key_Left: (-1, 0),
            Qt.Key_Right: (1, 0),
            Qt.Key_Up: (0, -1),
            Qt.Key_Down: (0, 1),
        }
        if e.key() in arrows and not self.public:
            d = (
                self.s["cell"]
                if self.s["snap"] or e.modifiers() & Qt.ShiftModifier
                else 1
            )
            x, y = arrows[e.key()]
            self.v.transform(d * x, d * y)
        else:
            super().keyPressEvent(e)
