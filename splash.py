from pathlib import Path
from PySide6.QtCore import Qt, QTimer, QRectF
from PySide6.QtGui import QColor, QPainter, QPen, QFont, QPixmap
from PySide6.QtWidgets import QApplication, QSplashScreen

class StartupSplash(QSplashScreen):
    def __init__(self, english=False):
        pix = QPixmap(580, 280)
        pix.fill(QColor('#19232e'))
        super().__init__(pix)
        self.logo = QPixmap(str(Path(__file__).resolve().parent / "DungeonTable.png"))
        self.english = english
        self.progress = 0
        self.message = ''
        self.phase = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(80)
    def animate(self):
        self.phase = (self.phase + 1) % 12
        self.update()
    def stage(self, percent, ru, en):
        self.progress = percent
        self.message = en if self.english else ru
        self.repaint()
        QApplication.processEvents()
    def drawContents(self, p):
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(QColor('#866d46'), 2))
        p.drawRoundedRect(QRectF(8, 8, 564, 264), 12, 12)
        p.setPen(QColor('#ebc681'))
        p.setFont(QFont('Segoe UI', 26, QFont.Weight.Bold))
        p.drawPixmap(QRectF(38, 29, 78, 78), self.logo, QRectF(self.logo.rect()))
        p.drawText(QRectF(120, 35, 420, 65), Qt.AlignmentFlag.AlignCenter, 'Dungeon Table')
        p.setPen(QColor('#e5e9ea'))
        p.setFont(QFont('Segoe UI', 11))
        p.drawText(QRectF(24, 115, 532, 35), Qt.AlignmentFlag.AlignCenter, self.message)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor('#334351'))
        p.drawRoundedRect(QRectF(45, 180, 490, 8), 4, 4)
        p.setBrush(QColor('#ebc681'))
        if self.progress:
            p.drawRoundedRect(QRectF(45, 180, 490*self.progress/100, 8), 4, 4)
        for i in range(3):
            p.setBrush(QColor('#ebc681' if i == self.phase//4 else '#45586a'))
            p.drawEllipse(QRectF(270+i*16, 215, 8, 8))
        p.setPen(QColor('#e5e9ea'))
        p.drawText(QRectF(450, 200, 85, 30), Qt.AlignmentFlag.AlignRight, f'{self.progress}%')
