# Technical Research: AlarmClock Embedded Edition

**Date**: 2025-10-07
**Phase**: 0 - Technology Selection & Best Practices

## Overview

本文件記錄所有技術選擇的研究過程、決策理由與替代方案評估。所有決策需符合憲章原則（特別是 Local First, Touch First, 24/7 Reliability）。

---

## 1. UI 框架選擇

### Decision: Kivy 2.3+

**Rationale**:
- **觸控優先**: Kivy 原生支援多點觸控,無需額外配置,符合原則 3（Touch First）
- **全螢幕模式**: 內建 fullscreen 模式,適合嵌入式設備
- **跨平台**: 同一程式碼可在 Ubuntu 與 macOS 運行,符合原則 13（一致性與可重現）
- **輕量級**: 記憶體占用低（< 50MB），符合性能約束
- **Python 整合**: 與 Python 生態系統完美整合,便於與其他模組協作

**Alternatives Considered**:

1. **PyQt6/PySide6**
   - 優點: 成熟穩定,UI 元件豐富
   - 缺點: 觸控支援較弱,需額外配置;記憶體占用較高（~150MB）;授權問題（PyQt6 需商業授權）
   - 拒絕理由: 不符合觸控優先與記憶體約束

2. **Tkinter**
   - 優點: Python 內建,無需安裝
   - 缺點: 觸控支援極差,UI 老舊,全螢幕模式支援不佳
   - 拒絕理由: 無法滿足觸控與視覺品質要求

3. **Electron + Web 技術**
   - 優點: 現代化 UI,開發快速
   - 缺點: 記憶體占用極高（~300MB+）,啟動慢,不符合嵌入式約束
   - 拒絕理由: 違反性能約束與啟動時間要求（5 秒內）

**Best Practices**:
- 使用 KV 語言分離 UI 與邏輯
- 實作自訂 Widget 而非修改內建元件
- 使用 Clock.schedule_interval 實現即時時鐘更新（每秒）
- 設定 Config.set('graphics', 'fullscreen', 'auto') 自動全螢幕

---

## 2. 音訊處理方案

### Decision: pygame 2.5+ (mixer module)

**Rationale**:
- **漸進音量控制**: pygame.mixer.music.set_volume() 支援即時音量調整（0.0-1.0）
- **淡入淡出**: 內建 fadeout() 方法,可實現平滑淡出
- **跨平台音訊**: 自動偵測系統音訊後端（ALSA on Linux, CoreAudio on macOS）
- **輕量級**: 記憶體占用低,CPU 效率高
- **格式支援**: 原生支援 mp3, wav, ogg

**Alternatives Considered**:

1. **pydub + simpleaudio**
   - 優點: 功能豐富,支援複雜音訊處理
   - 缺點: 需依賴 ffmpeg,部署複雜;音量控制不夠平滑
   - 拒絕理由: 違反簡單性原則,外部依賴過多

2. **python-vlc**
   - 優點: 強大的媒體播放能力
   - 缺點: 需安裝 VLC,記憶體占用高,過於複雜
   - 拒絕理由: 不符合嵌入式輕量化要求

3. **PyAudio**
   - 優點: 低階控制能力強
   - 缺點: 需手動實作淡入淡出與音量曲線,複雜度高
   - 拒絕理由: 開發成本高,不符合簡單性原則

**Best Practices**:
- 使用 threading 在背景執行音量漸進邏輯（避免阻塞 UI）
- 實作自訂 VolumeController 類別,封裝音量曲線計算（線性或 ease-in-out）
- 預載入音效至記憶體（pygame.mixer.Sound），避免延遲
- 設定 mixer.init(frequency=44100, size=-16, channels=2, buffer=512) 確保低延遲

**音量曲線實作**:
```python
# 60 秒從 10% 漸進到 100%
duration = 60  # seconds
steps = duration * 10  # 10 updates per second
for i in range(steps):
    volume = 0.1 + (0.9 * i / steps)  # Linear 10% -> 100%
    pygame.mixer.music.set_volume(volume)
    time.sleep(0.1)
```

---

## 3. 外部音源偵測與切換

### Decision: pyalsaaudio (Linux) + 系統預設 (macOS)

**Rationale**:
- **Linux (Ubuntu)**: pyalsaaudio 可列舉音訊裝置,偵測 AUX/USB 插入事件
- **macOS**: 使用 CoreAudio 系統預設行為（自動切換）
- **跨平台抽象**: 實作 AudioDeviceManager 介面,隱藏平台差異

