# UI 測試指南

## 📋 完成進度

✅ **Phase 1 & 2**: Setup + Foundational (T001-T019) - **已完成**
✅ **Phase 3 (部分)**: User Story 1 UI (T020-T026) - **已完成**

當前可測試: **時鐘顯示與鬧鐘管理 UI**

---

## 🚀 如何執行 UI 測試

### 前置需求

```bash
# 1. 確保在本地機器或有 X11 顯示的環境
# 2. Python 3.11+ 已安裝
# 3. 系統依賴已安裝 (見下方)
```

### Ubuntu / Debian 系統依賴

```bash
sudo apt update
sudo apt install -y \
    python3.12-venv \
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
    zlib1g-dev \
    libgstreamer1.0-dev \
    libgstreamer-plugins-base1.0-dev
```

### macOS 系統依賴

```bash
brew install sdl2 sdl2_image sdl2_ttf sdl2_mixer
```

### 建立虛擬環境與安裝依賴

```bash
# 1. 進入專案目錄
cd /home/ubuntu/Alarm-clock

# 2. 建立虛擬環境
python3 -m venv venv

# 3. 啟用虛擬環境
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows

# 4. 升級 pip
pip install --upgrade pip setuptools wheel

# 5. 安裝依賴 (可能需要 5-10 分鐘)
pip install -r requirements.txt
```

### 執行 UI

```bash
# 確保虛擬環境已啟用
source venv/bin/activate

# 方式 1: 使用啟動腳本 (推薦)
./run_ui_test.sh

# 方式 2: 直接執行
python3 src/main.py --dev

# 方式 3: 全螢幕模式
python3 src/main.py
```

---

## 🎮 UI 功能測試清單

### 主時鐘畫面
- [ ] 時間顯示為大字體 (≥180pt)
- [ ] 時間每秒自動更新
- [ ] 日期與星期正確顯示 (繁體中文)
- [ ] 下一個鬧鐘時間提示顯示
- [ ] 底部有「鬧鐘列表」與「設定」按鈕
- [ ] 主題自動切換 (06:00-20:00 日間, 其他時間夜間)

### 鬧鐘列表畫面
- [ ] 點擊「鬧鐘列表」進入列表畫面
- [ ] 如果沒有鬧鐘,顯示空狀態提示
- [ ] 點擊「+ 新增」按鈕進入新增畫面
- [ ] 鬧鐘依時間排序顯示
- [ ] 每個鬧鐘顯示: 時間、標籤、重複模式
- [ ] 每個鬧鐘有: 啟用開關、編輯按鈕、刪除按鈕
- [ ] 開關切換立即生效
- [ ] 點擊「← 返回」回到主畫面

### 新增/編輯鬧鐘畫面
- [ ] 時間選擇器顯示 (時/分 Spinner)
- [ ] 可選擇 00:00 - 23:55 (5 分鐘間隔)
- [ ] 標籤輸入框可輸入文字
- [ ] 重複模式可選擇: 單次/每日/工作日/週末
- [ ] 啟用開關可切換
- [ ] 點擊「儲存 ✓」儲存並返回列表
- [ ] 點擊「← 取消」放棄變更返回列表

### 編輯現有鬧鐘
- [ ] 在列表中點擊「編輯」進入編輯模式
- [ ] 標題顯示「編輯鬧鐘」
- [ ] 所有欄位預填入現有值
- [ ] 修改後儲存,列表即時更新

### 刪除鬧鐘
- [ ] 在列表中點擊「刪除」
- [ ] 鬧鐘立即從列表移除
- [ ] 如果刪除所有鬧鐘,顯示空狀態

### 資料持久化
- [ ] 建立幾個鬧鐘
- [ ] 關閉應用程式
- [ ] 重新啟動應用程式
- [ ] 鬧鐘列表仍然存在
- [ ] 鬧鐘設定正確保留

### 主畫面「下一個鬧鐘」顯示
- [ ] 建立多個鬧鐘
- [ ] 返回主畫面
- [ ] 「下一個鬧鐘」顯示最接近當前時間的鬧鐘
- [ ] 停用該鬧鐘後,顯示下一個啟用的鬧鐘
- [ ] 刪除所有鬧鐘後,顯示「無鬧鐘」

---

## 📸 UI 截圖說明

### 主時鐘畫面
```
┌─────────────────────────────────────┐
│                                     │
│            15:30                    │  ← 大字體時間
│                                     │
│       2025年10月7日 週一             │  ← 日期與星期
│                                     │
│  ⏰ 下一個鬧鐘: 07:00 (早晨鬧鐘)      │  ← 下一個鬧鐘
│                                     │
│  ┌──────────┐  ┌──────────┐        │
│  │ 鬧鐘列表  │  │   設定    │        │  ← 操作按鈕
│  └──────────┘  └──────────┘        │
└─────────────────────────────────────┘
```

