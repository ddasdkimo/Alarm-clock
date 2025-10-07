"""
自訂 Exception 類別

定義應用程式特定的錯誤類型,便於錯誤追蹤與處理。
符合憲章原則 12 (Fail-Soft Philosophy)。
"""


# ============================================================================
# Base Exception
# ============================================================================


class AlarmClockError(Exception):
    """所有鬧鐘應用程式錯誤的基礎類別"""

    def __init__(self, message: str, code: str = "UNKNOWN_ERROR"):
        """
        初始化錯誤

        Args:
            message: 錯誤訊息
            code: 錯誤代碼 (用於前端顯示或日誌分類)
        """
        self.message = message
        self.code = code
        super().__init__(self.message)

    def __str__(self):
        return f"[{self.code}] {self.message}"


# ============================================================================
# Config Errors
# ============================================================================


class ConfigError(AlarmClockError):
    """設定檔相關錯誤"""

    def __init__(self, message: str):
        super().__init__(message, code="CONFIG_ERROR")


class ConfigFileNotFoundError(ConfigError):
    """設定檔不存在"""

    def __init__(self, file_path: str):
        super().__init__(f"設定檔不存在: {file_path}")
        self.code = "CONFIG_FILE_NOT_FOUND"


class ConfigValidationError(ConfigError):
    """設定檔驗證失敗"""

    def __init__(self, message: str):
        super().__init__(f"設定檔驗證失敗: {message}")
        self.code = "CONFIG_VALIDATION_ERROR"


class ConfigSaveError(ConfigError):
    """設定檔儲存失敗"""

    def __init__(self, message: str):
        super().__init__(f"設定檔儲存失敗: {message}")
        self.code = "CONFIG_SAVE_ERROR"


# ============================================================================
# Alarm Errors
# ============================================================================


class AlarmError(AlarmClockError):
    """鬧鐘相關錯誤"""

    def __init__(self, message: str):
        super().__init__(message, code="ALARM_ERROR")


class AlarmNotFoundError(AlarmError):
    """鬧鐘不存在"""

    def __init__(self, alarm_id: str):
        super().__init__(f"鬧鐘不存在: {alarm_id}")
        self.code = "ALARM_NOT_FOUND"


class AlarmValidationError(AlarmError):
    """鬧鐘資料驗證失敗"""

    def __init__(self, message: str):
        super().__init__(f"鬧鐘資料驗證失敗: {message}")
        self.code = "ALARM_VALIDATION_ERROR"


class AlarmScheduleError(AlarmError):
    """鬧鐘排程失敗"""

    def __init__(self, message: str):
        super().__init__(f"鬧鐘排程失敗: {message}")
        self.code = "ALARM_SCHEDULE_ERROR"


class AlarmTriggerError(AlarmError):
    """鬧鐘觸發失敗"""

    def __init__(self, alarm_id: str, reason: str):
        super().__init__(f"鬧鐘 {alarm_id} 觸發失敗: {reason}")
        self.code = "ALARM_TRIGGER_ERROR"


# ============================================================================
# Audio Errors
# ============================================================================


class AudioError(AlarmClockError):
    """音訊相關錯誤"""

    def __init__(self, message: str):
        super().__init__(message, code="AUDIO_ERROR")


class AudioFileNotFoundError(AudioError):
    """音效檔不存在"""

    def __init__(self, file_path: str):
        super().__init__(f"音效檔不存在: {file_path}")
        self.code = "AUDIO_FILE_NOT_FOUND"


class AudioPlaybackError(AudioError):
    """音訊播放失敗"""

    def __init__(self, reason: str):
        super().__init__(f"音訊播放失敗: {reason}")
        self.code = "AUDIO_PLAYBACK_ERROR"


class AudioDeviceError(AudioError):
    """音訊裝置錯誤"""

    def __init__(self, message: str):
        super().__init__(f"音訊裝置錯誤: {message}")
        self.code = "AUDIO_DEVICE_ERROR"


class AudioFormatError(AudioError):
    """音訊格式不支援"""

    def __init__(self, format_name: str):
        super().__init__(f"音訊格式不支援: {format_name}")
        self.code = "AUDIO_FORMAT_ERROR"


# ============================================================================
# Web Errors
# ============================================================================


class WebError(AlarmClockError):
    """Web 伺服器相關錯誤"""

    def __init__(self, message: str):
        super().__init__(message, code="WEB_ERROR")


class WebAuthenticationError(WebError):
    """Web 認證失敗"""

    def __init__(self):
        super().__init__("Web 面板認證失敗")
        self.code = "WEB_AUTH_FAILED"


class WebSocketConnectionLimitError(WebError):
    """WebSocket 連線數超過限制"""

    def __init__(self, max_connections: int):
        super().__init__(f"WebSocket 連線數已達上限 ({max_connections})")
        self.code = "WEBSOCKET_LIMIT_EXCEEDED"


