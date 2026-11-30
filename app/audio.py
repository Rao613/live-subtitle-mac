"""擷取「Mac 正在播放的聲音」，轉成 16kHz 單聲道 float32。

macOS 沒有內建的系統聲音錄製，所以透過虛擬音效裝置 BlackHole：
把 Mac 的輸出設成「多重輸出裝置（喇叭 + BlackHole）」，本程式再從 BlackHole 收聲音，
這樣你聽得到、程式也抓得到。
"""
import threading
import time

import numpy as np

RATE = 16000
SRC_RATE = 48000
# 找這些名稱的輸入裝置（依序）：BlackHole 2ch / 16ch、Loopback、Soundflower
LOOP_HINTS = ("blackhole", "loopback", "soundflower")


def _lowpass(taps=63, cutoff=7600.0, fs=SRC_RATE):
    n = np.arange(taps) - (taps - 1) / 2
    h = np.sinc(2 * cutoff / fs * n) * np.hamming(taps)
    return (h / h.sum()).astype(np.float32)


def find_loopback_device(preferred: str = ""):
    """回傳 (裝置編號, 名稱, 聲道數)；找不到回傳 None。preferred 可指定名稱關鍵字。"""
    import sounddevice as sd
    devs = [(i, d) for i, d in enumerate(sd.query_devices()) if d["max_input_channels"] > 0]
    keys = ([preferred.lower()] if preferred else []) + list(LOOP_HINTS)
    for k in keys:
        for i, d in devs:
            if k in d["name"].lower():
                return i, d["name"], min(int(d["max_input_channels"]), 2)
    return None


class LoopbackCapture:
    """on_chunk(samples: np.ndarray float32 16kHz) 約每 0.1 秒呼叫一次"""

    def __init__(self, on_chunk, on_error=None, preferred: str = ""):
        self.on_chunk = on_chunk
        self.on_error = on_error or (lambda m: None)
        self.preferred = preferred
        self.running = False
        self._h = _lowpass()
        self._tail = np.zeros(len(self._h) - 1, dtype=np.float32)
        self._phase = 0

    def start(self):
        self.running = True
        threading.Thread(target=self._run, daemon=True, name="loopback").start()

    def stop(self):
        self.running = False

    def _resample(self, x):
        # 48k → 16k：先低通再每 3 點取 1 點（保留濾波器狀態避免接縫雜音）
        y = np.concatenate([self._tail, x])
        self._tail = y[-(len(self._h) - 1):]
        f = np.convolve(y, self._h, mode="valid")
        out = f[self._phase::3]
        self._phase = (self._phase - len(f)) % 3
        return out.astype(np.float32)

    def _run(self):
        import sounddevice as sd
        warned = False
        while self.running:
            try:
                found = find_loopback_device(self.preferred)
                if not found:
                    if not warned:
                        self.on_error("找不到 BlackHole 虛擬音效裝置，請先安裝並設定（看設定視窗最上方的說明）")
                        warned = True
                    time.sleep(2)
                    continue
                warned = False
                idx, _, ch = found
                block = SRC_RATE // 10
                with sd.InputStream(device=idx, channels=ch, samplerate=SRC_RATE, blocksize=block,
                                    dtype="float32") as st:
                    while self.running:
                        data, _ = st.read(block)
                        x = data.mean(axis=1) if data.ndim == 2 else data
                        self.on_chunk(self._resample(x.astype(np.float32)))
                        # 裝置被拔掉 / 換掉就重新找
                        if not st.active:
                            break
            except Exception as e:
                self.on_error(f"擷取聲音失敗：{e}")
                time.sleep(2)
