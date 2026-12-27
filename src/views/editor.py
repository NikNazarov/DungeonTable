from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *

from src.models.party import shows_combat_stats


def form(host, title, values, fields):
    d = QDialog(host)
    d.setWindowTitle(title)
    f = QFormLayout(d)
    widgets = {}
    controls = {}
    for key, label, kind in fields:
        val = values[key]
        if isinstance(kind, list):
            w = QComboBox()
            w.addItems(kind)
            w.setCurrentIndex(val)
            get = w.currentIndex
        elif kind == "check":
            w = QCheckBox()
            w.setChecked(val)
            get = w.isChecked
        elif kind == "color":
            w = QPushButton(val)

            def choose(_, b=w):
                c = QColorDialog.getColor(QColor(b.text()), d)
                if c.isValid():
                    b.setText(c.name())

            w.clicked.connect(choose)
            get = w.text
        elif kind == "asset":
            w = QPushButton(host.t("Портрет…|Portrait…"))
            w.setProperty("key", val)

            def pick(_, b=w):
                files = host.images()
                if files:
                    b.setProperty("key", files[0][1])
                    b.setText(files[0][0])

            w.clicked.connect(pick)
            get = lambda b=w: b.property("key")
        elif isinstance(kind, tuple):
            w = QSpinBox()
            w.setRange(*kind)
            w.setValue(val)
            get = w.value
        else:
            w = QLineEdit(val)
            get = w.text
        f.addRow(host.t(label), w)
        widgets[key] = get
        controls[key] = w
    if "role" in controls:
        def update_stats(role: int) -> None:
            for key in ("ac", "initiative"):
                f.setRowVisible(controls[key], shows_combat_stats(role))

        controls["role"].currentIndexChanged.connect(update_stats)
        update_stats(values["role"])
    ok = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
    ok.accepted.connect(d.accept)
    ok.rejected.connect(d.reject)
    f.addRow(ok)
    if d.exec():
        return {k: g() for k, g in widgets.items()}


def default_sheet(t):
    sections = [
        (
            "Личность|Identity",
            "Имя;Раса;Класс;Уровень;Опыт;Предыстория;Мировоззрение;Игрок;Вдохновение;Бонус мастерства|Name;Race;Class;Level;XP;Background;Alignment;Player;Inspiration;Proficiency",
        ),
        (
            "Характеристики • значение / модификатор / спасбросок|Abilities • score / modifier / save",
            "Сила;Ловкость;Телосложение;Интеллект;Мудрость;Харизма|Strength;Dexterity;Constitution;Intelligence;Wisdom;Charisma",
        ),
        (
            "Навыки|Skills",
            "Акробатика;Анализ;Атлетика;Внимательность;Выживание;Выступление;Запугивание;История;Ловкость рук;Магия;Медицина;Обман;Природа;Проницательность;Религия;Скрытность;Убеждение;Уход за животными|Acrobatics;Investigation;Athletics;Perception;Survival;Performance;Intimidation;History;Sleight of Hand;Arcana;Medicine;Deception;Nature;Insight;Religion;Stealth;Persuasion;Animal Handling",
        ),
        (
            "Бой|Combat",
            "Скорость;Пассивная внимательность;Кости хитов;Спасброски от смерти;Атаки / бонус / урон;Сопротивления|Speed;Passive perception;Hit dice;Death saves;Attacks / bonus / damage;Resistances",
        ),
        (
            "Приключения|Adventuring",
            "Владения;Языки;Снаряжение;Монеты;Сокровища;Черты и умения;Черты характера;Идеалы;Привязанности;Слабости;Внешность;История;Союзники|Proficiencies;Languages;Equipment;Coins;Treasure;Features and traits;Personality;Ideals;Bonds;Flaws;Appearance;Backstory;Allies",
        ),
        (
            "Магия|Magic",
            "Класс заклинателя;Характеристика;Сл спасброска;Бонус атаки;Заговоры|Casting class;Ability;Save DC;Attack bonus;Cantrips",
        ),
    ]
    result = ""
    for title, keys in sections:
        labels = t(keys).split(";")
        if title.startswith("Магия"):
            labels += [
                t("Ячейки и заклинания|Slots and spells") + " " + str(i)
                for i in range(1, 10)
            ]
        result += f'<h3>{t(title)}</h3><table border="1" width="100%" cellpadding="5" cellspacing="0">'
        for key in labels:
            result += (
                f'<tr><td width="35%">{key}</td><td> </td><td> </td><td> </td></tr>'
            )
        result += "</table><p></p>"
    return result


def sheet(host, o):
    t = host.t
    d = QDialog(host)
    d.resize(870, 690)
    d.setWindowTitle(o["name"])
    layout = QVBoxLayout(d)
    bar = QToolBar()
    layout.addWidget(bar)
    header = f"{o['name']}   HP {o['hp']}/{o['maximum']}   +{o['temp']}"
    if shows_combat_stats(o["role"]):
        header += f"   {t('КБ|AC')} {o['ac']}   {t('ИНЦ|INIT')} {o['initiative']:+}"
    layout.addWidget(QLabel(header))
    ed = QTextEdit()
    ed.setAcceptRichText(False)
    ed.setHtml(o["sheet"] or host.v.s["template"] or default_sheet(t))
    layout.addWidget(ed)

    def table(op):
        c = ed.textCursor()
        a = c.currentTable()
        if op == 0:
            fmt = QTextTableFormat()
            fmt.setBorder(1)
            fmt.setCellPadding(5)
            fmt.setWidth(QTextLength(QTextLength.PercentageLength, 100))
            c.insertTable(3, 3, fmt)
        elif a:
            b = a.cellAt(c)
            i, j = b.row(), b.column()
            if op == 1:
                a.insertRows(i + 1, 1)
            if op == 2:
                a.removeRows(i, 1)
            if op == 3:
                a.insertColumns(j + 1, 1)
            if op == 4:
                a.removeColumns(j, 1)
            if op == 5:
                a.mergeCells(c)
            if op == 6:
                a.splitCell(i, j, 1, 1)
            if op == 7:
                color = QColorDialog.getColor()
                if color.isValid():
                    f = b.format()
                    f.setBackground(color)
                    b.setFormat(f)
        ed.setFocus()

    for i, name in enumerate(
        t(
            "Таблица;Строка +;Строка −;Столбец +;Столбец −;Слить;Разбить;Фон|Table;Row +;Row −;Column +;Column −;Merge;Split;Fill"
        ).split(";")
    ):
        bar.addAction(name, lambda checked=False, n=i: table(n))
    bar.addAction("B", lambda: ed.setFontWeight(400 if ed.fontWeight() > 500 else 700))
    bar.addAction("I", lambda: ed.setFontItalic(not ed.fontItalic()))
    for n in (10, 14, 18):
        bar.addAction(str(n), lambda checked=False, k=n: ed.setFontPointSize(k))
    template = QCheckBox(
        t(
            "Сделать содержимое шаблоном новых листов партии|Use contents as template for new sheets in this party"
        )
    )
    layout.addWidget(template)
    ok = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
    ok.accepted.connect(d.accept)
    ok.rejected.connect(d.reject)
    layout.addWidget(ok)
    if d.exec():
        host.v.mark()
        o["sheet"] = ed.toHtml()
        if template.isChecked():
            host.v.s["template"] = o["sheet"]
        host.v.changed.emit()
