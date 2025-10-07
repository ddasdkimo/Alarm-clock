"""
Pydantic 資料模型

定義所有核心資料結構,確保型別安全與驗證。
符合 specs/001-alarm-clock-baseline/data-model.md 規格。
"""

from datetime import datetime, time
from enum import Enum
from typing import Optional, List
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator, model_validator


# ============================================================================
# Enums
# ============================================================================


class RepeatMode(str, Enum):
    """鬧鐘重複模式"""
    ONCE = "once"  # 單次
    DAILY = "daily"  # 每日
    WEEKDAY = "weekday"  # 工作日 (週一至週五)
    WEEKEND = "weekend"  # 週末 (週六、週日)
    CUSTOM = "custom"  # 自訂 (指定星期幾)


class ThemeMode(str, Enum):
    """主題模式"""
    AUTO = "auto"  # 自動切換 (依時間)
    LIGHT = "light"  # 日間模式
    DARK = "dark"  # 夜間模式


class GameType(str, Enum):
    """喚醒遊戲類型"""
    TAP_TARGET = "tap_target"  # 點擊目標
    DRAG_TASK = "drag_task"  # 拖曳任務
    MATH_PUZZLE = "math_puzzle"  # 數學題 (備選)


class GameDifficulty(str, Enum):
    """遊戲難度"""
    EASY = "easy"  # 簡單 (3 個目標)
    MEDIUM = "medium"  # 中等 (5 個目標)
    HARD = "hard"  # 困難 (7 個目標)


class AudioFormat(str, Enum):
    """音訊格式"""
    MP3 = "mp3"
    WAV = "wav"
    OGG = "ogg"


# ============================================================================
# WakeGame Model
# ============================================================================


class WakeGame(BaseModel):
    """喚醒遊戲設定"""
    type: GameType = Field(default=GameType.TAP_TARGET, description="遊戲類型")
    difficulty: GameDifficulty = Field(default=GameDifficulty.MEDIUM, description="遊戲難度")
    config: dict = Field(default_factory=dict, description="遊戲特定設定")

    model_config = {"use_enum_values": True}


# ============================================================================
# Alarm Model
# ============================================================================


class Alarm(BaseModel):
    """鬧鐘資料模型"""
    id: str = Field(default_factory=lambda: str(uuid4()), description="鬧鐘唯一識別碼")
    time: str = Field(..., description="鬧鐘時間 (HH:MM 24 小時制)")
    repeat: RepeatMode = Field(default=RepeatMode.ONCE, description="重複模式")
    enabled: bool = Field(default=True, description="是否啟用")
    label: str = Field(default="鬧鐘", max_length=50, description="鬧鐘標籤")
    sound_path: str = Field(default="default/bell.mp3", description="音效檔路徑 (相對於 data/audio/)")
    volume: int = Field(default=70, ge=0, le=100, description="最終音量 (0-100)")
    game: WakeGame = Field(default_factory=WakeGame, description="喚醒遊戲設定")
    custom_days: Optional[List[int]] = Field(
        default=None,
        description="自訂重複日期 (0=週一, 6=週日), 僅在 repeat=custom 時有效"
    )
    snooze_duration: int = Field(default=5, ge=1, le=30, description="貪睡延遲分鐘數")
    created_at: datetime = Field(default_factory=datetime.now, description="建立時間")
    updated_at: datetime = Field(default_factory=datetime.now, description="最後更新時間")

    model_config = {"use_enum_values": True}

    @field_validator("time")
    @classmethod
    def validate_time_format(cls, v: str) -> str:
        """驗證時間格式為 HH:MM"""
        try:
            hour, minute = map(int, v.split(":"))
            if not (0 <= hour < 24 and 0 <= minute < 60):
                raise ValueError
            return f"{hour:02d}:{minute:02d}"
        except (ValueError, AttributeError):
            raise ValueError("時間格式必須為 HH:MM (24 小時制)")

    @model_validator(mode="after")
    def validate_custom_days(self):
        """驗證自訂日期設定"""
        if self.repeat == RepeatMode.CUSTOM:
            if not self.custom_days or len(self.custom_days) == 0:
                raise ValueError("repeat=custom 時必須指定 custom_days")
            if not all(0 <= day <= 6 for day in self.custom_days):
                raise ValueError("custom_days 必須在 0-6 之間 (0=週一, 6=週日)")
        return self


# ============================================================================
# SystemConfig Model
# ============================================================================


class SystemConfig(BaseModel):
    """系統設定"""
    version: str = Field(default="1.0", description="設定檔版本")
    theme: ThemeMode = Field(default=ThemeMode.AUTO, description="主題模式")
    brightness: int = Field(default=80, ge=0, le=100, description="螢幕亮度 (0-100)")
    default_volume: int = Field(default=70, ge=0, le=100, description="預設音量 (0-100)")

    # NTP 設定
    ntp_enabled: bool = Field(default=True, description="是否啟用 NTP 時間同步")
    ntp_server: str = Field(default="pool.ntp.org", description="NTP 伺服器位址")
    ntp_interval: int = Field(default=86400, ge=3600, description="NTP 同步間隔 (秒)")

    # Web 伺服器設定
    web_port: int = Field(default=8080, ge=1024, le=65535, description="Web 伺服器 port")
    web_auth_enabled: bool = Field(default=False, description="是否啟用 Web 認證")
    web_password: Optional[str] = Field(default=None, description="Web 面板密碼 (bcrypt hash)")
    max_concurrent_web_clients: int = Field(default=5, ge=1, le=10, description="最大同時 WebSocket 連線數")

    # 音訊設定
    audio_fade_in_duration: int = Field(default=60, ge=10, le=300, description="音訊淡入時長 (秒)")
    audio_start_volume: int = Field(default=10, ge=0, le=50, description="音訊起始音量 (%)")

    # 日誌設定
    log_level: str = Field(default="INFO", description="日誌等級 (DEBUG/INFO/WARNING/ERROR)")
    log_max_size_mb: int = Field(default=10, ge=1, le=100, description="單一日誌檔最大 MB")
    log_backup_count: int = Field(default=3, ge=1, le=10, description="日誌備份檔數量")

    model_config = {"use_enum_values": True}

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """驗證日誌等級"""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"log_level 必須為 {valid_levels} 之一")
        return v.upper()


