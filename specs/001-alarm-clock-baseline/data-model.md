# Data Model: AlarmClock Embedded Edition

**Date**: 2025-10-07
**Phase**: 1 - Data Structure Design

## Overview

本文件定義所有資料實體的結構、驗證規則與關聯關係。所有資料模型使用 pydantic BaseModel 實作,確保型別安全與驗證。

---

## Core Entities

### 1. Alarm（鬧鐘）

**Purpose**: 代表單一鬧鐘設定

**Fields**:

| 欄位名稱 | 型別 | 必填 | 預設值 | 說明 | 驗證規則 |
|---------|------|------|--------|------|---------|
| id | str | ✅ | UUID | 鬧鐘唯一識別碼 | UUID format |
| time | str | ✅ | - | 鬧鐘時間（HH:MM 24 小時制） | Regex: `^([01]\d|2[0-3]):[0-5]\d$` |
| repeat | str | ✅ | "once" | 重複模式 | Enum: "once", "daily", "weekday", "weekend", "custom" |
| enabled | bool | ✅ | true | 是否啟用 | - |
| sound_path | str | ✅ | "default/bell.mp3" | 音效檔相對路徑 | 檔案必須存在於 data/audio/ |
| game_type | str | ✅ | "tap_target" | 互動遊戲類型 | Enum: "tap_target", "drag_task", "math_puzzle" |
| volume | int | ✅ | 80 | 最終音量（%） | 1-100 |
| label | str | ❌ | "" | 鬧鐘標籤（例如「上班」） | 最大 50 字元 |
| custom_days | List[int] | ❌ | [] | 自訂重複日（0=週日, 1=週一...） | 僅當 repeat="custom" 時必填 |
| snooze_duration | int | ✅ | 5 | 貪睡時長（分鐘） | 1-30 |
| created_at | str | ✅ | ISO datetime | 建立時間 | ISO 8601 format |
| last_triggered | str | ❌ | null | 最後觸發時間 | ISO 8601 format |

**State Transitions**:

```
[Created] → enabled=true → [Active]
[Active] → time reached → [Triggering]
[Triggering] → game completed → [Snoozed] or [Dismissed]
[Snoozed] → wait snooze_duration → [Triggering]
[Dismissed] → repeat calculation → [Active] or [Completed]
```

**Business Rules**:
- `repeat="custom"` 時,`custom_days` 必須包含至少 1 個元素
- `repeat="weekday"` 等同 `custom_days=[1,2,3,4,5]`
- 同一時間可有多個鬧鐘,依建立時間先後觸發
- `sound_path` 若檔案不存在,自動 fallback 到 "default/bell.mp3"

