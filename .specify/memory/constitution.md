<!--
Sync Impact Report
==================
Version change: [none] → 1.0.0
Modified principles: N/A (initial constitution)
Added sections:
  - 15 Core Principles
  - Development Workflow
  - Governance
Removed sections: N/A
Templates requiring updates:
  ✅ .specify/templates/plan-template.md (verified - Constitution Check section compatible)
  ✅ .specify/templates/spec-template.md (verified - user scenarios align with principles)
  ✅ .specify/templates/tasks-template.md (verified - modular task structure supports principles)
Follow-up TODOs: None
-->

# Alarm Clock 專案憲章

## 核心原則

### 1. 單一用途、無干擾（Single Purpose, Zero Distraction）

應用程式的唯一功能 MUST 是「顯示時間並在設定時間喚醒使用者」。系統 MUST NOT 內嵌通知、廣告、或背景多餘服務。

**理由**: 嵌入式設備必須長期穩定運行；每一項非必要功能都可能導致性能波動或干擾使用者體驗。

### 2. Always-On Minimalism（長開與簡潔）

UI MUST 永遠保持在可用狀態。字體、按鈕、動畫都 MUST 簡潔且耐看。系統 MUST NOT 依賴滑鼠、MUST NOT 需要多層選單。

**理由**: 7 吋螢幕距離近、用途單純；設計要能 24 小時亮屏或低亮度顯示而不疲勞。

### 3. 可觸控即操作（Touch First）

所有互動 MUST 可由觸控完成（點擊、滑動、拖曳）。系統 MUST NOT 要求鍵盤或滑鼠。

**理由**: 設備將安裝在床頭或牆面，使用者多在半清醒或站立狀態下操作。

### 4. 喚醒而非驚醒（Gentle but Firm Wake-Up）

鬧鐘 MUST 採用漸進音量曲線與簡單互動遊戲。聲音與畫面 MUST 從「柔和 → 強烈」遞進，確保醒來過程自然。

**理由**: 避免傳統鬧鐘造成驚嚇或被立即關閉；互動式操作能確保使用者真正清醒。

### 5. 音訊即時可控（Audio First-Class Citizen）

所有音量變化 MUST 平滑、無爆音。系統 MUST 支援外接 AUX / USB 音響。

**理由**: 音訊是主要互動介面；音質與響應比任何視覺細節更影響體驗。

### 6. Local First, Network Optional（以本地為主、網路為輔）

系統所有核心功能（時間顯示、鬧鐘響起、設定儲存）MUST 能在離線狀態運作。網路 SHOULD 僅用於時間校正、Web 控制面板、或更新。

**理由**: 嵌入式環境可能長期無網；本地可靠性優先。

### 7. 透明同步（Transparent Control）

手機 Web 控制面板的所有操作 MUST 即時反映到主螢幕。系統 MUST 能從主螢幕顯示目前連線狀態。

**理由**: 使用者應清楚知道裝置是否連線、設定是否儲存成功。

### 8. 穩定啟動（Deterministic Boot）

系統開機 5 秒內 MUST 載入主畫面。任何異常都 MUST 在螢幕上以可理解方式提示（例如「時間未同步」）。

**理由**: 嵌入式設備多採自動上電啟動,使用者期待即開即用。

### 9. 可維護性高（Maintainable, Modular, Observable）

程式模組 MUST 分層清楚（UI / Alarm Engine / Audio / Web / Config）。Log MUST 可追蹤、錯誤 MUST 可復現。

**理由**: 此類裝置常需遠端維護；模組化結構有助快速修復或 OTA 更新。

### 10. 安全但不繁瑣（Secure Simplicity）

Web 面板 MUST 預設僅限本地區網訪問。系統 MAY 提供啟用 PIN 或密碼選項。系統 MUST NOT 使用外部雲端帳號。

**理由**: 使用者信任是核心；無外部依賴即等於無資料外洩風險。

### 11. Human-Centered Feedback（人性化回饋）

所有操作（點擊、完成遊戲、音量變化）MUST 有視覺或聲音回饋。

**理由**: 確保使用者在半清醒或距離較遠時,也能感受到系統正在回應。

### 12. 無聲錯誤（Fail-Soft Philosophy）

即使網路、音源或感測器故障,主時鐘 MUST 正常顯示時間與基礎鬧鐘功能。降級模式 SHOULD 顯示「有限功能模式」提示。

**理由**: 任何錯誤都不應使鬧鐘失效。

### 13. 一致性與可重現（Reproducibility & Determinism）

同樣設定在不同平台（macOS 開發機 / Ubuntu 裝置）MUST 得到相同行為。

**理由**: 保證測試可在開發環境完成、避免部署後出現行為差異。

### 14. 永續運作（24/7 Reliability）

系統設計 MUST 能連續運作數月不需重啟。記憶體占用 MUST 穩定、MUST NOT 有逐漸遞增現象。

**理由**: 嵌入式裝置多為無人管理環境,需確保長期穩定。

### 15. Spec-Driven Process Discipline（規格導向開發紀律）

所有功能、UI、API、音量邏輯變更都 MUST 透過 spec 文件更新後再實作。開發過程 MUST 遵守「spec → tasks → build → review」流程。

**理由**: 確保專案長期維護時,任何新功能都能追溯其設計初衷與理由。

## 開發工作流程

### 模組架構要求

所有新功能實作 MUST 遵循以下模組分層：

- **UI 層**: 僅負責顯示與使用者互動,不含業務邏輯
- **Alarm Engine 層**: 鬧鐘邏輯、時間計算、觸發機制
- **Audio 層**: 音訊播放、音量控制、漸進曲線
- **Web 層**: HTTP 伺服器、WebSocket 同步、API 端點
- **Config 層**: 設定檔讀寫、狀態持久化

### 測試要求

- 所有核心功能 MUST 有離線運作測試
- 音訊系統 MUST 有平滑度與爆音檢測測試
- 啟動流程 MUST 有 5 秒內載入驗證測試
- 長期穩定性 MUST 有記憶體洩漏監控測試

### 程式碼審查檢查點

所有 PR MUST 驗證：

1. 是否符合單一用途原則（無多餘功能）
2. 是否支援全觸控操作
3. 是否可離線運作
4. 是否有適當的錯誤降級處理
5. 是否有可追蹤的 log
6. 是否符合 spec 文件描述

## 治理規範

### 憲章修訂程序

憲章修訂 MUST 遵循以下流程：

1. 提出修訂提案（說明原因與影響範圍）
2. 審查現有功能是否受影響
3. 更新相關 spec 文件與 template
4. 記錄版本變更與同步影響報告
5. 更新 LAST_AMENDED_DATE

### 版本控制規範

憲章版本號遵循語義化版本控制：

- **MAJOR**: 移除或重新定義核心原則（向後不相容）
- **MINOR**: 新增原則或大幅擴展指導方針
- **PATCH**: 文字修正、澄清說明、非語義調整

### 合規性檢查

所有設計文件（spec.md、plan.md、tasks.md）MUST 在「Constitution Check」區段中驗證是否符合本憲章原則。任何違反原則的決策 MUST 在「Complexity Tracking」中提供充分理由。

### 原則衝突處理

當多個原則產生衝突時,優先順序如下：

1. 原則 6（Local First）- 離線可用性最優先
2. 原則 14（24/7 Reliability）- 穩定性次之
3. 原則 3（Touch First）- 可用性第三
4. 其他原則依情境權衡

**版本**: 1.0.0 | **批准日期**: 2025-10-07 | **最後修訂**: 2025-10-07