### 鬧鐘列表畫面
```
┌─────────────────────────────────────┐
│ ← 返回     鬧鐘列表      + 新增     │  ← 標題列
├─────────────────────────────────────┤
│ ┌─────────────────────────────────┐ │
│ │ 07:00                  啟用 [ON] │ │
│ │ 早晨鬧鐘 | 每日          [編輯]   │ │
│ │                        [刪除]   │ │
│ └─────────────────────────────────┘ │
│ ┌─────────────────────────────────┐ │
│ │ 14:30                  啟用 [ON] │ │
│ │ 午睡提醒 | 工作日        [編輯]   │ │
│ │                        [刪除]   │ │
│ └─────────────────────────────────┘ │
└─────────────────────────────────────┘
```

### 新增/編輯鬧鐘畫面
```
┌─────────────────────────────────────┐
│ ← 取消     新增鬧鐘      儲存 ✓     │  ← 標題列
├─────────────────────────────────────┤
│ 時間                                │
│ ┌───┐  :  ┌───┐                    │
│ │07 │     │00 │                    │  ← 時間選擇器
│ └───┘     └───┘                    │
│                                     │
│ 標籤                                │
│ ┌─────────────────────────────────┐ │
│ │ 鬧鐘                            │ │  ← 標籤輸入
│ └─────────────────────────────────┘ │
│                                     │
│ 重複                                │
│ ┌─────────────────────────────────┐ │
│ │ 單次 ▼                          │ │  ← 重複模式
│ └─────────────────────────────────┘ │
│                                     │
│ 啟用                                │
│ [ON]                                │  ← 啟用開關
└─────────────────────────────────────┘
```

---

## ⚠️ 已知限制

當前版本為 **UI 原型**,以下功能尚未實作:

1. **鬧鐘觸發**: 鬧鐘不會實際響鈴 (需完成 Alarm Scheduler)
2. **音訊播放**: 無音效播放功能
3. **互動遊戲**: 關閉鬧鐘的遊戲尚未實作
4. **Web 控制面板**: 遠端控制功能尚未實作
5. **啟動畫面**: 無 5 秒載入畫面
6. **手勢操作**: 滑動刪除等進階手勢尚未實作

---

## 🐛 疑難排解

### 問題 1: Kivy 安裝失敗

**錯誤**: `ModuleNotFoundError: No module named 'kivy'`

**解決**:
```bash
# 確保虛擬環境已啟用
source venv/bin/activate

# 確認系統依賴已安裝
sudo apt install python3-dev libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev

# 重新安裝 Kivy
pip install --upgrade pip
pip install kivy==2.3.0
```

### 問題 2: 視窗無法顯示 (SSH 環境)

**錯誤**: `RuntimeError: Could not initialize EGL display`

**原因**: SSH 連線環境無 X11 顯示支援

**解決**:
1. **在本地機器執行** (推薦)
   ```bash
   # 下載專案到本地機器
   git clone <repository-url>
   cd Alarm-clock
   # 然後執行安裝與測試步驟
   ```

2. **啟用 X11 Forwarding** (較慢)
   ```bash
   # SSH 連線時加入 -X 參數
   ssh -X user@remote-host

   # 執行 UI
   python3 src/main.py --dev
   ```

3. **使用 VNC / Remote Desktop**
   - 在遠端機器安裝桌面環境
   - 透過 VNC 連線後執行 UI

### 問題 3: 虛擬環境建立失敗

**錯誤**: `ensurepip is not available`

**解決**:
```bash
# Ubuntu/Debian
sudo apt install python3.12-venv

# 重新建立虛擬環境
rm -rf venv
python3 -m venv venv
```

### 問題 4: Pydantic 驗證錯誤

**錯誤**: `ValidationError: ...`

**解決**:
```bash
# 檢查 data/config.json 格式是否正確
cat data/config.json

# 如果損毀,刪除後會自動重建
rm data/config.json data/alarms.json
python3 src/main.py --dev
```

---

## 📊 開發進度

```
總任務: 110 項
已完成: 26 項 (23.6%)

Phase 1: Setup          ✅ 10/10 (100%)
Phase 2: Foundational   ✅  9/9  (100%)
Phase 3: User Story 1   🔄  7/13 (53.8%)
Phase 4: User Story 2   ⏳  0/19 (0%)
Phase 5: User Story 3   ⏳  0/17 (0%)
Phase 6: User Story 4   ⏳  0/10 (0%)
Phase 7: User Story 5   ⏳  0/13 (0%)
Phase 8: Polish         ⏳  0/18 (0%)
```

---

## 📝 下一步

建議測試順序:
1. ✅ 執行 UI 並測試基本功能
2. ✅ 新增幾個鬧鐘並驗證資料持久化
3. ✅ 測試編輯與刪除功能
4. ⏳ 回報任何 UI/UX 問題
5. ⏳ 繼續實作 T027-T033 (Alarm Scheduler)

---

## 📞 支援

如遇問題請查看:
- [INSTALL.md](INSTALL.md) - 詳細安裝指南
- [README.md](README.md) - 專案說明
- [data/logs/alarm-clock.log](data/logs/alarm-clock.log) - 執行日誌
- [data/logs/error.log](data/logs/error.log) - 錯誤日誌

**祝測試順利! 🎉**
