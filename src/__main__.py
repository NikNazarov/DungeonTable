import sys

from PySide6.QtCore import QSettings
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from src.services.paths import RESOURCES
from src.views.splash import StartupSplash
from src.views.window import Window


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("DungeonTable")
    app.setWindowIcon(QIcon(str(RESOURCES / "DungeonTable.ico")))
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
