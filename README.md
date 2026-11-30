# 即時繁中字幕 Mac 版

Mac 正在播放的**任何聲音**（Safari／Chrome、IINA、VLC、LINE 通話、遊戲…）自動上**台灣繁體中文字幕**。
本專案移植自 [steve19860004/live-subtitle-pc](https://github.com/steve19860004/live-subtitle-pc)（Windows 版，GPLv3）。

- 辨識：SenseVoice（sherpa-onnx），中／英／日／韓／粵；其他語言用 Whisper small
- 翻譯：Meta NLLB-200（CTranslate2 int8）→ 繁中，OpenCC 轉台灣用語
- 全部在 Mac 上執行，不上傳、免費、不限次數
- 快捷鍵 **⌃⌥Z（Control + Option + Z）** 開／關字幕；選單列「字」圖示
- 字幕紀錄可匯出 TXT／SRT

## 使用

### 一、設定 Mac 聲音（只要一次）
macOS 無法直接錄系統聲音，需免費虛擬音效裝置 **BlackHole**：
1. `brew install blackhole-2ch`，裝完**重新開機**
2. 「音訊 MIDI 設定」→ ＋ → 建立多重輸出裝置，勾選「喇叭／耳機」與「BlackHole 2ch」（喇叭／耳機排第一並勾飄移校正）
3. 系統設定 → 聲音 → 輸出 → 選該多重輸出裝置（此時音量鍵不可用，請在播放器調音量）

### 二、安裝本程式
1. 到 Releases 下載 `LiveSubtitleMac.zip`，解壓縮後把 `LiveSubtitle.app` 拖進「應用程式」
2. 第一次**按右鍵 → 打開**（未購買 Apple 開發者簽章）；若仍被擋：終端機執行 `xattr -cr /Applications/LiveSubtitle.app`
3. 允許麥克風權限（BlackHole 算輸入裝置）；快捷鍵需在「隱私權與安全性 → 輔助使用」允許
4. 按「下載模型」（約 860MB），再按「開始上字幕」或 ⌃⌥Z

### 從原始碼執行
```
pip install -r requirements.txt
curl -fsSL -o assets/silero_vad.onnx https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/silero_vad.onnx
python run.py
```

## 授權
程式碼 GPLv3。簡繁字典來自 OpenCC（Apache 2.0）。NLLB-200 模型為 CC-BY-NC 4.0（**限非商業使用**），於第一次使用時另行下載。
