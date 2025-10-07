# 安裝與執行指南

## 前置需求

```bash
# 1. 安裝 Python venv 套件
sudo apt install python3.12-venv

# 2. 安裝 Kivy 系統依賴 (Ubuntu)
sudo apt install -y \
    python3-pip \
    build-essential \
    git \
    python3-dev \
    ffmpeg \
    libsdl2-dev \
    libsdl2-image-dev \
    libsdl2-mixer-dev \
    libsdl2-ttf-dev \
    libportmidi-dev \
    libswscale-dev \
    libavformat-dev \
    libavcodec-dev \
    zlib1g-dev
```

## 安裝步驟

```bash
# 3. 建立虛擬環境
python3 -m venv venv

# 4. 啟用虛擬環境
source venv/bin/activate

# 5. 升級 pip
pip install --upgrade pip

# 6. 安裝 Python 依賴
pip install -r requirements.txt
```

## 執行 UI 測試

```bash
# 確保虛擬環境已啟用
source venv/bin/activate

# 執行 UI (視窗模式 800x600)
python3 src/main.py --dev
```

## 功能測試

### 主時鐘畫面
- ✓ 大字體時間顯示 (≥180pt)
- ✓ 日期與星期顯示
- ✓ 下一個鬧鐘提示
- ✓ 日夜主題自動切換

### 鬧鐘管理
1. 點擊「鬧鐘列表」進入列表畫面
2. 點擊「+ 新增」新增鬧鐘
3. 設定時間 (時/分 選擇器)
4. 設定標籤、重複模式
5. 點擊「儲存 ✓」完成
6. 在列表中可:
   - 開關啟用/停用
   - 點擊「編輯」修改
   - 點擊「刪除」移除
7. 點擊「← 返回」回到主畫面

## 已知限制 (當前版本)

- ⚠️ 鬧鐘尚未實際觸發 (需完成 Alarm Scheduler)
- ⚠️ 音訊播放功能尚未整合
- ⚠️ 互動遊戲尚未實作
- ⚠️ Web 控制面板尚未實作

## 疑難排解

### Kivy 安裝失敗

```bash
# 確保所有系統依賴已安裝
sudo apt update
sudo apt install -y python3.12-venv python3-pip

# 重新建立虛擬環境
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

### 視窗無法顯示

```bash
# 檢查 X11 環境變數 (SSH 連線時)
echo $DISPLAY

# 如果是空的,需要設定 X11 forwarding
# 或在本地機器上執行
```

### 日誌位置

所有日誌輸出至:
- `data/logs/alarm-clock.log` (所有等級)
- `data/logs/error.log` (僅錯誤)
- Console (開發模式)