class WebPortInUseError(WebError):
    """Web 伺服器 port 已被佔用"""

    def __init__(self, port: int):
        super().__init__(f"Port {port} 已被佔用")
        self.code = "WEB_PORT_IN_USE"


# ============================================================================
# NTP Errors
# ============================================================================


class NTPError(AlarmClockError):
    """NTP 時間同步錯誤"""

    def __init__(self, message: str):
        super().__init__(message, code="NTP_ERROR")


class NTPSyncTimeoutError(NTPError):
    """NTP 同步逾時"""

    def __init__(self, server: str):
        super().__init__(f"NTP 同步逾時: {server}")
        self.code = "NTP_SYNC_TIMEOUT"


class NTPServerUnreachableError(NTPError):
    """NTP 伺服器無法連線"""

    def __init__(self, server: str):
        super().__init__(f"NTP 伺服器無法連線: {server}")
        self.code = "NTP_SERVER_UNREACHABLE"


# ============================================================================
# UI Errors
# ============================================================================


class UIError(AlarmClockError):
    """UI 相關錯誤"""

    def __init__(self, message: str):
        super().__init__(message, code="UI_ERROR")


class UIInitializationError(UIError):
    """UI 初始化失敗"""

    def __init__(self, reason: str):
        super().__init__(f"UI 初始化失敗: {reason}")
        self.code = "UI_INIT_FAILED"


class UIRenderError(UIError):
    """UI 渲染錯誤"""

    def __init__(self, component: str, reason: str):
        super().__init__(f"UI 元件 {component} 渲染失敗: {reason}")
        self.code = "UI_RENDER_ERROR"


# ============================================================================
# Game Errors
# ============================================================================


class GameError(AlarmClockError):
    """喚醒遊戲相關錯誤"""

    def __init__(self, message: str):
        super().__init__(message, code="GAME_ERROR")


class GameNotFoundError(GameError):
    """遊戲類型不存在"""

    def __init__(self, game_type: str):
        super().__init__(f"遊戲類型不存在: {game_type}")
        self.code = "GAME_NOT_FOUND"


class GameInitializationError(GameError):
    """遊戲初始化失敗"""

    def __init__(self, game_type: str, reason: str):
        super().__init__(f"遊戲 {game_type} 初始化失敗: {reason}")
        self.code = "GAME_INIT_FAILED"


# ============================================================================
# System Errors
# ============================================================================


class SystemError(AlarmClockError):
    """系統相關錯誤"""

    def __init__(self, message: str):
        super().__init__(message, code="SYSTEM_ERROR")


class SystemInitializationError(SystemError):
    """系統初始化失敗"""

    def __init__(self, reason: str):
        super().__init__(f"系統初始化失敗: {reason}")
        self.code = "SYSTEM_INIT_FAILED"


class SystemShutdownError(SystemError):
    """系統關閉失敗"""

    def __init__(self, reason: str):
        super().__init__(f"系統關閉失敗: {reason}")
        self.code = "SYSTEM_SHUTDOWN_FAILED"


class ResourceExhaustedError(SystemError):
    """系統資源耗盡"""

    def __init__(self, resource: str):
        super().__init__(f"系統資源耗盡: {resource}")
        self.code = "RESOURCE_EXHAUSTED"


# ============================================================================
# 錯誤處理裝飾器
# ============================================================================


def handle_errors(fallback_value=None, log_error: bool = True):
    """
    裝飾器: 捕捉錯誤並返回備用值 (Fail-Soft)

    Args:
        fallback_value: 發生錯誤時返回的備用值
        log_error: 是否記錄錯誤日誌

    Example:
        @handle_errors(fallback_value=[])
        def get_alarms():
            # 可能會出錯的程式碼
            return load_alarms()
    """
    def decorator(func):
        import functools

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if log_error:
                    from src.utils.logger import get_logger
                    logger = get_logger(func.__module__)
                    logger.error(
                        f"函式 {func.__name__} 執行失敗,返回備用值: {e}",
                        exc_info=True
                    )
                return fallback_value

        return wrapper
    return decorator


def retry_on_error(max_retries: int = 3, delay: float = 1.0, exceptions=(Exception,)):
    """
    裝飾器: 錯誤時自動重試

    Args:
        max_retries: 最大重試次數
        delay: 重試間隔 (秒)
        exceptions: 要捕捉的例外類型

    Example:
        @retry_on_error(max_retries=3, delay=2.0)
        def sync_ntp():
            # 可能會網路中斷的操作
            return fetch_ntp_time()
    """
    def decorator(func):
        import functools
        import time

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None

            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        time.sleep(delay)

            # 所有重試都失敗
            if last_exception:
                raise last_exception

        return wrapper
    return decorator