**Example**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "time": "07:00",
  "repeat": "weekday",
  "enabled": true,
  "sound_path": "custom/my_song.mp3",
  "game_type": "tap_target",
  "volume": 90,
  "label": "工作日鬧鐘",
  "custom_days": [],
  "snooze_duration": 5,
  "created_at": "2025-10-07T10:30:00Z",
  "last_triggered": null
}
```

---

### 2. SystemConfig（系統設定）

**Purpose**: 全域系統設定

**Fields**:

| 欄位名稱 | 型別 | 必填 | 預設值 | 說明 | 驗證規則 |
|---------|------|------|--------|------|---------|
| version | str | ✅ | "1.0" | 設定檔版本 | Semantic version |
| theme | str | ✅ | "auto" | 主題模式 | Enum: "light", "dark", "auto" |
| brightness | int | ✅ | 80 | 螢幕亮度（%） | 10-100 |
| default_volume | int | ✅ | 70 | 預設音量（%） | 1-100 |
| ntp_server | str | ✅ | "pool.ntp.org" | NTP 伺服器地址 | Valid hostname/IP |
| ntp_enabled | bool | ✅ | true | 是否啟用 NTP 同步 | - |
| ntp_interval | int | ✅ | 86400 | NTP 同步間隔（秒） | ≥ 3600 (1 hour) |
| web_port | int | ✅ | 8080 | Web 伺服器 port | 1024-65535 |
| web_auth_enabled | bool | ✅ | false | 是否啟用 Web 認證 | - |
| web_password | str | ❌ | null | Web 認證密碼（SHA256 hash） | 若 web_auth_enabled=true 則必填 |
| log_level | str | ✅ | "INFO" | 日誌等級 | Enum: "DEBUG", "INFO", "WARNING", "ERROR" |
| max_concurrent_web_clients | int | ✅ | 5 | 最大同時 Web 連線數 | 1-10 |
| audio_fade_in_duration | int | ✅ | 60 | 音訊淡入時長（秒） | 30-120 |
| audio_start_volume | int | ✅ | 10 | 音訊起始音量（%） | 1-50 |

**Example**:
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

---

### 3. AudioFile（音效檔）

**Purpose**: 音效檔案元資料

**Fields**:

| 欄位名稱 | 型別 | 必填 | 預設值 | 說明 | 驗證規則 |
|---------|------|------|--------|------|---------|
| id | str | ✅ | UUID | 音效檔唯一識別碼 | UUID format |
| filename | str | ✅ | - | 檔案名稱（含副檔名） | - |
| path | str | ✅ | - | 相對路徑（從 data/audio/） | 檔案必須存在 |
| size_bytes | int | ✅ | - | 檔案大小（bytes） | > 0 |
| format | str | ✅ | - | 音訊格式 | Enum: "mp3", "wav", "ogg" |
| duration_seconds | float | ❌ | null | 音訊時長（秒） | ≥ 0 |
| is_default | bool | ✅ | false | 是否為預設內建音效 | - |
| uploaded_at | str | ✅ | ISO datetime | 上傳時間 | ISO 8601 format |

**Business Rules**:
- 預設音效（is_default=true）無法刪除
- 自訂音效總容量限制 ≤ 100MB
- 支援格式: mp3, wav, ogg
- 檔案上傳後自動掃描取得 duration

**Example**:
```json
{
  "id": "audio-001",
  "filename": "morning_bell.mp3",
  "path": "default/morning_bell.mp3",
  "size_bytes": 2457600,
  "format": "mp3",
  "duration_seconds": 120.5,
  "is_default": true,
  "uploaded_at": "2025-10-07T10:00:00Z"
}
```

---

### 4. WakeGame（互動遊戲定義）

**Purpose**: 遊戲類型與關卡設定

**Fields**:

| 欄位名稱 | 型別 | 必填 | 預設值 | 說明 | 驗證規則 |
|---------|------|------|--------|------|---------|
| type | str | ✅ | - | 遊戲類型 | Enum: "tap_target", "drag_task", "math_puzzle" |
| difficulty | str | ✅ | "easy" | 難度 | Enum: "easy", "medium", "hard" |
| config | Dict | ✅ | {} | 遊戲特定設定 | 依遊戲類型驗證 |

**Game-Specific Config**:

**Tap Target**:
```json
{
  "type": "tap_target",
  "difficulty": "easy",
  "config": {
    "target_count": 3,        // 目標數量 (3-5)
    "target_size_dp": 100,    // 目標大小 (80-120 dp)
    "time_limit_seconds": 30  // 時間限制 (可選)
  }
}
```

**Drag Task**:
```json
{
  "type": "drag_task",
  "difficulty": "medium",
  "config": {
    "shape_count": 3,         // 形狀數量 (3-5)
    "shapes": ["circle", "square", "triangle"]
  }
}
```

**Math Puzzle**:
```json
{
  "type": "math_puzzle",
  "difficulty": "easy",
  "config": {
    "operation": "add",       // add, subtract
    "range_min": 1,
    "range_max": 10,
    "options_count": 4
  }
}
```

---

### 5. SyncState（同步狀態）

**Purpose**: 系統即時狀態（非持久化,僅記憶體）

**Fields**:

| 欄位名稱 | 型別 | 說明 |
|---------|------|------|
| network_connected | bool | 網路連線狀態 |
| ntp_last_sync | str | 最後 NTP 同步時間（ISO 8601） |
| ntp_sync_success | bool | 最後 NTP 同步是否成功 |
| current_time | str | 當前系統時間（ISO 8601） |
| next_alarm | Optional[Alarm] | 下一個即將觸發的鬧鐘 |
| alarm_triggering | bool | 是否有鬧鐘正在響 |
| web_clients_count | int | 當前 Web 連線數 |
| audio_device | str | 當前音訊輸出裝置名稱 |
| system_uptime_seconds | int | 系統運行時長（秒） |

**Example**:
```json
{
  "network_connected": true,
  "ntp_last_sync": "2025-10-07T10:00:00Z",
  "ntp_sync_success": true,
  "current_time": "2025-10-07T15:30:45Z",
  "next_alarm": {
    "id": "alarm-001",
    "time": "19:00",
    "label": "晚餐提醒"
  },
  "alarm_triggering": false,
  "web_clients_count": 2,
  "audio_device": "USB Audio Device",
  "system_uptime_seconds": 3600
}
```

---

## Relationships

```
SystemConfig (1)
    └── 全域設定

