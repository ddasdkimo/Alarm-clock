# Implementation Plan: AlarmClock Embedded Edition

**Branch**: `001-alarm-clock-baseline` | **Date**: 2025-10-07 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-alarm-clock-baseline/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

建立一個全螢幕嵌入式鬧鐘應用程式,可在 Ubuntu 22.04+（7 吋觸控螢幕）與 macOS 13+ 上運行。系統提供基本時鐘顯示、多組鬧鐘設定、漸進音量喚醒機制、互動遊戲驗證、以及透過 Web 面板的遠端控制能力。核心設計遵循 Local First 原則,確保離線環境下完整功能可用,網路僅用於時間校正與遠端設定。

技術方案採用 Python 3.11+ 為主要開發語言,使用 Kivy 框架建構觸控優先的全螢幕 UI,FastAPI + Uvicorn 提供 Web 控制面板,pygame 處理音訊播放與漸進音量控制。所有設定儲存於本地 JSON 檔,支援跨平台一致性測試與部署。

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: Kivy 2.3+ (UI framework), FastAPI 0.104+ (Web API), Uvicorn (ASGI server), pygame 2.5+ (audio), python-sonic (audio processing), ntplib (time sync), qrcode (QR code generation)
**Storage**: Local JSON files (config.json, alarms.json) - no database required
**Testing**: pytest 7.4+ (unit/integration), pytest-asyncio (async tests), pytest-cov (coverage)
**Target Platform**: Ubuntu 22.04 LTS (primary), macOS 13+ (development/testing)
**Project Type**: Single project with embedded web server (UI + Web API in one application)
**Performance Goals**: UI 觸控反應 ≤150ms, 開機至顯示 ≤5 秒, Web API 同步延遲 ≤500ms, 音訊淡入淡出平滑無斷音
**Constraints**: 離線可用（Local First）, CPU 閒置 ≤10%, 記憶體 ≤200MB, 連續運行 30 天無記憶體洩漏
**Scale/Scope**: 單一裝置本地運行, 支援 3-10 組鬧鐘, 2-5 個同時 Web 連線, 音效檔 ≤100MB 總容量

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### ✅ 原則 1: 單一用途、無干擾
- **符合**: 系統僅提供時鐘顯示與鬧鐘功能,不包含通知、廣告或其他服務
- **驗證**: FR-001 至 FR-020 皆圍繞鬧鐘核心功能,無多餘特性

### ✅ 原則 2: Always-On Minimalism
- **符合**: UI 採全螢幕設計,字體 ≥180pt,不依賴滑鼠,無多層選單
- **驗證**: Kivy 框架支援觸控優先,主畫面持續顯示時間

### ✅ 原則 3: 可觸控即操作
- **符合**: FR-018 明確要求全觸控操作,不依賴鍵盤或滑鼠
- **驗證**: 所有互動（設定鬧鐘、完成遊戲、貪睡）皆可透過觸控完成

### ✅ 原則 4: 喚醒而非驚醒
- **符合**: FR-004 要求漸進音量（10% → 100%）,FR-005/FR-006 要求互動遊戲驗證
- **驗證**: 音訊系統支援淡入淡出,遊戲確保使用者清醒

### ✅ 原則 5: 音訊即時可控
- **符合**: FR-011 要求淡入淡出無爆音,FR-012 支援 AUX/USB 音源自動切換
- **驗證**: pygame 音訊系統可實現平滑音量控制與裝置切換

### ✅ 原則 6: Local First, Network Optional
- **符合**: FR-009 要求本地 JSON 儲存,FR-013 要求離線可用,網路僅用於 NTP 與 Web 面板
- **驗證**: 所有核心功能（時鐘、鬧鐘、設定）不依賴網路,User Story 4 驗證離線運作

### ✅ 原則 7: 透明同步
- **符合**: FR-015 要求 Web 面板同步延遲 ≤500ms,FR-016 要求顯示連線狀態
- **驗證**: WebSocket 即時通訊可達成透明同步

### ✅ 原則 8: 穩定啟動
- **符合**: FR-020 / SC-001 要求 5 秒內載入主畫面,異常時顯示提示
- **驗證**: Python 應用快速啟動,Kivy 初始化可達成時間要求

### ✅ 原則 9: 可維護性高
- **符合**: Technical Context 定義清楚模組分層（UI / Alarm Engine / Audio / Web / Config）
- **驗證**: 單一專案結構,模組化設計,pytest 測試框架支援可追蹤性

### ✅ 原則 10: 安全但不繁瑣
- **符合**: FR-017 要求 Web 面板僅限區網訪問,可選配密碼,無外部雲端
- **驗證**: FastAPI 可實現本地伺服器與簡單認證機制

### ✅ 原則 11: Human-Centered Feedback
- **符合**: FR-019 要求所有操作有視覺或聲音回饋
- **驗證**: Kivy UI 支援觸控回饋動畫,音訊系統可提供聲音提示

### ✅ 原則 12: 無聲錯誤
- **符合**: User Story 4 驗證離線運作,Edge Cases 涵蓋斷電、音效檔損毀等容錯場景
- **驗證**: 系統設計包含降級處理,核心功能不因周邊故障而失效

### ✅ 原則 13: 一致性與可重現
- **符合**: Target Platform 包含 Ubuntu 與 macOS,Python 跨平台一致性佳
- **驗證**: 相同設定在不同平台應有相同行為,pytest 可在兩平台執行相同測試

### ✅ 原則 14: 永續運作
- **符合**: SC-006 要求 30 天無崩潰與記憶體洩漏,Constraints 明確 CPU ≤10%, 記憶體 ≤200MB
- **驗證**: Python asyncio 事件循環可實現長期穩定,需實作記憶體監控測試

