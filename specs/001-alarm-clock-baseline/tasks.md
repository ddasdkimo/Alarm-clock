---
description: "AlarmClock Embedded Edition 開發任務列表"
---

# Tasks: AlarmClock Embedded Edition

**Input**: 設計文件來自 `/specs/001-alarm-clock-baseline/`
**Prerequisites**: plan.md (required), spec.md (required), data-model.md, contracts/, research.md, quickstart.md

**組織方式**: 任務按使用者情境分組,每個情境可獨立實作與測試。

## Format: `[ID] [P?] [Story] Description`
- **[P]**: 可平行執行（不同檔案、無依賴關係）
- **[Story]**: 所屬使用者情境（Setup, Found, US1, US2, US3, US4, US5, Polish）
- 包含精確檔案路徑

## Path Conventions
- **Single project**: `src/`, `tests/`, `data/`, `assets/` at repository root
- 路徑皆為絕對路徑從專案根目錄開始

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: 專案初始化與基礎結構建立

- [X] T001 [P] [Setup] 建立專案目錄結構（src/ui, src/alarm, src/audio, src/game, src/web, src/config, src/utils）
- [X] T002 [P] [Setup] 建立測試目錄結構（tests/unit, tests/integration, tests/contract, tests/fixtures）
- [X] T003 [P] [Setup] 建立資料目錄結構（data/audio/default, data/audio/custom, data/logs）
- [X] T004 [P] [Setup] 建立資源目錄結構（assets/fonts, assets/icons, assets/sounds）
- [X] T005 [Setup] 初始化 Python 專案（pyproject.toml 或 setup.py，指定 Python 3.11+）
- [X] T006 [Setup] 建立 requirements.txt（包含 Kivy 2.3+, FastAPI 0.104+, pygame 2.5+, pydantic, ntplib, qrcode, pytest）
- [X] T007 [P] [Setup] 建立 .gitignore（排除 venv/, __pycache__/, data/logs/, *.pyc）
- [X] T008 [P] [Setup] 建立 README.md（專案說明、安裝指令、執行方式）
- [X] T009 [P] [Setup] 準備預設音效檔（至少 3 個 mp3/wav 放入 assets/sounds/）
- [X] T010 [P] [Setup] 建立預設字型檔（大字體時鐘顯示用,放入 assets/fonts/）

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 核心基礎設施,必須完成後才能開始任何使用者情境開發

**⚠️ CRITICAL**: 此階段完成前,所有使用者情境無法開始

- [X] T011 [P] [Found] 實作 Config Manager 基礎類別（src/config/manager.py）- 讀寫 JSON 檔案、atomic write
- [X] T012 [P] [Found] 實作 Pydantic 資料模型（src/config/models.py）- Alarm, SystemConfig, AudioFile, WakeGame, SyncState
- [X] T013 [Found] 實作 Config Validator（src/config/validator.py）- 驗證設定檔格式與資料完整性
- [X] T014 [P] [Found] 建立預設 config.json 模板（data/config.json）- SystemConfig 預設值
- [X] T015 [P] [Found] 建立預設 alarms.json 模板（data/alarms.json）- 空陣列或範例鬧鐘
- [X] T016 [P] [Found] 實作 Logger 模組（src/utils/logger.py）- RotatingFileHandler, 格式化, 輸出至 data/logs/
- [X] T017 [Found] 建立應用程式主入口（src/main.py）- 啟動 Kivy UI 與 FastAPI 伺服器的協調邏輯
- [X] T018 [P] [Found] 實作錯誤處理基礎類別（src/utils/exceptions.py）- 自訂 Exception 類別
- [X] T019 [P] [Found] 建立測試固件（tests/fixtures/）- 模擬設定檔、音效檔、測試資料

**Checkpoint**: 基礎設施完成 - 使用者情境開發可開始（可平行進行）

---

## Phase 3: User Story 1 - 基本時鐘顯示與鬧鐘設定 (Priority: P1) 🎯 MVP

**Goal**: 使用者可透過觸控螢幕查看時間並設定多組鬧鐘

