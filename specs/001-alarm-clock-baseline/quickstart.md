# Quick Start Guide: AlarmClock Embedded Edition

**Version**: 1.0.0
**Date**: 2025-10-07

本指南協助開發者快速建立開發環境、執行應用程式、並驗證核心功能。

---

## Prerequisites

### 硬體需求
- **開發機**: macOS 13+ 或 Ubuntu 22.04+
- **生產裝置**: Ubuntu 22.04+ with 7" touchscreen (optional for development)
- **記憶體**: ≥ 2GB RAM
- **儲存空間**: ≥ 2GB free space

### 軟體需求
- Python 3.11+
- pip 23+
- git

---

## Step 1: Clone Repository

```bash
git clone <repository-url>
cd Alarm-clock
git checkout 001-alarm-clock-baseline
```

---

## Step 2: Setup Python Environment

### 建立虛擬環境

```bash
python3.11 -m venv venv
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate  # Windows（非目標平台）
```

### 安裝依賴套件

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**requirements.txt** 內容（開發階段示例）:

```
# UI Framework
kivy==2.3.0
kivy-garden==0.1.5

# Web Framework
fastapi==0.104.0
uvicorn[standard]==0.24.0
websockets==12.0
jinja2==3.1.2
python-multipart==0.0.6

# Audio
pygame==2.5.2
pyalsaaudio==0.10.0  # Linux only

# Utilities
pydantic==2.4.2
ntplib==0.4.0
qrcode[pil]==7.4.2
python-dotenv==1.0.0

# Testing
pytest==7.4.3
pytest-asyncio==0.21.1
pytest-cov==4.1.0
httpx==0.25.0  # For FastAPI testing

# Development
black==23.11.0
flake8==6.1.0
mypy==1.7.0
```

### 驗證安裝

```bash
python -c "import kivy; print(f'Kivy version: {kivy.__version__}')"
python -c "import fastapi; print(f'FastAPI version: {fastapi.__version__}')"
python -c "import pygame; print(f'pygame version: {pygame.version.ver}')"
```

預期輸出:
```
Kivy version: 2.3.0
FastAPI version: 0.104.0
pygame version: 2.5.2
```

---

## Step 3: Initialize Data Directory

```bash
mkdir -p data/audio/default data/audio/custom data/logs
mkdir -p assets/fonts assets/icons assets/sounds
```

### 建立預設設定檔

**data/config.json**:

```json
{
  "version": "1.0",
  "theme": "auto",
  "brightness": 80,
  "default_volume": 70,
  "ntp_server": "pool.ntp.org",
  "ntp_enabled": true,
  "ntp_interval": 86400,
  "web_port": 8080,
  "web_auth_enabled": false,
  "web_password": null,
  "log_level": "INFO",
  "max_concurrent_web_clients": 5,
  "audio_fade_in_duration": 60,
  "audio_start_volume": 10
}
```

**data/alarms.json**:

```json
{
  "alarms": []
}
```

### 下載預設音效檔（示例）

```bash
# 使用 CC0/Public Domain 音效或自行準備
# 例如從 freesound.org 下載
wget -O data/audio/default/bell.mp3 "https://example.com/bell.mp3"
wget -O data/audio/default/piano.mp3 "https://example.com/piano.mp3"
```

或暫時使用 pygame 內建測試音:

```bash
python -c "import pygame; pygame.mixer.init(); print('Audio system ready')"
```

---

## Step 4: Run Application (Development Mode)

### 方式 1: 直接執行（開發用）

```bash
python src/main.py --dev
```

**預期行為**:
- Kivy 視窗開啟（800x600 或全螢幕）
- 顯示當前時間（大字體）
- Web 伺服器啟動於 http://0.0.0.0:8080
- Console 顯示 log 訊息

### 方式 2: 分離模式（測試 Web 與 UI 獨立）

**Terminal 1 - 啟動 Web Server**:
```bash
python src/web/api.py
```

**Terminal 2 - 啟動 UI**:
```bash
python src/ui/main.py
```

---

## Step 5: Verify Core Functionality

