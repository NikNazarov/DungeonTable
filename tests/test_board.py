import json
from pathlib import Path

from PySide6.QtCore import QModelIndex, QPoint, Qt, QTimer
from PySide6.QtWidgets import QApplication

from src.models.party import actor, item, party, uid
from src.services.archive import read, write
from src.services.paths import DOCS, RESOURCES, ROOT
from src.viewmodels.board import BoardVM
from src.views.window import Window
from PySide6.QtTest import QTest
from tempfile import TemporaryDirectory

app = QApplication.instance() or QApplication([])


def test_project_files():
    for lang in ("RU", "EN"):
        assert (DOCS / f"Manual_{lang}.md").read_text(encoding="utf8")
    for extension in ("ico", "png"):
        assert (RESOURCES / f"DungeonTable.{extension}").is_file()
    vm = BoardVM()
    vm.reset(*read(ROOT / "examples" / "Demo.dndparty"))
    assert vm.s["items"] and vm.assets


def test_grid_width(tmp_path):
    path = tmp_path / "grid.dndparty"
    state = party()
    assert state.pop("grid_width") == 1
    write(path, state, {})
    assert read(path)[0]["grid_width"] == 1
    state["grid_width"] = 4
    write(path, state, {})
    assert read(path)[0]["grid_width"] == 4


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
    assert v.s["items"][0]["hp"] == 12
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
    v.select([o for o in v.s["items"] if o["kind"] == "actor"])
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


def test_legacy_initiative():
    state = party()
    a, b = actor("A", 0, 0), actor("B", 0, 0)
    a["dexterity"] = 16
    b.update(dexterity=0, sheet="<table><tr><td>Ловкость</td><td>9</td></tr></table>")
    state.update(items=[a], library=[b])
    vm = BoardVM()
    vm.reset(state, {})
    assert a["initiative"] == 3 and b["initiative"] == -1
    assert "dexterity" not in a and "dexterity" not in b


def test_role_stats():
    w = Window()
    actors = [actor(name, 0, 0, role) for role, name in enumerate("ABCD")]
    w.v.add(actors)
    w.v.select(actors)
    w.v.start_combat()
    w.board.grab()
    for i, obj in enumerate(w.v.order()):
        visible = obj["role"] in (0, 3)
        assert bool(w.board.actor_stats(obj)) == visible
        assert bool(w.order.item(i).toolTip()) == visible
        w.v.select([obj])
        assert (w.t("КБ|AC") in w.info.text()) == visible


def test_combat(monkeypatch, tmp_path):
    rolls = iter([8, 10])
    monkeypatch.setattr("src.viewmodels.board.randint", lambda low, high: next(rolls))
    w = Window()
    v = w.v
    a, b, c = [actor(name, 0, 0) for name in "ABC"]
    a["initiative"] = 3
    b["initiative"] = -1
    m = item("map", "Map", 10000, 10000)
    v.add([a, b, c, m])
    v.select([m])
    assert not w.start_action.isEnabled()
    v.select([a, b, m])
    w.board.grab()
    assert w.board.actor_stats(a).endswith(" +3")
    w.start_action.trigger()
    w.board.grab()
    assert w.board.actor_stats(a).endswith(" 11")
    assert w.board.actor_stats(b).endswith(" 9")
    assert v.order() == [a, b]
    assert [e["modifier"] for e in v.s["combat"]] == [3, -1]
    v.select([c])
    assert w.order.model().moveRow(QModelIndex(), 0, QModelIndex(), 2)
    assert v.order() == [b, a] and v.s["turn"] == 1
    assert w.order.item(1).text() == "▶ 11   A"
    w.next_action.trigger()
    assert v.s["round"] == 2 and v.chosen == [b]
    path = tmp_path / "battle.dndparty"
    write(path, v.s, v.assets)
    v.reset(*read(path))
    assert v.order() == [b, a]
    v.select([b])
    v.delete()
    assert v.order() == [a] and v.s["turn"] == 0
    v.travel()
    w.end_action.trigger()
    assert not v.order() and not w.order.count()
    assert v.s["round"] == 1 and len(v.s["items"]) == 4
    v.travel()
    assert v.order() == [b, a]
    w.deleteLater()
