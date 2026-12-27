from main import *
from PySide6.QtTest import QTest
from tempfile import TemporaryDirectory

app = QApplication.instance() or QApplication([])


def test_board():
    w = Window()
    w.show()
    app.processEvents()
    b = w.board
    v = w.v
    a = actor("A", 0, 0)
    z = actor("B", 100, 0, 3)
    v.add([a, z])
    v.change(group=uid())
    v.select([a])
    assert len(v.chosen) == 2
    v.transform(10, 20, 2, 90)
    assert round(z["y"]) == 120
    v.hurt(3)
    assert a["hp"] == 9
    v.travel()
    assert v.order()[0]["hp"] == 12
    v.travel(False)
    w.fog(True)
    for i in range(3):
        v.s["grid"] = i
        b.grab()
    w.fog(False)
    w.language()
    w.project()
    w.project()
    for i in (3, 4, 5, 6, 7):
        b.mode = i
        QTest.mousePress(b, Qt.LeftButton, pos=QPoint(100, 100))
        QTest.mouseMove(b, QPoint(220, 200))
        b.grab()
        QTest.mouseRelease(b, Qt.LeftButton, pos=QPoint(220, 200))
    v.select(v.order())
    w.store()
    w.library.setCurrentRow(0)
    w.spawn()
    QTimer.singleShot(100, lambda: app.activeModalWidget().accept())
    w.sheet()
    assert w.one()["sheet"]
    with TemporaryDirectory() as d:
        path = Path(d) / "a.dndparty"
        write(path, v.s, v.assets)
        s, assets = read(path)
        assert s == json.loads(json.dumps(v.s))
    v.dirty = False
    w.close()


if __name__ == "__main__":
    test_board()