**Independent Test**: 裝置開機後 5 秒內顯示時鐘,可新增 3 組鬧鐘,重啟後設定保留

### Implementation for User Story 1

- [X] T020 [P] [US1] 實作 Kivy 主時鐘畫面（src/ui/screens/clock_screen.py）- 顯示時間、日期、下一個鬧鐘時間
- [X] T021 [P] [US1] 實作時間顯示 Widget（src/ui/widgets/clock_widget.py）- 大字體（≥180pt）、自動更新每秒
- [X] T022 [US1] 實作 Clock.schedule_interval 時間更新邏輯（整合到 clock_screen.py）
- [X] T023 [P] [US1] 實作日夜主題切換邏輯（src/ui/themes/theme_manager.py）- auto/light/dark 模式
- [X] T024 [P] [US1] 實作鬧鐘列表畫面（src/ui/screens/alarm_list_screen.py）- 顯示所有鬧鐘、新增按鈕
- [X] T025 [P] [US1] 實作鬧鐘設定畫面（src/ui/screens/alarm_edit_screen.py）- 時間選擇、重複模式、啟用/停用
- [X] T026 [US1] 實作觸控手勢處理（整合到 alarm_list_screen.py）- 點擊進入編輯、滑動刪除
- [ ] T027 [US1] 實作 Alarm Scheduler 基礎邏輯（src/alarm/scheduler.py）- asyncio 監控鬧鐘時間匹配
- [ ] T028 [US1] 實作鬧鐘 CRUD 服務層（src/alarm/alarm_service.py）- 新增、讀取、更新、刪除鬧鐘
- [ ] T029 [US1] 整合 Config Manager 與 Alarm Service（將鬧鐘儲存至 alarms.json）
- [ ] T030 [US1] 實作鬧鐘觸發邏輯（src/alarm/trigger.py）- 時間到達時觸發事件
- [ ] T031 [US1] 實作 UI 與 Alarm Engine 的事件通訊（使用 asyncio.Event 或 Kivy Clock）
- [ ] T032 [US1] 實作開機啟動畫面（src/ui/screens/splash_screen.py）- 5 秒內完成載入並切換到主時鐘畫面
- [ ] T033 [US1] 整合所有 UI 畫面導航邏輯（src/ui/screens/navigation.py）

**Checkpoint**: User Story 1 完成 - 可獨立測試時鐘顯示與鬧鐘設定功能

---

## Phase 4: User Story 2 - 漸進音量與互動喚醒 (Priority: P1) 🎯 MVP

**Goal**: 鬧鐘響起時音量漸進增加,需完成遊戲才能關閉

**Independent Test**: 鬧鐘響起時音量從 10% 漸進到 100%（60 秒內）,完成遊戲後可停止

### Implementation for User Story 2

- [ ] T034 [P] [US2] 實作 Audio Player 基礎類別（src/audio/player.py）- pygame.mixer 封裝、載入音效檔
- [ ] T035 [P] [US2] 實作 Volume Controller（src/audio/volume_controller.py）- 漸進音量邏輯（10% → 100% in 60 sec）
- [ ] T036 [US2] 實作音量曲線計算（整合到 volume_controller.py）- 線性或 ease-in-out 曲線
- [ ] T037 [P] [US2] 實作淡入淡出效果（src/audio/fade.py）- fadeout 方法封裝
- [ ] T038 [US2] 整合 Audio Player 與 Alarm Trigger（鬧鐘觸發時開始播放音訊並漸進音量）
- [ ] T039 [P] [US2] 實作遊戲基礎類別（src/game/base.py）- 定義遊戲介面（start, check_completion, render）
- [ ] T040 [P] [US2] 實作點擊目標遊戲（src/game/tap_target.py）- 隨機生成 3-5 個目標、點擊順序驗證
- [ ] T041 [P] [US2] 實作拖曳任務遊戲（src/game/drag_task.py）- 形狀拖曳到對應框
- [ ] T042 [P] [US2] （選配）實作數學題遊戲（src/game/math_puzzle.py）- 簡單加減法
- [ ] T043 [US2] 實作鬧鐘響鈴畫面（src/ui/screens/alarm_ring_screen.py）- 顯示遊戲、停止/貪睡按鈕（初始禁用）
- [ ] T044 [US2] 實作遊戲完成檢測邏輯（整合到 alarm_ring_screen.py）- 完成後啟用停止/貪睡按鈕
- [ ] T045 [US2] 實作貪睡功能（src/alarm/snooze.py）- 計算下一次觸發時間（+5 分鐘）
- [ ] T046 [US2] 實作「停止」按鈕邏輯（音量淡出、停止播放、返回主畫面）
- [ ] T047 [US2] 實作「貪睡」按鈕邏輯（更新鬧鐘時間、返回主畫面、顯示貪睡倒數）
- [ ] T048 [US2] 實作「早安」畫面（src/ui/screens/good_morning_screen.py）- 停止鬧鐘後短暫顯示
- [ ] T049 [US2] 整合音訊播放與 UI 回饋（音量變化時更新 UI 進度條或視覺提示）