AudioFile (N)
    └── 被 Alarm 參照 (sound_path)

Alarm (N)
    ├── 參照 AudioFile (sound_path)
    └── 參照 WakeGame (game_type)

WakeGame (遊戲定義,靜態)
    └── 被 Alarm 選擇

SyncState (單例,記憶體)
    └── 即時狀態展示
```

---

## Validation Rules Summary

### Cross-Entity Validation

1. **Alarm.sound_path** 必須對應有效的 AudioFile.path
2. **Alarm.game_type** 必須為支援的遊戲類型之一
3. **SystemConfig.web_password** 若啟用認證則必須為 SHA256 hash
4. **AudioFile** 自訂音效總容量 ≤ 100MB
5. **Alarm** 總數量限制 ≤ 50（避免 UI 過載）

### Data Integrity

- 所有時間欄位使用 ISO 8601 格式（UTC）
- 所有 ID 使用 UUID v4
- 檔案路徑使用相對路徑（從專案根目錄）
- 百分比值皆為整數 1-100

---

## File Storage Structure

```
data/
├── config.json              # SystemConfig 單一實例
├── alarms.json              # List[Alarm] 陣列
├── audio_metadata.json      # List[AudioFile] 陣列
└── audio/
    ├── default/             # 預設音效（is_default=true）
    │   ├── bell.mp3
    │   ├── piano.mp3
    │   └── nature.mp3
    └── custom/              # 使用者上傳（is_default=false）
        └── my_song.mp3
```

---

## Pydantic Model Example

```python
from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime
import uuid

class Alarm(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    time: str = Field(..., regex=r'^([01]\d|2[0-3]):[0-5]\d$')
    repeat: str = Field(..., regex=r'^(once|daily|weekday|weekend|custom)$')
    enabled: bool = True
    sound_path: str = "default/bell.mp3"
    game_type: str = Field(..., regex=r'^(tap_target|drag_task|math_puzzle)$')
    volume: int = Field(default=80, ge=1, le=100)
    label: str = Field(default="", max_length=50)
    custom_days: List[int] = Field(default_factory=list)
    snooze_duration: int = Field(default=5, ge=1, le=30)
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    last_triggered: Optional[str] = None

    @validator('custom_days')
    def validate_custom_days(cls, v, values):
        if values.get('repeat') == 'custom' and len(v) == 0:
            raise ValueError('custom_days must have at least one day when repeat is custom')
        if any(day < 0 or day > 6 for day in v):
            raise ValueError('custom_days must be 0-6 (0=Sunday)')
        return v
```

---

## Migration Strategy

當資料結構變更時:

1. 更新 `SystemConfig.version`（例如 "1.0" → "1.1"）
2. 實作 migration 函式讀取舊版設定檔
3. 轉換資料結構並寫回
4. 記錄 migration log

**Example**:
```python
def migrate_config_v1_to_v1_1(old_config: dict) -> dict:
    new_config = old_config.copy()
    new_config['version'] = '1.1'
    # Add new field with default value
    new_config.setdefault('new_field', 'default_value')
    return new_config
```
