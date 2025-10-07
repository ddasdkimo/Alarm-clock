# 預設音效檔

本目錄存放預設鬧鐘音效檔。

## 要求

- **格式**: MP3 或 WAV
- **數量**: 至少 3 個音效檔
- **總容量**: ≤ 100MB
- **建議時長**: 30-60 秒
- **音質**: 44.1kHz, 16-bit, Stereo

## 音效類型建議

1. **bell.mp3** - 清脆鈴聲 (適合輕度喚醒)
2. **piano.mp3** - 輕柔鋼琴曲 (適合漸進喚醒)
3. **nature.mp3** - 自然音效 (鳥鳴、流水等)
4. **chime.mp3** - 風鈴或編鐘聲
5. **guitar.mp3** - 吉他旋律

## 音效來源

建議使用以下來源取得 CC0/Public Domain 音效:

- [Freesound.org](https://freesound.org/) - Creative Commons 音效庫
- [Free Music Archive](https://freemusicarchive.org/)
- [YouTube Audio Library](https://www.youtube.com/audiolibrary)
- [ccMixter](https://ccmixter.org/)

## 測試音效檔

開發階段可使用以下指令測試音效:

```bash
python -c "
import pygame
pygame.mixer.init()
pygame.mixer.music.load('assets/sounds/bell.mp3')
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play()
import time
time.sleep(5)
"
```

## 安裝音效檔

### 方式 1: 下載範例音效

```bash
# 使用 wget 下載 (需替換為實際 URL)
wget -O assets/sounds/bell.mp3 "https://example.com/bell.mp3"
wget -O assets/sounds/piano.mp3 "https://example.com/piano.mp3"
wget -O assets/sounds/nature.mp3 "https://example.com/nature.mp3"
```

### 方式 2: 使用 pygame 內建測試音

```bash
# 生成簡單測試音效 (440Hz 正弦波)
python scripts/generate_test_sounds.py
```

### 方式 3: 複製現有音效

將您的音效檔複製到此目錄:

```bash
cp /path/to/your/sound.mp3 assets/sounds/
```

## 檔案命名規範

- 使用小寫英文字母
- 以 `-` 分隔單字
- 檔名應清楚描述音效內容
- 範例: `soft-piano.mp3`, `morning-birds.mp3`, `bell-chime.mp3`

## 注意事項

- 確保音效檔案無版權問題
- 避免使用過於刺耳的音效
- 測試音效在低音量 (10%) 時是否清晰可聽
- 確認音效支援循環播放 (至少 60 秒或可無縫循環)