**Alternatives Considered**:

1. **sounddevice**
   - 優點: 跨平台統一 API
   - 缺點: 無法偵測裝置插拔事件,需輪詢
   - 拒絕理由: 無法達成「插入即切換」要求

2. **直接使用 ALSA API (ctypes)**
   - 優點: 完全控制
   - 缺點: 僅支援 Linux,macOS 需另寫實作
   - 拒絕理由: 增加維護成本

**Best Practices**:
- 使用 udev (Linux) 監聽裝置插拔事件,觸發切換
- macOS 依賴系統自動切換,無需額外實作
- 實作 fallback 機制:若外部裝置失效,立即切回內建喇叭
- 記錄裝置切換事件至 log,便於除錯

---

## 4. Web 控制面板技術

### Decision: FastAPI 0.104+ + Uvicorn + Jinja2 模板

**Rationale**:
- **現代化 API**: FastAPI 支援 async/await,適合 WebSocket 即時同步
- **輕量高效**: Uvicorn ASGI 伺服器啟動快,記憶體占用低（~30MB）
- **自動文件**: 內建 Swagger UI,便於開發與測試
- **WebSocket 支援**: 原生 WebSocket,可實現 ≤500ms 同步延遲
- **模板引擎**: Jinja2 生成 HTML,無需複雜前端框架

**Alternatives Considered**:

1. **Flask + Flask-SocketIO**
   - 優點: 成熟穩定,生態系統豐富
   - 缺點: 不支援 async,WebSocket 實作較複雜
   - 拒絕理由: FastAPI 更適合即時同步需求

2. **純靜態 HTML + JavaScript**
   - 優點: 最輕量
   - 缺點: 需手寫大量 JavaScript,無後端驗證
   - 拒絕理由: 開發成本高,缺乏設定驗證

**Best Practices**:
- 使用 FastAPI dependency injection 管理共享狀態（鬧鐘列表）
- WebSocket 連線時立即推送完整狀態,後續僅推送變更
- 限制同時連線數（max 5），避免資源耗盡
- 設定 CORS 僅允許本地網段（192.168.x.x, 10.x.x.x）
- 使用 HTTP Basic Auth 實作可選密碼保護

**安全性實作**:
```python
# 限制本地網段訪問
@app.middleware("http")
async def local_network_only(request, call_next):
    client_ip = request.client.host
    if not is_local_ip(client_ip):
        return JSONResponse({"error": "Access denied"}, status_code=403)
    return await call_next(request)
```

---

## 5. 時間同步方案

### Decision: ntplib + system clock fallback

**Rationale**:
- **NTP 校時**: ntplib 簡單可靠,可從 NTP 伺服器取得正確時間
- **離線容錯**: 若 NTP 失敗,使用系統時間（datetime.now()）
- **RTC 支援**: Ubuntu 系統自帶 RTC（Real-Time Clock），斷電後時間仍準確
- **輕量級**: 無額外背景服務,僅在啟動與定時觸發同步

**Alternatives Considered**:

1. **systemd-timesyncd (Linux)**
   - 優點: 系統級時間同步
   - 缺點: 需 root 權限,macOS 不適用
   - 拒絕理由: 違反跨平台一致性

2. **chronyd/ntpd**
   - 優點: 企業級精準度
   - 缺點: 需安裝額外服務,過於複雜
   - 拒絕理由: 不符合簡單性原則

**Best Practices**:
- 啟動時嘗試 NTP 同步（timeout 3 秒）
- 每 24 小時自動重新同步（若有網路）
- NTP 失敗時顯示「時間未同步」提示,但不阻斷核心功能
- 使用 pool.ntp.org 作為預設 NTP 伺服器

**實作範例**:
```python
import ntplib
from datetime import datetime

def sync_time():
    try:
        client = ntplib.NTPClient()
        response = client.request('pool.ntp.org', timeout=3)
        ntp_time = datetime.fromtimestamp(response.tx_time)
        # Apply time (需 root 權限,或僅記錄偏移量)
        return ntp_time, True
    except:
        return datetime.now(), False  # Fallback to system time
```

---

## 6. 設定檔格式

### Decision: JSON (config.json, alarms.json)