### 5.1 時鐘顯示

**驗證項目**:
- [ ] 時間正確顯示（HH:MM 格式）
- [ ] 日期正確顯示
- [ ] 字體大小 ≥ 180pt（目測清晰可見）
- [ ] 每秒更新時間

**測試指令**:
```python
# 在 Python console 測試時間取得
from datetime import datetime
print(datetime.now().strftime("%H:%M"))
```

### 5.2 鬧鐘設定（透過 Web API）

**新增鬧鐘**:
```bash
curl -X POST http://localhost:8080/api/v1/alarms \
  -H "Content-Type: application/json" \
  -d '{
    "time": "14:30",
    "repeat": "once",
    "label": "測試鬧鐘",
    "enabled": true
  }'
```

**預期回應**:
```json
{
  "id": "550e8400-...",
  "time": "14:30",
  "repeat": "once",
  "enabled": true,
  "label": "測試鬧鐘",
  ...
}
```

**取得所有鬧鐘**:
```bash
curl http://localhost:8080/api/v1/alarms
```

### 5.3 WebSocket 即時同步

**使用 websocat 測試**:

```bash
# 安裝 websocat
cargo install websocat

# 連線 WebSocket
websocat ws://localhost:8080/ws
```

**預期收到 snapshot 訊息**:
```json
{
  "type": "snapshot",
  "timestamp": "2025-10-07T...",
  "data": {
    "alarms": [...],
    "system_status": {...}
  }
}
```

**在另一個 terminal 新增鬧鐘，應即時收到 `alarm_created` 事件。**

### 5.4 音訊播放測試

```bash
python -c "
import pygame
pygame.mixer.init()
pygame.mixer.music.load('data/audio/default/bell.mp3')
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play()
import time
time.sleep(3)
pygame.mixer.music.fadeout(1000)
time.sleep(1)
"
```

**預期行為**:
- 播放音效 3 秒
- 音量淡出 1 秒
- 無爆音或斷音

### 5.5 NTP 時間同步

```bash
python -c "
import ntplib
from datetime import datetime
client = ntplib.NTPClient()
try:
    response = client.request('pool.ntp.org', timeout=3)
    ntp_time = datetime.fromtimestamp(response.tx_time)
    print(f'NTP時間: {ntp_time}')
    print('同步成功')
except Exception as e:
    print(f'同步失敗: {e}')
    print('將使用系統時間（符合離線運作原則）')
"
```

---

## Step 6: Run Tests

### 執行所有測試

```bash
pytest tests/ -v --cov=src --cov-report=html
```

**預期輸出**:
```
tests/unit/test_alarm/test_scheduler.py::test_create_alarm PASSED
tests/unit/test_config/test_manager.py::test_load_config PASSED
tests/integration/test_api.py::test_create_alarm_endpoint PASSED
...
=========================== 80% coverage ===========================
```

### 執行特定測試

```bash
# 僅測試鬧鐘模組
pytest tests/unit/test_alarm/ -v

# 僅測試 Web API
pytest tests/contract/test_api.py -v

# 僅測試音訊模組
pytest tests/unit/test_audio/ -v
```

---

## Step 7: Access Web Control Panel

### 開啟瀏覽器（手機或桌面）

```
http://<dev-machine-ip>:8080
```

**預期畫面**:
- 響應式 Web 介面
- 顯示當前鬧鐘列表
- 「新增鬧鐘」按鈕
- 系統狀態顯示（網路連線、下一個鬧鐘）

### 測試新增鬧鐘（透過 Web UI）

1. 點擊「新增鬧鐘」
2. 設定時間: 14:35
3. 重複模式: 每日
4. 音效: bell.mp3
5. 儲存

**驗證**:
- [ ] 鬧鐘立即顯示於列表
- [ ] 主螢幕（Kivy UI）即時更新顯示新鬧鐘
- [ ] WebSocket 推送 `alarm_created` 事件

---

## Step 8: Test Alarm Trigger (Manual)

### 設定鬧鐘為 1 分鐘後

