"""產生 macOS 圖示 assets/icon.icns（圓形「字」）。CI 在 macOS 上執行：python assets/make_icns.py"""
import os, subprocess, sys, tempfile
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtGui import QColor, QFont, QGuiApplication, QPainter, QPixmap
from PySide6.QtCore import Qt

app = QGuiApplication(sys.argv)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.icns")
d = tempfile.mkdtemp(suffix=".iconset")
for base in (16, 32, 128, 256, 512):
    for scale in (1, 2):
        px = base * scale
        pm = QPixmap(px, px); pm.fill(Qt.transparent)
        p = QPainter(pm); p.setRenderHint(QPainter.Antialiasing)
        p.setBrush(QColor("#E0A800")); p.setPen(Qt.NoPen)
        m = int(px * 0.06); p.drawEllipse(m, m, px - 2 * m, px - 2 * m)
        f = QFont("PingFang TC"); f.setPixelSize(int(px * 0.55)); f.setBold(True); p.setFont(f)
        p.setPen(QColor("black")); p.drawText(pm.rect(), Qt.AlignCenter, "字"); p.end()
        pm.save(os.path.join(d, f"icon_{base}x{base}{'@2x' if scale == 2 else ''}.png"))
subprocess.run(["iconutil", "-c", "icns", d, "-o", out], check=True)
print("wrote", out)