# ============================================================================
# AudioFile Model
# ============================================================================


class AudioFile(BaseModel):
    """音效檔資料模型"""
    id: str = Field(default_factory=lambda: str(uuid4()), description="音效檔唯一識別碼")
    filename: str = Field(..., description="檔案名稱 (含副檔名)")
    path: str = Field(..., description="相對路徑 (相對於 data/audio/)")
    size: int = Field(..., ge=0, description="檔案大小 (bytes)")
    format: AudioFormat = Field(..., description="音訊格式")
    duration: float = Field(..., ge=0, description="音訊時長 (秒)")
    is_default: bool = Field(default=False, description="是否為預設內建音效")
    created_at: datetime = Field(default_factory=datetime.now, description="建立時間")

    model_config = {"use_enum_values": True}

    @field_validator("filename")
    @classmethod
    def validate_filename(cls, v: str) -> str:
        """驗證檔案名稱"""
        if not v or ".." in v or "/" in v or "\\" in v:
            raise ValueError("檔案名稱不合法")
        return v

    @field_validator("size")
    @classmethod
    def validate_size(cls, v: int) -> int:
        """驗證檔案大小不超過 50MB"""
        max_size = 50 * 1024 * 1024  # 50MB
        if v > max_size:
            raise ValueError(f"音效檔大小不可超過 50MB (當前: {v / 1024 / 1024:.2f}MB)")
        return v


# ============================================================================
# SyncState Model
# ============================================================================


class NextAlarm(BaseModel):
    """下一個鬧鐘資訊"""
    id: str = Field(..., description="鬧鐘 ID")
    time: str = Field(..., description="觸發時間 (HH:MM)")
    label: str = Field(..., description="鬧鐘標籤")
    trigger_datetime: datetime = Field(..., description="完整觸發時間 (含日期)")


class SystemStatus(BaseModel):
    """系統狀態 (用於 WebSocket 同步與 API 回應)"""
    current_time: datetime = Field(default_factory=datetime.now, description="當前時間")
    network_connected: bool = Field(default=False, description="網路連線狀態")
    ntp_last_sync: Optional[datetime] = Field(default=None, description="最後 NTP 同步時間")
    next_alarm: Optional[NextAlarm] = Field(default=None, description="下一個鬧鐘")
    alarm_triggering: bool = Field(default=False, description="是否有鬧鐘正在響")
    audio_device: str = Field(default="Built-in Audio", description="當前音訊裝置")
    memory_usage_mb: float = Field(default=0.0, ge=0, description="記憶體使用量 (MB)")
    uptime_seconds: int = Field(default=0, ge=0, description="運行時間 (秒)")


# ============================================================================
# WebSocket Message Models
# ============================================================================


class WebSocketMessage(BaseModel):
    """WebSocket 訊息基礎結構"""
    type: str = Field(..., description="訊息類型")
    timestamp: datetime = Field(default_factory=datetime.now, description="時間戳記")
    data: dict = Field(..., description="訊息內容")


# ============================================================================
# API Request/Response Models
# ============================================================================


class AlarmCreateRequest(BaseModel):
    """建立鬧鐘請求"""
    time: str
    repeat: RepeatMode = RepeatMode.ONCE
    label: str = "鬧鐘"
    enabled: bool = True
    sound_path: str = "default/bell.mp3"
    volume: int = 70
    game: Optional[WakeGame] = None
    custom_days: Optional[List[int]] = None
    snooze_duration: int = 5


class AlarmUpdateRequest(BaseModel):
    """更新鬧鐘請求 (所有欄位皆可選)"""
    time: Optional[str] = None
    repeat: Optional[RepeatMode] = None
    label: Optional[str] = None
    enabled: Optional[bool] = None
    sound_path: Optional[str] = None
    volume: Optional[int] = None
    game: Optional[WakeGame] = None
    custom_days: Optional[List[int]] = None
    snooze_duration: Optional[int] = None


class AlarmListResponse(BaseModel):
    """鬧鐘列表回應"""
    alarms: List[Alarm]
    total: int


class SystemStatusResponse(BaseModel):
    """系統狀態回應"""
    status: SystemStatus
    config: SystemConfig


# ============================================================================
# Config File Models
# ============================================================================


class ConfigFile(BaseModel):
    """config.json 檔案結構"""
    config: SystemConfig


class AlarmsFile(BaseModel):
    """alarms.json 檔案結構"""
    alarms: List[Alarm] = Field(default_factory=list)