```bash
# 取得當前時間 + 1 分鐘
ALARM_TIME=$(date -u -d '+1 minute' '+%H:%M')

curl -X POST http://localhost:8080/api/v1/alarms \
  -H "Content-Type: application/json" \
  -d "{
    \"time\": \"$ALARM_TIME\",
    \"repeat\": \"once\",
    \"enabled\": true
  }"
```

**等待 1 分鐘後，驗證**:
- [ ] 音訊開始播放（音量從 10% 漸進增加）
- [ ] 螢幕顯示互動遊戲（點擊目標或拖曳）
- [ ] 完成遊戲後顯示「停止」與「貪睡」按鈕
- [ ] 點擊「停止」後音量淡出,鬧鐘停止

---

## Troubleshooting

### 問題 1: Kivy 無法啟動

**錯誤訊息**: `ImportError: No module named 'kivy'`

**解決方式**:
```bash
# 確認虛擬環境已啟用
source venv/bin/activate

# 重新安裝 Kivy
pip install kivy==2.3.0
```

### 問題 2: 音訊無法播放

**錯誤訊息**: `pygame.error: No available audio device`

**解決方式（Ubuntu）**:
```bash
# 安裝 ALSA 工具
sudo apt-get install alsa-utils

# 檢查音訊裝置
aplay -l

# 測試音訊
speaker-test -t sine -f 1000 -l 1
```

**解決方式（macOS）**:
```bash
# 檢查系統音量設定
# 系統偏好設定 → 聲音 → 輸出
```

### 問題 3: Web 伺服器 port 已被佔用

**錯誤訊息**: `Address already in use`

**解決方式**:
```bash
# 找出佔用 8080 的程序
lsof -i :8080

# 終止程序或更換 port
# 修改 data/config.json 中的 web_port 為 8081
```

### 問題 4: NTP 同步失敗

**錯誤訊息**: `NTP request timed out`

**解決方式**:
- 確認網路連線
- 嘗試其他 NTP 伺服器（修改 config.json 中的 ntp_server）
- 或停用 NTP（設定 ntp_enabled: false），系統將使用本地時間

---

## Development Workflow

### 1. 修改程式碼

編輯 `src/` 目錄下的檔案

### 2. 執行測試

```bash
pytest tests/unit/test_<module>/ -v
```

### 3. 格式化程式碼

```bash
black src/
flake8 src/
mypy src/
```

### 4. 執行應用程式驗證

```bash
python src/main.py --dev
```

### 5. 提交變更

```bash
git add .
git commit -m "feat: <description>"
```

---

## Production Deployment (Ubuntu)

### 打包應用程式

```bash
# 安裝 PyInstaller
pip install pyinstaller

# 打包為單一執行檔
pyinstaller --onefile --windowed --name alarm-clock src/main.py

# 輸出位於 dist/alarm-clock
```

### 建立 systemd service

**`/etc/systemd/system/alarm-clock.service`**:

```ini
[Unit]
Description=AlarmClock Embedded Edition
After=network.target

[Service]
Type=simple
User=alarm
WorkingDirectory=/opt/alarm-clock
ExecStart=/opt/alarm-clock/alarm-clock
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

### 啟用自動啟動

```bash
sudo systemctl daemon-reload
sudo systemctl enable alarm-clock
sudo systemctl start alarm-clock

# 檢查狀態
sudo systemctl status alarm-clock

# 查看 log
journalctl -u alarm-clock -f
```

---

## Next Steps

1. **閱讀完整文件**:
   - [spec.md](./spec.md) - 功能規格
   - [plan.md](./plan.md) - 實作計畫
   - [data-model.md](./data-model.md) - 資料模型
   - [contracts/api-spec.yaml](./contracts/api-spec.yaml) - API 規格

2. **執行 `/speckit.tasks` 指令生成開發任務列表**

3. **開始實作 Phase 1: Setup & Foundational**

---

## Support

如遇問題請檢查:
- [GitHub Issues](https://github.com/.../issues)
- [Constitution](../../.specify/memory/constitution.md) - 專案原則
- [Research](./research.md) - 技術選擇理由

**Happy Coding! 🚀**