**Checkpoint**: User Story 2 完成 - 可獨立測試漸進音量與互動遊戲功能

---

## Phase 5: User Story 3 - Web 控制面板 (Priority: P2)

**Goal**: 使用者可透過手機瀏覽器設定鬧鐘並即時同步

**Independent Test**: 手機連線 http://<device-ip>:8080,新增鬧鐘後主螢幕即時更新

### Implementation for User Story 3

- [ ] T050 [P] [US3] 實作 FastAPI 應用程式初始化（src/web/api.py）- 路由定義、CORS 設定
- [ ] T051 [P] [US3] 實作 GET /api/v1/alarms 端點（返回所有鬧鐘列表）
- [ ] T052 [P] [US3] 實作 POST /api/v1/alarms 端點（新增鬧鐘）
- [ ] T053 [P] [US3] 實作 GET /api/v1/alarms/{id} 端點（取得單一鬧鐘）
- [ ] T054 [P] [US3] 實作 PATCH /api/v1/alarms/{id} 端點（更新鬧鐘）
- [ ] T055 [P] [US3] 實作 DELETE /api/v1/alarms/{id} 端點（刪除鬧鐘）
- [ ] T056 [P] [US3] 實作 POST /api/v1/alarms/{id}/toggle 端點（切換啟用/停用）
- [ ] T057 [P] [US3] 實作 GET /api/v1/system/status 端點（返回系統狀態）
- [ ] T058 [P] [US3] 實作 GET /api/v1/system/config 端點（返回系統設定）
- [ ] T059 [P] [US3] 實作 PATCH /api/v1/system/config 端點（更新系統設定）
- [ ] T060 [US3] 實作 WebSocket 連線處理（src/web/websocket.py）- 連線管理、snapshot 推送
- [ ] T061 [US3] 實作 WebSocket 事件推送邏輯（alarm_created, alarm_updated, alarm_deleted）
- [ ] T062 [US3] 整合 Alarm Service 與 WebSocket（鬧鐘變更時推送事件到所有連線客戶端）
- [ ] T063 [P] [US3] 實作 QR Code 生成邏輯（src/utils/qr_generator.py）- 生成本地網址 QR code
- [ ] T064 [US3] 實作 IP 地址取得邏輯（整合到 main.py）- socket.gethostbyname 取得本地 IP
- [ ] T065 [US3] 在主時鐘畫面顯示 QR code 與 IP 地址（更新 src/ui/screens/clock_screen.py）
- [ ] T066 [P] [US3] 建立 Web 前端 HTML 模板（src/web/templates/index.html）- 響應式佈局（Bootstrap 5）
- [ ] T067 [P] [US3] 建立 Web 前端 JavaScript（src/web/static/app.js）- WebSocket 連線、DOM 更新
- [ ] T068 [P] [US3] 建立 Web 前端 CSS 樣式（src/web/static/style.css）- 響應式設計
- [ ] T069 [US3] 實作 Uvicorn 伺服器啟動邏輯（整合到 main.py）- 與 Kivy UI 同時運行
- [ ] T070 [US3] 實作本地網段限制中介軟體（src/web/middleware.py）- 僅允許 192.168.x.x, 10.x.x.x 訪問
- [ ] T071 [US3] （選配）實作 HTTP Basic Auth（src/web/auth.py）- 可選配密碼保護