**Rationale**:
- **人類可讀**: JSON 格式簡單,便於手動編輯與除錯
- **Python 原生支援**: json 模組無需額外依賴
- **結構化驗證**: 可用 pydantic 進行型別驗證
- **跨平台**: 文字格式,無編碼問題

**Alternatives Considered**:

1. **YAML**
   - 優點: 更易讀,支援註解
   - 缺點: 需 PyYAML 依賴,解析較慢
   - 拒絕理由: 增加依賴,無顯著優勢

2. **SQLite**
   - 優點: 支援複雜查詢
   - 缺點: 過於複雜,鎖定問題,不易手動編輯
   - 拒絕理由: 違反簡單性原則（資料量小不需資料庫）

3. **TOML**
   - 優點: 易讀,支援註解
   - 缺點: Python 3.11 以下需額外依賴
   - 拒絕理由: 不如 JSON 普及

**Best Practices**:
- 使用 pydantic BaseModel 定義資料結構並驗證
- 寫入時使用 atomic write（寫暫存檔 → rename）避免損壞
- 每次變更後立即儲存（不批次處理）
- 設定檔加入版本號,便於未來升級遷移

**資料結構範例**:
```json
{
  "version": "1.0",
  "system": {
    "theme": "auto",
    "volume": 80,
    "ntp_server": "pool.ntp.org"
  },
  "alarms": [
    {
      "id": "alarm-001",
      "time": "07:00",
      "repeat": "weekday",
      "enabled": true,
      "sound": "default/bell.mp3",
      "game": "tap_target"
    }
  ]
}
```

---

## 7. 互動遊戲設計

### Decision: Kivy Canvas + 簡單幾何圖形

**Rationale**:
- **輕量級**: 使用 Kivy 內建 Canvas 繪圖,無需遊戲引擎
- **觸控友善**: 大型按鈕/目標（≥80dp），適合半清醒狀態操作
- **快速完成**: 設計目標 30 秒內完成,確保 95% 成功率
- **隨機性**: 每次隨機選擇遊戲類型,避免習慣性操作

**遊戲類型**:

1. **點擊目標（Tap Target）**
   - 螢幕隨機位置出現 3-5 個圓形目標
   - 使用者需依序點擊（數字標示順序）
   - 難度: 簡單（目標大小 100dp）

2. **拖曳任務（Drag Task）**
   - 左側出現形狀圖示,需拖曳到右側對應框內
   - 3 個形狀（圓形、方形、三角形）
   - 難度: 中等（需精準拖曳）

3. **數學題（Math Puzzle）** - 備選
   - 簡單加減法（例如 3 + 5 = ?）
   - 四個選項按鈕
   - 難度: 中等（需思考）

**Best Practices**:
- 使用大型觸控目標（≥80dp），避免誤觸
- 提供視覺回饋（點擊時目標變色/縮放）
- 錯誤時震動提示（若裝置支援）
- 遊戲完成後顯示鼓勵訊息（「早安！」）

---

## 8. 日誌與監控

### Decision: Python logging 模組 + 輪替日誌檔

**Rationale**:
- **標準化**: Python 內建,無需額外依賴
- **結構化**: 支援不同 level（DEBUG, INFO, ERROR）
- **輪替**: RotatingFileHandler 避免日誌檔無限增長
- **除錯友善**: 可輸出至檔案與 console

**Best Practices**:
- 日誌檔位置: data/logs/alarm_clock.log
- 最大檔案大小: 10MB,保留 5 個備份
- 格式: `[時間] [Level] [模組] 訊息`
- 關鍵事件必須記錄:
  - 鬧鐘觸發
  - 音量變化
  - 裝置切換
  - Web 連線
  - 錯誤與例外

**實作範例**:
```python
import logging
from logging.handlers import RotatingFileHandler

logger = logging.getLogger('alarm_clock')
handler = RotatingFileHandler('data/logs/alarm_clock.log', maxBytes=10*1024*1024, backupCount=5)
formatter = logging.Formatter('[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(logging.INFO)
```

---

## 9. 測試策略

### Decision: pytest + pytest-asyncio + pytest-cov

**Rationale**:
- **pytest**: 現代化測試框架,語法簡潔
- **pytest-asyncio**: 支援測試 FastAPI async 端點
- **pytest-cov**: 生成覆蓋率報告,確保測試完整性

**測試層級**:

1. **單元測試（Unit Tests）**
   - 測試各模組獨立功能（alarm, audio, config）
   - Mock 外部依賴（檔案系統、網路）
   - 目標覆蓋率: ≥80%

2. **整合測試（Integration Tests）**
   - 測試模組間互動（鬧鐘觸發 → 音訊播放）
   - 使用真實設定檔與音效檔
   - 驗證 WebSocket 同步

3. **合約測試（Contract Tests）**
   - 測試 Web API 端點行為
   - 驗證請求/回應格式
   - 使用 FastAPI TestClient

**Best Practices**:
- 使用 fixtures 準備測試資料（模擬鬧鐘、音效檔）
- 測試前清理環境,確保獨立性
- 使用 monkeypatch 替換系統時間（測試鬧鐘觸發）
- CI/CD 中自動執行所有測試

---

## 10. 跨平台部署

### Decision: PyInstaller 打包 + systemd (Linux) / launchd (macOS)

**Rationale**:
- **PyInstaller**: 可將 Python 應用打包成單一執行檔,包含所有依賴
- **systemd**: Ubuntu 標準服務管理,支援開機自啟
- **launchd**: macOS 服務管理,開發測試用

**部署流程**:

1. **Ubuntu (生產環境)**
   - PyInstaller 打包: `pyinstaller --onefile --windowed main.py`
   - 建立 systemd service: `/etc/systemd/system/alarm-clock.service`
   - 啟用自動啟動: `systemctl enable alarm-clock`

2. **macOS (開發環境)**
   - 直接執行 Python 腳本（開發時）
   - 或使用 PyInstaller 打包測試

**Best Practices**:
- 使用 virtualenv 隔離依賴
- requirements.txt 固定版本號
- 測試打包後執行檔是否正常運作
- 設定 systemd Restart=always 確保崩潰後自動重啟

---

## 11. QR Code 生成

### Decision: qrcode 函式庫

**Rationale**:
- **輕量級**: 純 Python 實作,無外部依賴
- **簡單易用**: 幾行程式碼即可生成 QR code
- **Pillow 整合**: 可直接生成 PNG 或轉為 Kivy Texture

**Best Practices**:
- 生成內容: `http://<device_ip>:8080`
- 錯誤修正等級: Medium（平衡大小與容錯）
- 顯示於主畫面角落,不干擾時鐘顯示

**實作範例**:
```python
import qrcode
from io import BytesIO

def generate_qr_code(url):
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    # Convert to Kivy Texture...
```

---

## 12. 鬧鐘排程引擎（補充評估）

### Decision: Python asyncio + 自訂排程邏輯

**Rationale**:
- **精準控制**: 可完全掌控鬧鐘觸發時機與邏輯
- **輕量級**: 無額外依賴,使用 Python 內建 asyncio
- **整合性**: 與現有事件循環（Kivy, FastAPI）協同運作

**Alternatives Considered**:

1. **APScheduler**
   - 優點: 功能豐富,支援多種觸發器（cron, interval, date）
   - 缺點: 較重量級（~500KB），功能過剩;需額外配置與學習成本
   - 拒絕理由: 本專案僅需簡單時間觸發,不需複雜排程功能

2. **schedule**
   - 優點: 簡單易用,API 直觀
   - 缺點: 基於輪詢（非事件驅動），延遲較高;不支援 async
   - 拒絕理由: 延遲可能超過 1 秒,不符合精準度要求

**Best Practices**:
- 使用 asyncio.create_task 建立鬧鐘監控任務
- 每秒檢查當前時間是否匹配鬧鐘時間（精度 ±1 秒）
- 觸發後使用 asyncio.Event 通知 UI 與音訊模組

**實作範例**:
```python
import asyncio
from datetime import datetime

async def alarm_monitor(alarms):
    while True:
        now = datetime.now()
        current_time = now.strftime("%H:%M")

        for alarm in alarms:
            if alarm.enabled and alarm.time == current_time:
                await trigger_alarm(alarm)

        await asyncio.sleep(1)  # Check every second
```

---

## 13. 區網名稱解析（補充評估）

### Decision: 直接使用 IP 地址 + QR Code

**Rationale**:
- **簡單可靠**: IP 地址直接可用,無需額外服務
- **無依賴**: 不需安裝 Avahi/Bonjour
- **跨平台**: macOS 與 Linux 皆適用

**Alternatives Considered**:

1. **Avahi (Linux) / Bonjour (macOS)**
   - 優點: 使用友善的 `alarm.local` 名稱
   - 缺點: 需額外安裝與配置;某些網路環境可能不支援 mDNS;增加複雜度
   - 拒絕理由: QR Code 已提供便利連線方式,mDNS 非必要

**Best Practices**:
- 主螢幕顯示當前 IP 地址與 QR Code
- QR Code 內容: `http://<device-ip>:8080`
- 使用 `socket.gethostbyname(socket.gethostname())` 取得本地 IP

**未來擴展**:
- 若使用者反饋需要,可在後續版本新增 Avahi 支援

---

## 14. 依賴管理工具（補充評估）

### Decision: pip + requirements.txt

**Rationale**:
- **標準化**: Python 官方工具,無學習成本
- **輕量級**: 無額外抽象層
- **CI/CD 友善**: 所有 CI 環境原生支援

**Alternatives Considered**:

1. **Poetry**
   - 優點: 現代化依賴管理,自動解決版本衝突,支援 pyproject.toml
   - 缺點: 增加工具鏈複雜度;某些環境需額外安裝
   - 拒絕理由: 本專案依賴簡單,不需複雜版本管理

2. **pipenv**
   - 優點: 整合 virtualenv 與 requirements
   - 缺點: 速度較慢;專案維護趨緩
   - 拒絕理由: pip + venv 已足夠

**Best Practices**:
- 使用 `pip freeze > requirements.txt` 鎖定版本
- 註明最低版本要求（例如 `kivy>=2.3.0`）
- 分離開發依賴（requirements-dev.txt）

---

## 15. 前端框架選擇（Web 控制面板）

### Decision: Bootstrap 5 + Vanilla JavaScript + Jinja2

**Rationale**:
- **輕量級**: Bootstrap 提供響應式 UI,無需複雜框架
- **快速開發**: Vanilla JS 足以處理 WebSocket 與 DOM 更新
- **伺服器渲染**: Jinja2 模板簡化初始頁面生成

**Alternatives Considered**:

1. **Vue.js / React**
   - 優點: 現代化元件開發,狀態管理佳
   - 缺點: 需打包工具（Webpack/Vite），增加複雜度;打包後體積大
   - 拒絕理由: 過度工程,不符合簡單性原則

2. **HTMX**
   - 優點: 極簡,使用 HTML 屬性實現互動
   - 缺點: WebSocket 支援較弱,需額外擴展
   - 拒絕理由: WebSocket 是核心需求,HTMX 不適合

**Best Practices**:
- 使用 Bootstrap grid 系統實現響應式佈局
- WebSocket 連線失敗時顯示重連提示
- 使用 localStorage 儲存使用者偏好（主題、語言）

---

## Summary of Key Decisions

| 領域 | 選擇 | 理由 |
|-----|------|------|
| UI 框架 | Kivy 2.3+ | 觸控優先、跨平台、輕量 |
| 音訊播放 | pygame 2.5+ | 漸進音量、淡入淡出、輕量 |
| 音源切換 | pyalsaaudio (Linux) | 偵測裝置插拔 |
| Web 框架 | FastAPI + Uvicorn | 高效、WebSocket、async |
| 時間同步 | ntplib + fallback | 離線容錯 |
| 設定檔 | JSON（非 TinyDB） | 簡單、可讀、原生支援 |
| 鬧鐘排程 | asyncio（非 APScheduler） | 精準、輕量、整合性佳 |
| 區網解析 | IP + QR Code（非 Avahi） | 簡單可靠、無額外依賴 |
| 依賴管理 | pip（非 Poetry） | 標準化、輕量 |
| 前端框架 | Bootstrap + Vanilla JS | 輕量、快速開發 |
| 遊戲實作 | Kivy Canvas | 輕量、觸控友善 |
| 日誌 | Python logging | 標準化、輪替 |
| 測試 | pytest + async | 現代化、支援 async |
| 部署 | PyInstaller + systemd | 單一執行檔、開機自啟 |

**關鍵決策摘要**:
- 拒絕 APScheduler, TinyDB, Poetry, Avahi: 皆因功能過剩或增加不必要複雜度
- 優先選擇 Python 內建模組與輕量級函式庫
- 所有選擇皆符合憲章原則,特別是 **Local First**、**Touch First**、**24/7 Reliability**、**Simplicity**
