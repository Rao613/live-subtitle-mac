"""全域快捷鍵 ⌃⌥Z（Control + Option + Z）：在任何程式裡開／關字幕（macOS）。

用 macOS 內建的 Carbon RegisterEventHotKey：不需要「輔助使用」權限，也不會像 pynput 在新版 macOS 崩潰。
事件由主執行緒的事件迴圈派送，callback 會在主執行緒被呼叫。
"""
import ctypes
import ctypes.util
import sys

_KEY_Z = 6                      # kVK_ANSI_Z
_MOD_CONTROL, _MOD_OPTION = 0x1000, 0x0800
_CLASS_KEYBOARD, _KIND_PRESSED = 0x6B657962, 5   # 'keyb', kEventHotKeyPressed
_keep = []                      # 防止 callback / 參照被回收


class _EventTypeSpec(ctypes.Structure):
    _fields_ = [("eventClass", ctypes.c_uint32), ("eventKind", ctypes.c_uint32)]


class _HotKeyID(ctypes.Structure):
    _fields_ = [("signature", ctypes.c_uint32), ("id", ctypes.c_uint32)]


def start(callback):
    if sys.platform != "darwin":
        return False
    try:
        carbon = ctypes.CDLL(ctypes.util.find_library("Carbon"))
        carbon.GetApplicationEventTarget.restype = ctypes.c_void_p
        target = carbon.GetApplicationEventTarget()

        handler_t = ctypes.CFUNCTYPE(ctypes.c_int32, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)

        def on_event(_next, _event, _data):
            try:
                callback()
            except Exception:
                pass
            return 0

        handler = handler_t(on_event)
        spec = _EventTypeSpec(_CLASS_KEYBOARD, _KIND_PRESSED)
        carbon.InstallEventHandler.argtypes = [ctypes.c_void_p, handler_t, ctypes.c_uint32,
                                               ctypes.POINTER(_EventTypeSpec), ctypes.c_void_p, ctypes.c_void_p]
        carbon.InstallEventHandler.restype = ctypes.c_int32
        if carbon.InstallEventHandler(target, handler, 1, ctypes.byref(spec), None, None) != 0:
            return False
        ref = ctypes.c_void_p()
        carbon.RegisterEventHotKey.argtypes = [ctypes.c_uint32, ctypes.c_uint32, _HotKeyID,
                                               ctypes.c_void_p, ctypes.c_uint32, ctypes.POINTER(ctypes.c_void_p)]
        carbon.RegisterEventHotKey.restype = ctypes.c_int32
        hid = _HotKeyID(0x4C535542, 1)  # 'LSUB'
        ok = carbon.RegisterEventHotKey(_KEY_Z, _MOD_CONTROL | _MOD_OPTION, hid, target, 0, ctypes.byref(ref)) == 0
        _keep.extend([carbon, handler, spec, ref])
        return ok
    except Exception:
        return False