**Checkpoint**: User Story 3 完成 - 可獨立測試 Web 控制面板功能

---

## Phase 6: User Story 4 - 離線穩定運作與時間同步 (Priority: P2)

**Goal**: 系統可離線運作,連線時自動 NTP 校時

**Independent Test**: 拔除網路線後系統正常運作,重新連線後自動校時

### Implementation for User Story 4

- [ ] T072 [P] [US4] 實作 NTP 時間同步邏輯（src/utils/time_sync.py）- ntplib 封裝、timeout 處理
- [ ] T073 [US4] 實作系統時間 fallback 邏輯（NTP 失敗時使用 datetime.now()）
- [ ] T074 [US4] 實作網路連線狀態檢測（整合到 time_sync.py）- 嘗試連線 NTP 伺服器判斷網路狀態
- [ ] T075 [US4] 實作啟動時 NTP 同步（整合到 main.py）- 啟動時嘗試同步（timeout 3 秒）
- [ ] T076 [US4] 實作定期 NTP 同步（每 24 小時）- 使用 asyncio.create_task 背景任務
- [ ] T077 [US4] 在主時鐘畫面顯示同步狀態（更新 clock_screen.py）- 「已同步」或「時間未同步」提示
- [ ] T078 [US4] 實作 POST /api/v1/system/time/sync 端點（手動觸發 NTP 同步）
- [ ] T079 [US4] 實作離線模式錯誤處理（所有依賴網路的功能應 graceful fallback）
- [ ] T080 [US4] 實作 SyncState 記憶體狀態管理（src/utils/sync_state.py）- 記錄網路狀態、最後同步時間
- [ ] T081 [US4] 實作 WebSocket 推送 NTP 同步完成事件（ntp_sync_completed）

**Checkpoint**: User Story 4 完成 - 可獨立測試離線運作與時間同步功能

---

## Phase 7: User Story 5 - 外部音源自動切換 (Priority: P3)

**Goal**: 自動偵測並切換到外接 AUX/USB 音響

**Independent Test**: 鬧鐘響起時插入 AUX 音源線,聲音立即切換並繼續播放

### Implementation for User Story 5

- [ ] T082 [P] [US5] 實作 Audio Device Manager（src/audio/device_manager.py）- 列舉音訊裝置
- [ ] T083 [US5] 實作 Linux 音訊裝置偵測（pyalsaaudio）- 僅在 Ubuntu 環境執行
- [ ] T084 [US5] 實作 macOS 音訊裝置偵測（使用系統預設）- 依賴 CoreAudio 自動切換
- [ ] T085 [US5] 實作跨平台抽象層（AudioDeviceManager 介面）- 隱藏平台差異
- [ ] T086 [US5] 實作裝置插拔事件監聽（Linux udev 或輪詢）- 偵測 AUX/USB 裝置變化
- [ ] T087 [US5] 實作音訊輸出切換邏輯（整合到 player.py）- 動態切換 pygame.mixer 輸出裝置
- [ ] T088 [US5] 實作裝置切換時音訊不中斷（暫存播放狀態、切換後恢復）
- [ ] T089 [US5] 實作 fallback 機制（外部裝置失效時回到內建喇叭）
- [ ] T090 [US5] 記錄裝置切換事件至 log（整合到 logger.py）
- [ ] T091 [US5] 實作 WebSocket 推送音訊裝置變更事件（audio_device_changed）
- [ ] T092 [US5] 在主時鐘畫面顯示當前音訊裝置（更新 clock_screen.py）- 顯示「內建喇叭」或「USB Audio」

**Checkpoint**: User Story 5 完成 - 可獨立測試外部音源切換功能

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: 跨使用者情境的改進與優化