### ✅ 原則 15: Spec-Driven Process Discipline
- **符合**: 本計畫遵循 spec.md → plan.md → research.md → tasks.md 流程
- **驗證**: 所有功能變更需更新 spec 文件,透過 Constitution Check 驗證合規性

### 結論（初次檢查）

**所有 15 項憲章原則皆符合** ✅

無違規項目需在 Complexity Tracking 中說明。設計方案與憲章完全對齊,可進入 Phase 0 研究階段。

---

## Constitution Check (Phase 1 完成後重新評估)

*Date: 2025-10-07*

### 重新驗證關鍵原則

#### ✅ 原則 6: Local First, Network Optional
**驗證**:
- data-model.md 定義所有資料儲存於本地 JSON 檔（config.json, alarms.json）
- API 合約中所有端點皆可離線運作（除 NTP 同步外）
- SystemStatus 模型包含 network_connected 欄位,支援離線狀態提示
- **結論**: 完全符合

#### ✅ 原則 9: 可維護性高（Modular Observable）
**驗證**:
- plan.md 定義清楚的 5 層模組架構（UI / Alarm / Audio / Web / Config）
- data-model.md 使用 pydantic 確保型別安全與驗證
- research.md 選擇 Python logging 實現可追蹤性
- contracts/ 提供完整 API 與 WebSocket 規格
- **結論**: 完全符合

#### ✅ 原則 11: Human-Centered Feedback
**驗證**:
- API spec 包含 `/audio/preview/{file_id}` 端點（音效預覽回饋）
- WebSocket spec 定義所有變更事件的即時推送（視覺回饋）
- data-model.md 的 WakeGame 包含觸控回饋機制
- **結論**: 完全符合

#### ✅ 原則 14: 永續運作
**驗證**:
- research.md 選擇 Python asyncio 事件循環（記憶體穩定）
- SystemConfig 包含 log_level 與記憶體監控設定
- WebSocket spec 限制最大連線數（避免資源耗盡）
- AudioFile 模型限制總容量 ≤ 100MB（避免儲存空間耗盡）
- **結論**: 完全符合

### Phase 1 最終結論

**所有 15 項憲章原則經 Phase 1 設計後仍完全符合** ✅

Phase 0 與 Phase 1 產出的文件（research.md, data-model.md, contracts/）皆遵循憲章原則,無新增違規項目。設計方案可進入實作階段（執行 `/speckit.tasks` 生成任務列表）。

## Project Structure

### Documentation (this feature)

```
specs/001-alarm-clock-baseline/
├── plan.md              # This file (/speckit.plan command output)
├── spec.md              # Feature specification (user scenarios & requirements)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```
src/
├── ui/                      # UI Layer (Kivy 全螢幕介面)
│   ├── screens/             # 各畫面（主時鐘、鬧鐘設定、遊戲）
│   ├── widgets/             # 自訂 UI 元件（按鈕、時間顯示）
│   └── themes/              # 日夜主題樣式
├── alarm/                   # Alarm Engine Layer
│   ├── scheduler.py         # 鬧鐘排程引擎
│   ├── trigger.py           # 鬧鐘觸發邏輯
│   └── snooze.py            # 貪睡功能
├── audio/                   # Audio Layer
│   ├── player.py            # 音訊播放器（pygame 封裝）
│   ├── volume_controller.py # 漸進音量控制
│   ├── device_manager.py    # AUX/USB 裝置偵測與切換
│   └── fade.py              # 淡入淡出效果
├── game/                    # Game Engine Layer
│   ├── base.py              # 遊戲基礎類別
│   ├── tap_target.py        # 點擊目標遊戲
│   ├── drag_task.py         # 拖曳任務遊戲
│   └── math_puzzle.py       # 數學題遊戲（備選）
├── web/                     # Web Layer
│   ├── api.py               # FastAPI 路由定義
│   ├── websocket.py         # WebSocket 即時同步
│   ├── static/              # Web 前端靜態檔案
│   └── templates/           # HTML 模板
├── config/                  # Config Layer
│   ├── manager.py           # 設定檔讀寫
│   ├── models.py            # 設定資料模型（Alarm, Config）
│   └── validator.py         # 設定驗證邏輯
├── utils/                   # 共用工具
│   ├── time_sync.py         # NTP 時間同步
│   ├── qr_generator.py      # QR code 生成
│   └── logger.py            # 日誌系統
└── main.py                  # 應用程式進入點

tests/
├── contract/                # 合約測試（API 端點）
├── integration/             # 整合測試（跨模組互動）
├── unit/                    # 單元測試（各模組獨立）
│   ├── test_alarm/
│   ├── test_audio/
│   ├── test_game/
│   └── test_config/
└── fixtures/                # 測試固件（模擬資料、音效檔）

data/                        # 執行時資料目錄
├── config.json              # 系統設定檔
├── alarms.json              # 鬧鐘列表
├── audio/                   # 音效檔儲存
│   ├── default/             # 預設內建音效
│   └── custom/              # 使用者上傳音效
└── logs/                    # 日誌檔案

assets/                      # 靜態資源
├── fonts/                   # 字型檔（大字體時鐘顯示）
├── icons/                   # UI 圖示
└── sounds/                  # 預設音效素材
```

**Structure Decision**: 採用單一專案結構（Option 1），因為：
1. UI 與 Web Server 在同一 Python 程序中運行（嵌入式設計）
2. 所有模組遵循憲章定義的 5 層架構（UI / Alarm Engine / Audio / Web / Config）
3. 符合 Local First 原則,無需前後端分離部署
4. 便於跨平台打包（Ubuntu 與 macOS 使用相同程式碼）

## Complexity Tracking

*Fill ONLY if Constitution Check has violations that must be justified*

無違規項目需說明。所有設計決策符合憲章原則。
