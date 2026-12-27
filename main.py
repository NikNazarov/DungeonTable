import sys, random, traceback
from editor import *
from PySide6.QtGui import QIcon

ROOT = Path(__file__).resolve().parent
FILTER = "Dungeon Table (*.dndparty)"


class Window(QMainWindow):
    def __init__(self, startup=None):
        super().__init__()
        stage = startup or (lambda *args: None)
        self.cfg = QSettings("AmberTools", "DungeonTable")
        self.en = self.cfg.value("lang", "ru") == "en"
        stage(30, "Загрузка модели партии", "Loading party model")
        self.v = BoardVM()
        self.path = None
        self.board = Board(self)
        self.setCentralWidget(self.board)
        self.resize(1340, 840)
        stage(55, "Создание интерфейса", "Building interface")
        self.build()
        if self.cfg.contains("geometry"):
            self.restoreGeometry(self.cfg.value("geometry"))
        if self.cfg.contains("state"):
            self.restoreState(self.cfg.value("state"))
        stage(80, "Восстановление настроек", "Restoring settings")
        self.v.changed.connect(self.refresh)
        self.refresh()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.autosave)
        self.timer.start(120000)

    def t(self, s):
        return s.split("|")[-1 if self.en else 0]

    def action(self, parent, name, fn, key=None):
        a = parent.addAction(self.t(name))
        a.triggered.connect(lambda checked=False: fn())
        if key:
            a.setShortcut(key)
        return a

    def build(self):
        t = self.t
        v = self.v
        b = self.board
        self.menuBar().clear()
        self.menus = []
        for title in [
            "Файл|File",
            "Объекты|Objects",
            "Вид|View",
            "Бой|Combat",
            "Справка|Help",
        ]:
            self.menus.append(self.menuBar().addMenu(t(title)))
        f, m, w, c, h = self.menus
        self.actions = [
            ("Свойства|Properties", self.edit, "Return"),
            ("Лист персонажа|Character sheet", self.sheet, "Ctrl+L"),
            ("Дубликат|Duplicate", self.duplicate, "Ctrl+D"),
            ("Группа|Group", lambda: v.change(group=uid()), "Ctrl+G"),
            ("Разгруппировать|Ungroup", lambda: v.change(group=""), "Ctrl+Shift+G"),
            ("Размер…|Resize…", self.resize_objects, "Ctrl+R"),
            ("Повернуть…|Rotate…", self.rotate, "R"),
            ("Закрепить / открепить|Toggle lock", lambda: self.toggle("lock"), "L"),
            ("Секрет мастера|Toggle secret", lambda: self.toggle("hidden"), "H"),
            ("На передний план|Bring forward", self.raise_items, None),
            ("Удалить|Delete", v.delete, "Delete"),
        ]
        self.views = [
            ("Показать всё|Fit all", lambda: b.fit(b.ordered()), "Home"),
            ("К выделению|Fit selection", lambda: b.fit(v.chosen), "F"),
            (
                "Сбросить масштаб|Reset zoom",
                lambda: b.zoom(1 / v.s["camera"][2]),
                "Ctrl+0",
            ),
        ]
        for menu, rows in [
            (
                f,
                [
                    ("Новая партия|New party", self.new, "Ctrl+N"),
                    ("Открыть партию…|Open party…", self.open, "Ctrl+O"),
                    ("Сохранить партию|Save party", self.save, "Ctrl+S"),
                    (
                        "Сохранить как…|Save as…",
                        lambda: self.save(True),
                        "Ctrl+Shift+S",
                    ),
                    ("Добавить карты…|Add maps…", self.maps, "Ctrl+I"),
                    ("Восстановить автокопию|Recover autosave", self.recover, None),
                ],
            ),
            (
                m,
                [
                    ("Отменить|Undo", v.travel, "Ctrl+Z"),
                    ("Повторить|Redo", lambda: v.travel(False), "Ctrl+Y"),
                ]
                + self.actions,
            ),
            (
                w,
                self.views
                + [
                    ("Сетка…|Grid…", self.grid, "G"),
                    ("Скрыть всё туманом|Cover all", lambda: self.fog(True), None),
                    ("Убрать весь туман|Clear all fog", lambda: self.fog(False), None),
                    ("English / Русский", self.language, None),
                ],
            ),
            (
                c,
                [
                    ("Журнал|Log", self.log, None),
                ],
            ),
            (
                h,
                [
                    ("Руководство RU", lambda: self.manual("RU"), None),
                    ("Manual EN", lambda: self.manual("EN"), None),
                ],
            ),
        ]:
            for args in rows:
                self.action(menu, *args)
        self.start_action = self.action(c, "Начать бой|Start combat", v.start_combat)
        self.next_action = self.action(c, "Следующий ход →|Next turn →", v.advance, "Ctrl+Space")
        self.end_action = self.action(c, "Завершить бой|End combat", v.end_combat)
        self.bar = self.addToolBar("Dungeon Table")
        self.bar.setObjectName("toolbar")
        self.bar.setMovable(False)
        self.tools = QComboBox()
        self.tools.addItems(
            t(
                "Курсор;Рамка;Линейка;Радиус;Конус;Карандаш;Раскрыть;Туман;Рука|Pointer;Marquee;Ruler;Radius;Cone;Pencil;Reveal;Fog;Hand"
            ).split(";")
        )
        self.tools.currentIndexChanged.connect(lambda i: setattr(b, "mode", i))
        self.bar.addWidget(self.tools)
        for label, fn in [
            ("+ Карты|+ Maps", self.maps),
            ("+ Герой|+ Hero", lambda: self.create(0)),
            ("+ NPC", lambda: self.create(3)),
            ("T", self.note),
            ("↶", v.travel),
            ("↷", lambda: v.travel(False)),
            ("−", lambda: b.zoom(0.8)),
            ("+", lambda: b.zoom(1.25)),
            ("100%", self.views[2][1]),
            ("Все|Fit", self.views[0][1]),
            ("Сетка|Grid", self.grid),
            ("Проектор F11|Project F11", self.project),
        ]:
            self.action(self.bar, label, fn)
        self.docks = []

        def dock(title, side, name):
            d = QDockWidget(t(title), self)
            d.setObjectName(name)
            content = QWidget()
            lay = QVBoxLayout(content)
            d.setWidget(content)
            self.addDockWidget(side, d)
            w.addAction(d.toggleViewAction())
            self.docks.append(d)
            return lay

        def button(lay, label, fn):
            q = QPushButton(t(label))
            q.clicked.connect(lambda _: fn())
            lay.addWidget(q)

        left = dock("Поле|Board", Qt.LeftDockWidgetArea, "left")
        self.items = QListWidget()
        self.items.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.items.itemSelectionChanged.connect(self.list_select)
        self.items.itemDoubleClicked.connect(
            lambda it: b.fit([v.s["items"][self.items.row(it)]])
        )
        left.addWidget(self.items, 3)
        left.addWidget(QLabel(t("БИБЛИОТЕКА|LIBRARY")))
        self.library = QListWidget()
        self.library.itemDoubleClicked.connect(lambda _: self.spawn())
        left.addWidget(self.library, 1)
        button(left, "В библиотеку|Store selected", self.store)
        button(left, "На поле|Place on board", self.spawn)
        button(left, "Удалить шаблон|Remove preset", self.remove_preset)
        right = dock("Бой|Combat", Qt.RightDockWidgetArea, "right")
        self.info = QLabel()
        self.info.setTextFormat(Qt.PlainText)
        self.info.setWordWrap(True)
        right.addWidget(self.info)
        button(right, "Свойства|Properties", self.edit)
        button(right, "Лист персонажа|Character sheet", self.sheet)
        row = QHBoxLayout()
        right.addLayout(row)
        self.amount = QSpinBox()
        self.amount.setRange(1, 9999)
        row.addWidget(self.amount)
        button(row, "− HP", lambda: v.hurt(self.amount.value()))
        button(row, "+ HP", lambda: v.hurt(-self.amount.value()))
        def combat_button(action: QAction) -> None:
            control = QToolButton()
            control.setDefaultAction(action)
            control.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            right.addWidget(control)

        combat_button(self.start_action)
        self.round = QLabel()
        right.addWidget(self.round)
        self.order = QListWidget()
        self.order.setDragDropMode(QAbstractItemView.InternalMove)
        self.order.setDefaultDropAction(Qt.MoveAction)
        self.order.model().rowsMoved.connect(self.turn_moved)
        self.order.itemClicked.connect(
            lambda i: v.select([v.order()[self.order.row(i)]])
        )
        right.addWidget(self.order)
        combat_button(self.next_action)
        combat_button(self.end_action)
        row = QHBoxLayout()
        right.addLayout(row)
        self.dice = QComboBox()
        self.dice.addItems(["D" + str(k) for k in (4, 6, 8, 10, 12, 20, 100)])
        self.dice.setCurrentIndex(5)
        row.addWidget(self.dice)
        button(row, "Бросок|Roll", self.roll)
        button(right, "Журнал|Log", self.log)
        if not hasattr(self, "project_key"):
            self.project_key = QShortcut(
                QKeySequence("F11"), self, activated=self.project
            )
            self.escape = QShortcut(
                QKeySequence("Escape"),
                self,
                activated=lambda: (
                    self.project() if b.public else self.tools.setCurrentIndex(0)
                ),
            )

    def language(self):
        state = self.saveState()
        self.en = not self.en
        self.cfg.setValue("lang", "en" if self.en else "ru")
        for d in self.docks:
            self.removeDockWidget(d)
            d.deleteLater()
        self.removeToolBar(self.bar)
        self.bar.deleteLater()
        for menu in self.menus:
            menu.deleteLater()
        self.board.mode = 0
        self.build()
        self.restoreState(state)
        self.refresh()

    def project(self):
        b = self.board
        b.public = not b.public
        if b.public:
            self.old = self.saveState()
            self.tools.setCurrentIndex(0)
            self.v.select([])
            self.wasmax = self.isMaximized()
            for d in self.docks:
                d.hide()
            self.bar.hide()
            self.showFullScreen()
        else:
            if self.wasmax:
                self.showMaximized()
            else:
                self.showNormal()
            self.restoreState(self.old)
        self.menuBar().setVisible(not b.public)
        self.menuBar().setEnabled(not b.public)
        self.statusBar().setVisible(not b.public)
        b.setFocus()
        b.update()

    def context(self, pos):
        m = QMenu(self)
        for args in self.views + self.actions:
            self.action(m, *args[:2])
        self.action(m, "Убрать весь туман|Clear all fog", lambda: self.fog(False))
        m.exec(pos)

    def refresh(self):
        v = self.v
        s = v.s
        self.setWindowTitle(
            ("• " if v.dirty else "")
            + (Path(self.path).name if self.path else self.t("Новая партия|New party"))
            + "   —   Dungeon Table"
        )
        self.items.blockSignals(True)
        rebuild = self.items.count() != len(s["items"])
        if rebuild:
            self.items.clear()
        for index, o in enumerate(s["items"]):
            it = QListWidgetItem(self.items) if rebuild else self.items.item(index)
            it.setText(
                ("◆ " if o["group"] else "")
                + ("⚿ " if o["lock"] else "")
                + ("◌ " if o["hidden"] else "")
                + o["name"]
            )
            it.setSelected(o["id"] in v.sel)
        self.items.blockSignals(False)
        self.library.clear()
        self.library.addItems([o["name"] for o in s["library"]])
        queue = s["combat"]
        self.start_action.setEnabled(not queue and any(o["kind"] == "actor" for o in v.chosen))
        self.next_action.setEnabled(bool(queue))
        self.end_action.setEnabled(bool(queue))
        while self.order.count() > len(queue):
            self.order.takeItem(self.order.count() - 1)
        for i, (entry, o) in enumerate(zip(queue, v.order())):
            row = self.order.item(i)
            if row is None:
                row = QListWidgetItem(self.order)
            total = entry["roll"] + entry["modifier"]
            marker = "▶ " if i == s["turn"] else ""
            row.setText(f"{marker}{total}   {o['name']}")
            row.setToolTip(f"D20 ({entry['roll']}) {entry['modifier']:+} = {total}")
        self.round.setText(
            self.t("РАУНД  |ROUND  ") + str(s["round"]) if queue
            else self.t("Выберите персонажей для боя|Select characters for combat")
        )
        info = self.t("Выбрано  |Selected  ") + str(len(v.chosen))
        if len(v.chosen) == 1:
            o = v.chosen[0]
            info = o["name"]
            if o["kind"] == "actor":
                info += (
                    f"\nHP {o['hp']}/{o['maximum']}   +{o['temp']}   AC {o['ac']}\n"
                    + o["status"]
                )
        self.info.setText(info)
        self.board.update()

    def list_select(self):
        self.v.select(
            [self.v.s["items"][self.items.row(i)] for i in self.items.selectedItems()]
        )
        self.board.setFocus()

    def one(self):
        return self.v.chosen[0] if self.v.chosen else None

    def toggle(self, key):
        if self.one():
            self.v.change(**{key: not self.one()[key]})

    def raise_items(self):
        self.v.mark()
        self.v.s["items"].sort(key=lambda o: o["id"] in self.v.sel)
        self.refresh()

    def rotate(self):
        n, ok = QInputDialog.getDouble(self, "°", "°", 90, -360, 360, 1)
        if ok:
            self.v.transform(angle=n)

    def resize_objects(self):
        n, ok = QInputDialog.getDouble(self, "%", "%", 100, 1, 1000, 1)
        if ok:
            self.v.transform(k=n / 100)

    def grid(self):
        s = self.v.s
        data = form(
            self,
            self.t("Сетка|Grid"),
            s,
            [
                (
                    "grid",
                    "Тип|Type",
                    self.t("Нет;Квадрат;Гексагон|Off;Square;Hex").split(";"),
                ),
                ("cell", "Шаг px|Pitch px", (4, 2048)),
                ("color", "Цвет|Color", "color"),
                ("alpha", "Непрозрачность|Opacity", (0, 255)),
                ("snap", "Привязка|Snap", "check"),
            ],
        )
        if data:
            self.v.mark()
            s.update(data)
            self.refresh()

    def fog(self, on):
        self.v.mark()
        self.v.s.update(fog=on, strokes=[])
        self.refresh()

    def center(self):
        return self.v.s["camera"][:2]

    def note(self):
        name, ok = QInputDialog.getText(self, "T", self.t("Заметка|Note"))
        if ok and name:
            self.v.add(
                [item("text", name, *self.center(), max(150, len(name) * 12), 64)]
            )

    def create(self, role):
        o = actor(self.t("Герой|Hero") if not role else "NPC", *self.center(), role)
        o["w"] = o["h"] = self.v.s["cell"]
        self.edit(o)

    def edit(self, new=None):
        o = new or self.one()
        if not o:
            return
        fields = [("name", "Имя|Name", None)]
        if o["kind"] == "actor":
            fields += [
                (
                    "role",
                    "Роль|Role",
                    self.t(
                        "Герой;Союзник;Нейтральный;Противник|Hero;Ally;Neutral;Enemy"
                    ).split(";"),
                ),
                (
                    "body",
                    "Фигура|Build",
                    self.t("Обычная;Крепкая;Тонкая|Regular;Broad;Slim").split(";"),
                ),
                ("color", "Цвет|Color", "color"),
                ("asset", "Портрет|Portrait", "asset"),
                ("clear", "Убрать портрет|Clear portrait", "check"),
                ("hp", "HP", (0, 9999)),
                ("maximum", "Max HP", (1, 9999)),
                ("temp", "Временные HP|Temporary HP", (0, 9999)),
                ("ac", "AC", (0, 999)),
                ("initiative", "Инициатива (бонус к D20)|Initiative (D20 modifier)", (-100, 999)),
                ("status", "Состояния|Conditions", None),
                ("notes", "Заметки мастера|GM notes", None),
            ]
        data = form(self, self.t("Свойства|Properties"), dict(o, clear=False), fields)
        if data:
            if data.pop("clear", False):
                data["asset"] = ""
            if "hp" in data:
                data["hp"] = min(data["hp"], data["maximum"])
            if new:
                o.update(data)
                self.v.add([o])
            else:
                self.v.mark()
                o.update(data)
                self.refresh()

    def sheet(self):
        if self.one() and self.one()["kind"] == "actor":
            sheet(self, self.one())

    def store(self):
        self.v.mark()
        self.v.s["library"].extend(
            deepcopy([o for o in self.v.chosen if o["kind"] == "actor"])
        )
        self.refresh()

    def remove_preset(self):
        i = self.library.currentRow()
        if i >= 0:
            self.v.mark()
            self.v.s["library"].pop(i)
            self.refresh()

    def spawn(self):
        i = self.library.currentRow()
        if i < 0:
            return
        o = deepcopy(self.v.s["library"][i])
        names = {a["name"] for a in self.v.s["items"]}
        n = 1
        while f"{o['name']} {n}" in names:
            n += 1
        x, y = self.center()
        o.update(id=uid(), name=o["name"] + " " + str(n), group="", x=x, y=y)
        self.v.add([o])

    def duplicate(self):
        objs = deepcopy(self.v.chosen)
        groups = {}
        for o in objs:
            o.update(id=uid(), x=o["x"] + 64, y=o["y"] + 64)
            if o["group"]:
                o["group"] = groups.setdefault(o["group"], uid())
        self.v.add(objs)

    def turn_moved(self, parent: QModelIndex, first: int, last: int,
                   destination: QModelIndex, row: int) -> None:
        # Qt reports the insertion boundary before the source row is removed.
        self.v.move_turn(first, row - 1 if row > first else row)

    def roll(self):
        k = self.dice.currentText()
        text = f"{k}  →  {random.randint(1, int(k[1:]))}"
        self.v.mark()
        self.v.s["history"].append(text)
        self.statusBar().showMessage(text)
        self.refresh()

    def log(self):
        d = QDialog(self)
        l = QVBoxLayout(d)
        w = QPlainTextEdit()
        w.setReadOnly(True)
        w.setPlainText("\n".join(reversed(self.v.s["history"])))
        l.addWidget(w)
        d.exec()

    def folder(self):
        return self.cfg.value("dir", str(Path.home()))

    def remember(self, path):
        self.cfg.setValue("dir", str(Path(path).parent))

    def error(self, e):
        QMessageBox.warning(self, "Dungeon Table", str(e))

    def images(self):
        files, _ = QFileDialog.getOpenFileNames(
            self,
            self.t("Изображения|Images"),
            self.folder(),
            "Images (*.png *.jpg *.jpeg *.webp *.bmp)",
        )
        for path in files[:1]:
            self.remember(path)
        result = []
        for path in files:
            try:
                data = Path(path).read_bytes()
                im = QImage.fromData(data)
                if im.isNull():
                    raise ValueError(path)
                key = digest(data)
                self.v.assets[key] = data
                result.append((Path(path).stem, key, im.width(), im.height()))
            except Exception as e:
                self.error(e)
        return result

    def maps(self):
        x, y = self.center()
        objs = []
        for name, key, w, h in self.images():
            o = item("map", name, x + w / 2, y, w, h)
            o["asset"] = key
            x += w + 20
            objs.append(o)
        if objs:
            self.v.add(objs)
            self.board.fit(objs)

    def confirm(self):
        if not self.v.dirty:
            return True
        a = QMessageBox.question(
            self,
            "Dungeon Table",
            self.t("Сохранить партию?|Save party?"),
            QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
        )
        return a == QMessageBox.No or a == QMessageBox.Yes and self.save()

    def new(self):
        if self.confirm():
            self.path = None
            self.board.cache.clear()
            self.v.reset(party(), {})

    def open(self):
        path, _ = QFileDialog.getOpenFileName(
            self, self.t("Открыть|Open"), self.folder(), FILTER
        )
        if path:
            self.remember(path)
            self.load(path)

    def load(self, path, recovery=False):
        if not self.confirm():
            return
        try:
            s, a = read(path)
            self.board.cache.clear()
            self.path = None if recovery else path
            self.v.reset(s, a)
            self.v.dirty = recovery
            self.refresh()
        except Exception as e:
            self.error(e)

    def save(self, another=False):
        path = self.path
        if not path or another:
            path, _ = QFileDialog.getSaveFileName(
                self, self.t("Сохранить партию|Save party"), self.folder(), FILTER
            )
            if not path:
                return False
            if not path.lower().endswith(".dndparty"):
                path += ".dndparty"
            self.remember(path)
        try:
            write(path, self.v.s, self.v.assets)
            self.path = path
            self.v.dirty = False
            self.refresh()
            return True
        except Exception as e:
            self.error(e)
            return False

    def backup(self):
        folder = Path(
            QStandardPaths.writableLocation(QStandardPaths.AppLocalDataLocation)
        )
        folder.mkdir(parents=True, exist_ok=True)
        return folder / "autosave.dndparty"

    def autosave(self):
        if self.v.dirty:
            try:
                write(self.backup(), self.v.s, self.v.assets)
            except Exception as e:
                self.statusBar().showMessage(str(e))

    def recover(self):
        self.load(self.backup(), True)

    def manual(self, lang):
        d = QDialog(self)
        d.resize(740, 650)
        l = QVBoxLayout(d)
        w = QTextBrowser()
        w.setMarkdown((ROOT / f"Manual_{lang}.md").read_text(encoding="utf8"))
        l.addWidget(w)
        d.exec()

    def closeEvent(self, e):
        if self.board.public:
            self.project()
        if not self.confirm():
            e.ignore()
            return
        self.cfg.setValue("geometry", self.saveGeometry())
        self.cfg.setValue("state", self.saveState())
        self.cfg.sync()
        e.accept()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("DungeonTable")
    app.setWindowIcon(QIcon(str(ROOT / "DungeonTable.ico")))
    app.setStyle("Fusion")
    app.setStyleSheet("""
    QWidget {background:#19232e;color:#e5e9ea;font:10pt 'Segoe UI';}
    QMenuBar,QMenu,QToolBar {background:#202d39;padding:4px;}
    QMenu::item {padding:6px 26px;}
    QToolBar{spacing:5px;border-bottom:1px solid #866d46;}
    QDockWidget::title {color:#ebc681;background:#202d39;padding:9px;}
    QPushButton,QComboBox,QSpinBox,QDoubleSpinBox,QToolButton,QLineEdit {background:#283847;border:1px solid #384b5a;border-radius:4px;padding:5px;}
    QToolButton {color:#edce95;}
    QPushButton:hover,QToolButton:hover,QMenu::item:selected,QMenuBar::item:selected {background:#45586a;}
    QListWidget,QTextEdit,QPlainTextEdit {background:#111b24;border:1px solid #334351;selection-background-color:#376361;}
    QListWidget::item {padding:6px;}
    QToolTip {color:white;background:#202d39;}
    """)
    from splash import StartupSplash
    splash = StartupSplash(QSettings("AmberTools", "DungeonTable").value("lang", "ru") == "en")
    splash.show()
    splash.stage(15, "Запуск приложения", "Starting application")
    window = Window(splash.stage)
    splash.stage(100, "Готово", "Ready")
    window.show()
    splash.timer.stop()
    splash.finish(window)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