- [ ] T093 [P] [Polish] 實作音效檔上傳功能（POST /api/v1/audio/files）- multipart/form-data 處理
- [ ] T094 [P] [Polish] 實作音效檔刪除功能（DELETE /api/v1/audio/files/{id}）- 檢查是否為預設音效
- [ ] T095 [P] [Polish] 實作音效預覽功能（POST /api/v1/audio/preview/{id}）- 播放 5 秒預覽
- [ ] T096 [P] [Polish] 實作音效檔元資料掃描（src/utils/audio_metadata.py）- 取得 duration_seconds
- [ ] T097 [P] [Polish] 實作音效檔總容量限制檢查（≤ 100MB）- 上傳前驗證
- [ ] T098 [Polish] 實作記憶體監控與洩漏偵測（整合到 main.py）- 定期記錄記憶體占用
- [ ] T099 [Polish] 實作 CPU 使用率監控（記錄至 log）- psutil 或系統工具
- [ ] T100 [P] [Polish] 優化 UI 觸控反應時間（≤150ms）- 檢查 Kivy 事件處理效能
- [ ] T101 [P] [Polish] 優化開機啟動時間（≤5 秒）- 延遲載入非關鍵模組
- [ ] T102 [Polish] 實作設定檔版本遷移邏輯（src/config/migration.py）- v1.0 → v1.1 範例
- [ ] T103 [P] [Polish] 建立 systemd service 檔案（deployment/alarm-clock.service）- Ubuntu 開機自啟
- [ ] T104 [P] [Polish] 建立部署腳本（deployment/deploy.sh）- PyInstaller 打包與安裝
- [ ] T105 [Polish] 實作 quickstart.md 驗證腳本（scripts/validate_quickstart.sh）- 自動執行快速開始指南步驟
- [ ] T106 [P] [Polish] 程式碼格式化（black src/）
- [ ] T107 [P] [Polish] 程式碼檢查（flake8 src/）
- [ ] T108 [P] [Polish] 型別檢查（mypy src/）
- [ ] T109 [Polish] 更新 README.md（最終版本說明、完整安裝步驟、使用範例）
- [ ] T110 [P] [Polish] 建立 CHANGELOG.md（版本 1.0.0 發布說明）

---

## Dependencies & Execution Order

### Phase Dependencies

```
Phase 1 (Setup)
    ↓
Phase 2 (Foundational) ⚠️ CRITICAL - BLOCKS ALL USER STORIES
    ↓
Phase 3-7 (User Stories) ← 可平行開發（依團隊資源）
    ├── Phase 3: User Story 1 (P1) 🎯 MVP 優先
    ├── Phase 4: User Story 2 (P1) 🎯 MVP 優先
    ├── Phase 5: User Story 3 (P2)
    ├── Phase 6: User Story 4 (P2)
    └── Phase 7: User Story 5 (P3)
    ↓
Phase 8 (Polish) ← 所有使用者情境完成後
```

### User Story Dependencies

- **User Story 1 (P1)**: 無依賴,可在 Foundational 完成後立即開始
- **User Story 2 (P1)**: 依賴 US1 的 Alarm Trigger 機制,但可平行開發音訊與遊戲模組
- **User Story 3 (P2)**: 依賴 US1 的 Alarm Service,可在 US1 完成後開始
- **User Story 4 (P2)**: 可獨立開發,與其他 User Story 無依賴
- **User Story 5 (P3)**: 依賴 US2 的 Audio Player,可在 US2 完成後開始

### Within Each User Story

- 模組化設計允許同一 User Story 內的獨立模組平行開發
- 例如 US2 中,Audio 模組與 Game 模組可平行開發
- 最後整合階段需串接各模組

### Parallel Opportunities

#### Setup Phase
所有 T001-T010 皆可平行執行（不同目錄與檔案）

#### Foundational Phase
- T011, T012, T016, T018, T019 可平行執行
- T014, T015 可平行執行
- T013, T017 依賴 T011-T012 完成

#### User Story 1
- T020, T021, T023, T024, T025 可平行執行（不同檔案）
- T027, T028 可平行執行
- T032, T033 依賴所有其他 US1 任務

#### User Story 2
- T034, T035, T037, T039, T040, T041, T042 可平行執行
- T043-T049 依序執行（整合階段）

