# 字型檔

本目錄存放大字體時鐘顯示用的字型檔。

## 要求

- **格式**: TTF 或 OTF
- **用途**: 主時鐘顯示 (≥180pt)
- **字符支援**: 數字 0-9, 冒號 `:`, 日期字符 `/`、`-`
- **建議**: 支援繁體中文 (用於 UI 標籤)

## 推薦字型

### 免費商用字型

1. **Roboto** (Google Fonts)
   - 下載: https://fonts.google.com/specimen/Roboto
   - 特點: 清晰易讀、數字寬度一致

2. **Ubuntu Mono** (Ubuntu 系統內建)
   - 路徑: `/usr/share/fonts/truetype/ubuntu/UbuntuMono-R.ttf`
   - 特點: 等寬字型、適合數字顯示

3. **Noto Sans TC** (繁體中文支援)
   - 下載: https://fonts.google.com/noto/specimen/Noto+Sans+TC
   - 特點: Google 開發、完整中文支援

4. **Source Code Pro** (Adobe)
   - 下載: https://github.com/adobe-fonts/source-code-pro
   - 特點: 等寬、數字清晰

5. **JetBrains Mono** (JetBrains)
   - 下載: https://www.jetbrains.com/lp/mono/
   - 特點: 現代感、數字易辨識

## 安裝字型

### Ubuntu

```bash
# 安裝 Roboto
sudo apt-get install fonts-roboto

# 安裝 Noto Sans TC
sudo apt-get install fonts-noto-cjk

# 複製到專案目錄
cp /usr/share/fonts/truetype/roboto/Roboto-Regular.ttf assets/fonts/
cp /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc assets/fonts/
```

### macOS

```bash
# 下載 Roboto
curl -L -o assets/fonts/Roboto-Regular.ttf \
  "https://github.com/google/roboto/releases/download/v2.138/roboto-unhinted.zip"

# 或使用系統內建 SF Pro
cp "/System/Library/Fonts/SFNSDisplay.ttf" assets/fonts/
```

### 手動下載

1. 前往 [Google Fonts](https://fonts.google.com/)
2. 搜尋字型名稱
3. 下載 TTF/OTF 檔案
4. 複製到 `assets/fonts/` 目錄

## 字型測試

測試字型在大尺寸下的顯示效果:

```python
from kivy.app import App
from kivy.uix.label import Label
from kivy.core.text import LabelBase

class TestApp(App):
    def build(self):
        # 註冊字型
        LabelBase.register(
            name='ClockFont',
            fn_regular='assets/fonts/Roboto-Regular.ttf'
        )

        # 顯示大字體時間
        return Label(
            text='12:34',
            font_name='ClockFont',
            font_size='180sp',
            bold=True
        )

if __name__ == '__main__':
    TestApp().run()
```

## 檔案命名

- 主時鐘字型: `clock-display.ttf` (數字用)
- UI 標籤字型: `ui-labels.ttf` (中文+英文)

範例:

```
assets/fonts/
├── Roboto-Regular.ttf       # 主時鐘數字
├── Roboto-Bold.ttf          # 粗體時鐘
├── NotoSansTC-Regular.ttf   # 繁體中文 UI
└── README.md
```

## Kivy 字型設定

在 `src/ui/themes/default.py` 中註冊字型:

```python
from kivy.core.text import LabelBase

# 註冊時鐘字型
LabelBase.register(
    name='ClockDisplay',
    fn_regular='assets/fonts/Roboto-Bold.ttf',
    fn_bold='assets/fonts/Roboto-Bold.ttf'
)

# 註冊中文字型
LabelBase.register(
    name='ChineseUI',
    fn_regular='assets/fonts/NotoSansTC-Regular.ttf'
)
```

## 字型版權

確保使用的字型符合以下任一授權:

- **OFL (SIL Open Font License)** - 可商用、可修改
- **Apache License 2.0** - Google Fonts 常用授權
- **Public Domain / CC0** - 無版權限制
- **GPL with Font Exception** - Ubuntu 字型授權

避免使用有商業限制的字型。

## 效能考量

- 字型檔大小: 建議 < 5MB (避免拖慢啟動速度)
- 僅載入需要的字重 (Regular + Bold 即可)
- 中文字型較大 (Noto Sans TC 約 15MB),僅在需要時載入

## 後備字型

若指定字型無法載入,Kivy 將使用系統預設字型:

- Ubuntu: DejaVu Sans
- macOS: Helvetica Neue
- 確保數字顯示在後備字型下仍清晰可讀
