import os
import sys
from pathlib import Path

APP_NAME = "即時繁中字幕"
VERSION = "1.1.0"

# 打包後（PyInstaller）資源在 _MEIPASS；開發時在專案的 assets/
_BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))


def asset(name: str) -> str:
    return str(_BASE / "assets" / name)


# macOS：~/Library/Application Support/LiveSubtitleMac（可用環境變數 LIVESUB_DATA 覆蓋，測試用）
DATA_DIR = Path(os.environ.get("LIVESUB_DATA") or Path.home() / "Library" / "Application Support" / "LiveSubtitleMac")
MODEL_DIR = DATA_DIR / "models"
TRANSCRIPT_DIR = DATA_DIR / "transcripts"
EXPORT_DIR = Path.home() / "Documents" / APP_NAME

for d in (DATA_DIR, MODEL_DIR, TRANSCRIPT_DIR):
    d.mkdir(parents=True, exist_ok=True)
