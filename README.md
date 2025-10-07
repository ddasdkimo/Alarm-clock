# AlarmClock Embedded Edition

全螢幕嵌入式鬧鐘應用程式,專為 Ubuntu 22.04+ (7 吋觸控螢幕) 與 macOS 13+ 設計。

## 功能特色

- **全螢幕時鐘顯示**: 大字體 (≥180pt) 時間顯示,觸控優先操作
- **智慧鬧鐘系統**: 支援多組鬧鐘、漸進音量喚醒 (10% → 100%)
- **互動喚醒機制**: 點擊目標或拖曳遊戲確保完全清醒
- **Web 控制面板**: 透過手機/電腦遠端設定鬘鐘
- **離線優先設計**: 所有功能離線可用,網路僅用於時間同步
- **自動音源切換**: 支援 AUX/USB 音訊裝置自動偵測

## 系統需求

### 硬體
- **開發機**: macOS 13+ 或 Ubuntu 22.04+
- **生產裝置**: Ubuntu 22.04+ with 7" touchscreen
- **記憶體**: ≥ 2GB RAM
- **儲存空間**: ≥ 2GB

### 軟體
- Python 3.11+
- pip 23+
- git

## 快速開始

### 1. 複製專案

```bash
git clone <repository-url>
cd Alarm-clock
git checkout 001-alarm-clock-baseline
```

### 2. 建立虛擬環境

```bash
python3.11 -m venv venv
source venv/bin/activate  # macOS/Linux
```

### 3. 安裝依賴

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. 初始化資料目錄

```bash
# 建立預設設定檔
cat > data/config.json << 'EOF'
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
  "log_level": "INFO",
  "max_concurrent_web_clients": 5,
  "audio_fade_in_duration": 60,
  "audio_start_volume": 10
}
EOF

# 建立預設鬧鐘列表
echo '{"alarms": []}' > data/alarms.json
```

### 5. 執行應用程式

```bash
python src/main.py --dev
```

預期行為:
- Kivy 視窗開啟 (800x600 或全螢幕)
- 顯示當前時間 (大字體)
- Web 伺服器啟動於 http://0.0.0.0:8080
- Console 顯示 log 訊息

### 6. 存取 Web 控制面板

開啟瀏覽器:
```
http://<device-ip>:8080
```

## 開發工作流程

### 執行測試

```bash
# 所有測試
pytest tests/ -v --cov=src --cov-report=html

# 特定模組
pytest tests/unit/test_alarm/ -v
```

### 程式碼格式化

```bash
black src/
flake8 src/
mypy src/
```

### 新增鬧鐘 (API 測試)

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

## 專案結構

```
Alarm-clock/
├── src/
│   ├── ui/              # Kivy 全螢幕介面
│   ├── alarm/           # 鬧鐘排程引擎
│   ├── audio/           # 音訊播放與音量控制
│   ├── game/            # 互動喚醒遊戲
│   ├── web/             # FastAPI Web 伺服器
│   ├── config/          # 設定檔管理
│   └── utils/           # 工具模組
├── tests/
│   ├── unit/            # 單元測試
│   ├── integration/     # 整合測試
│   └── contract/        # API 合約測試
├── data/
│   ├── config.json      # 系統設定
│   ├── alarms.json      # 鬧鐘列表
│   └── audio/           # 音效檔儲存
├── assets/
│   ├── fonts/           # 字型檔
│   ├── icons/           # UI 圖示
│   └── sounds/          # 預設音效
└── specs/               # 功能規格文件
```

## 生產部署 (Ubuntu)

### 打包應用程式

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name alarm-clock src/main.py
```

### 建立 systemd service

```bash
sudo cp scripts/alarm-clock.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable alarm-clock
sudo systemctl start alarm-clock
```

## 疑難排解

### Kivy 無法啟動

```bash
source venv/bin/activate
pip install kivy==2.3.0
```

### 音訊無法播放 (Ubuntu)

```bash
sudo apt-get install alsa-utils
aplay -l  # 檢查音訊裝置
```

### Web 伺服器 port 被佔用

```bash
lsof -i :8080  # 找出佔用程序
# 或修改 data/config.json 中的 web_port
```

## 技術文件

- [功能規格](specs/001-alarm-clock-baseline/spec.md)
- [實作計畫](specs/001-alarm-clock-baseline/plan.md)
- [資料模型](specs/001-alarm-clock-baseline/data-model.md)
- [API 規格](specs/001-alarm-clock-baseline/contracts/api-spec.yaml)
- [WebSocket 規格](specs/001-alarm-clock-baseline/contracts/websocket-spec.md)
- [快速開始指南](specs/001-alarm-clock-baseline/quickstart.md)

## 專案原則

本專案遵循 15 項核心憲章原則 (詳見 [constitution.md](.specify/memory/constitution.md)):

1. 單一用途、無干擾
2. Always-On Minimalism
3. 可觸控即操作
4. 喚醒而非驚醒
5. 音訊即時可控
6. Local First, Network Optional
7. 透明同步
8. 穩定啟動
9. 可維護性高
10. 安全但不繁瑣
11. Human-Centered Feedback
12. 無聲錯誤
13. 一致性與可重現
14. 永續運作
15. Spec-Driven Process Discipline

## 授權

MIT License

## 支援

如遇問題請查閱:
- [GitHub Issues](<repository-url>/issues)
- [快速開始指南](specs/001-alarm-clock-baseline/quickstart.md)
- [研究文件](specs/001-alarm-clock-baseline/research.md)