#### User Story 3
- T050-T059 (API 端點) 可平行執行
- T066, T067, T068 (前端檔案) 可平行執行
- T060-T062 (WebSocket) 需依序執行
- T063-T065 (QR Code) 可平行執行

#### User Story 4
- T072, T074, T080 可平行執行
- T075-T081 依序執行（整合階段）

#### User Story 5
- T082-T085 可平行執行（跨平台抽象）
- T086-T092 依序執行（整合階段）

#### Polish Phase
- T093-T097 (音效功能) 可平行執行
- T098, T099, T100, T101 (效能優化) 可平行執行
- T103, T104 (部署) 可平行執行
- T106, T107, T108 (程式碼品質) 可平行執行

---

## Parallel Example: User Story 2

同時啟動多個獨立任務:

```bash
# 平行開發 Audio 模組
Task: "實作 Audio Player 基礎類別 src/audio/player.py"
Task: "實作 Volume Controller src/audio/volume_controller.py"
Task: "實作淡入淡出效果 src/audio/fade.py"

# 同時平行開發 Game 模組
Task: "實作遊戲基礎類別 src/game/base.py"
Task: "實作點擊目標遊戲 src/game/tap_target.py"
Task: "實作拖曳任務遊戲 src/game/drag_task.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 + 2)

最小可行產品專注於核心鬧鐘功能:

1. 完成 Phase 1: Setup
2. 完成 Phase 2: Foundational ⚠️ **CRITICAL**
3. 完成 Phase 3: User Story 1（時鐘顯示與鬧鐘設定）
4. 完成 Phase 4: User Story 2（漸進音量與互動喚醒）
5. **STOP and VALIDATE**: 測試 MVP 功能完整性
6. 部署/展示 MVP

### Incremental Delivery

1. Setup + Foundational → 基礎就緒
2. Add User Story 1 → 測試 → 部署（基本鬧鐘可用）
3. Add User Story 2 → 測試 → 部署（互動喚醒完成，MVP 就緒）
4. Add User Story 3 → 測試 → 部署（Web 控制增強）
5. Add User Story 4 → 測試 → 部署（離線可靠性增強）
6. Add User Story 5 → 測試 → 部署（音質體驗增強）
7. Polish → 最終優化與部署

### Parallel Team Strategy

若有多位開發者:

1. 團隊一起完成 Setup + Foundational
2. Foundational 完成後分工:
   - 開發者 A: User Story 1 + 2（MVP 核心）
   - 開發者 B: User Story 3（Web 控制）
   - 開發者 C: User Story 4（時間同步）
3. 各 User Story 獨立完成並測試
4. 整合與 Polish

---

## Notes

- **[P]** 標記的任務可在同一階段內平行執行（不同檔案、無依賴）
- **[Story]** 標記讓任務可追溯到特定使用者情境
- 每個 User Story 應可獨立完成與測試
- 在各 Checkpoint 停下驗證該情境獨立運作
- 避免: 模糊任務、同檔案衝突、跨情境依賴破壞獨立性
- 建議使用 Git feature branch 按 User Story 分支開發

---

## Summary

- **Total Tasks**: 110
- **Setup Tasks**: 10 (T001-T010)
- **Foundational Tasks**: 9 (T011-T019)
- **User Story 1**: 14 (T020-T033)
- **User Story 2**: 16 (T034-T049)
- **User Story 3**: 22 (T050-T071)
- **User Story 4**: 10 (T072-T081)
- **User Story 5**: 11 (T082-T092)
- **Polish**: 18 (T093-T110)

**MVP Scope**: Setup + Foundational + US1 + US2 = **49 tasks**

**Parallel Opportunities**:
- Setup: 10 tasks 可平行
- Foundational: 5 tasks 可平行
- US1: 7 tasks 可平行
- US2: 7 tasks 可平行
- US3: 14 tasks 可平行
- US4: 3 tasks 可平行
- US5: 5 tasks 可平行
- Polish: 13 tasks 可平行

**總計約 64 tasks 可平行執行**（視團隊規模與資源）
