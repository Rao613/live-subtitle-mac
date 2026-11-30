"""全域快捷鍵 ⌃⌥Z（Control + Option + Z）：在任何程式裡開／關字幕（macOS）。

需要在「系統設定 → 隱私權與安全性 → 輔助使用」（有時還有「輸入監控」）允許本程式，
沒允許時快捷鍵不會作用，但不影響其他功能（仍可用選單列圖示與設定視窗）。
"""
import sys


def start(callback):
    if sys.platform != "darwin":
        return False
    try:
        from pynput import keyboard
        h = keyboard.GlobalHotKeys({"<ctrl>+<alt>+z": callback})
        h.daemon = True
        h.start()
        return True
    except Exception:
        return False
