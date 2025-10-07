"""
設定檔測試固件

提供各種測試場景的模擬設定資料。
"""

import pytest
from datetime import datetime
from src.config.models import (
    Alarm,
    SystemConfig,
    AudioFile,
    WakeGame,
    RepeatMode,
    ThemeMode,
    GameType,
    GameDifficulty,
    AudioFormat,
)


# ============================================================================
# SystemConfig Fixtures
# ============================================================================


@pytest.fixture
def default_system_config():
    """預設系統設定"""
    return SystemConfig(
        version="1.0",
        theme=ThemeMode.AUTO,
        brightness=80,
        default_volume=70,
        ntp_enabled=True,
        ntp_server="pool.ntp.org",
        ntp_interval=86400,
        web_port=8080,
        web_auth_enabled=False,
        web_password=None,
        max_concurrent_web_clients=5,
        audio_fade_in_duration=60,
        audio_start_volume=10,
        log_level="INFO",
        log_max_size_mb=10,
        log_backup_count=3,
    )


@pytest.fixture
def minimal_system_config():
    """最小化系統設定 (所有預設值)"""
    return SystemConfig()


@pytest.fixture
def custom_system_config():
    """自訂系統設定"""
    return SystemConfig(
        version="1.0",
        theme=ThemeMode.DARK,
        brightness=50,
        default_volume=80,
        ntp_enabled=False,
        web_port=8888,
        web_auth_enabled=True,
        web_password="$2b$12$hashed_password",
        audio_fade_in_duration=120,
        log_level="DEBUG",
    )


# ============================================================================
# Alarm Fixtures
# ============================================================================


@pytest.fixture
def sample_alarm():
    """範例鬧鐘 (單次)"""
    return Alarm(
        id="alarm-001",
        time="07:00",
        repeat=RepeatMode.ONCE,
        enabled=True,
        label="早晨鬧鐘",
        sound_path="default/bell.mp3",
        volume=70,
        snooze_duration=5,
    )


@pytest.fixture
def daily_alarm():
    """每日鬧鐘"""
    return Alarm(
        id="alarm-002",
        time="06:30",
        repeat=RepeatMode.DAILY,
        enabled=True,
        label="每日喚醒",
        sound_path="default/piano.mp3",
        volume=60,
        snooze_duration=10,
    )


@pytest.fixture
def weekday_alarm():
    """工作日鬧鐘"""
    return Alarm(
        id="alarm-003",
        time="07:30",
        repeat=RepeatMode.WEEKDAY,
        enabled=True,
        label="工作日鬧鐘",
        sound_path="default/nature.mp3",
        volume=75,
        game=WakeGame(
            type=GameType.TAP_TARGET,
            difficulty=GameDifficulty.MEDIUM,
            config={"target_count": 5, "time_limit": 30},
        ),
    )


@pytest.fixture
def custom_days_alarm():
    """自訂日期鬧鐘 (週二、週四、週六)"""
    return Alarm(
        id="alarm-004",
        time="08:00",
        repeat=RepeatMode.CUSTOM,
        enabled=True,
        label="自訂重複",
        sound_path="custom/my-sound.mp3",
        volume=80,
        custom_days=[1, 3, 5],  # 週二、週四、週六
        snooze_duration=3,
    )


@pytest.fixture
def disabled_alarm():
    """已停用的鬧鐘"""
    return Alarm(
        id="alarm-005",
        time="22:00",
        repeat=RepeatMode.DAILY,
        enabled=False,
        label="已停用",
        sound_path="default/bell.mp3",
        volume=50,
    )


@pytest.fixture
def alarm_with_hard_game():
    """困難遊戲鬧鐘"""
    return Alarm(
        id="alarm-006",
        time="05:30",
        repeat=RepeatMode.WEEKDAY,
        enabled=True,
        label="困難挑戰",
        sound_path="default/piano.mp3",
        volume=85,
        game=WakeGame(
            type=GameType.DRAG_TASK,
            difficulty=GameDifficulty.HARD,
            config={"target_count": 7, "time_limit": 60},
        ),
    )


@pytest.fixture
def alarm_list(sample_alarm, daily_alarm, weekday_alarm):
    """鬧鐘列表"""
    return [sample_alarm, daily_alarm, weekday_alarm]


# ============================================================================
# AudioFile Fixtures
# ============================================================================


@pytest.fixture
def default_audio_file():
    """預設音效檔"""
    return AudioFile(
        id="audio-001",
        filename="bell.mp3",
        path="default/bell.mp3",
        size=2048000,  # 2MB
        format=AudioFormat.MP3,
        duration=30.5,
        is_default=True,
        created_at=datetime(2025, 1, 1, 12, 0, 0),
    )


@pytest.fixture
def custom_audio_file():
    """自訂音效檔"""
    return AudioFile(
        id="audio-002",
        filename="my-alarm.wav",
        path="custom/my-alarm.wav",
        size=5120000,  # 5MB
        format=AudioFormat.WAV,
        duration=60.0,
        is_default=False,
        created_at=datetime(2025, 1, 15, 10, 30, 0),
    )


# ============================================================================
# WakeGame Fixtures
# ============================================================================


@pytest.fixture
def easy_tap_game():
    """簡單點擊遊戲"""
    return WakeGame(
        type=GameType.TAP_TARGET,
        difficulty=GameDifficulty.EASY,
        config={"target_count": 3, "time_limit": 20},
    )


@pytest.fixture
def medium_drag_game():
    """中等拖曳遊戲"""
    return WakeGame(
        type=GameType.DRAG_TASK,
        difficulty=GameDifficulty.MEDIUM,
        config={"target_count": 5, "time_limit": 30},
    )


@pytest.fixture
def hard_math_game():
    """困難數學遊戲"""
    return WakeGame(
        type=GameType.MATH_PUZZLE,
        difficulty=GameDifficulty.HARD,
        config={"question_count": 7, "time_limit": 60},
    )


# ============================================================================
# Invalid Data Fixtures (測試驗證邏輯)
# ============================================================================


@pytest.fixture
def invalid_alarm_time():
    """無效時間格式的鬧鐘"""
    return {
        "id": "invalid-001",
        "time": "25:70",  # 無效時間
        "repeat": "once",
        "enabled": True,
    }


@pytest.fixture
def invalid_alarm_volume():
    """無效音量的鬧鐘"""
    return {
        "id": "invalid-002",
        "time": "07:00",
        "repeat": "once",
        "enabled": True,
        "volume": 150,  # 超過範圍
    }


@pytest.fixture
def invalid_custom_days():
    """無效自訂日期的鬧鐘"""
    return {
        "id": "invalid-003",
        "time": "08:00",
        "repeat": "custom",
        "enabled": True,
        "custom_days": [0, 1, 8],  # 8 超出範圍
    }


# ============================================================================
# JSON 檔案模擬資料
# ============================================================================


@pytest.fixture
def mock_config_json():
    """模擬 config.json 內容"""
    return {
        "version": "1.0",
        "theme": "auto",
        "brightness": 80,
        "default_volume": 70,
        "ntp_enabled": True,
        "ntp_server": "pool.ntp.org",
        "ntp_interval": 86400,
        "web_port": 8080,
        "web_auth_enabled": False,
        "web_password": None,
        "max_concurrent_web_clients": 5,
        "audio_fade_in_duration": 60,
        "audio_start_volume": 10,
        "log_level": "INFO",
        "log_max_size_mb": 10,
        "log_backup_count": 3,
    }


@pytest.fixture
def mock_alarms_json(sample_alarm, daily_alarm):
    """模擬 alarms.json 內容"""
    return {
        "alarms": [
            sample_alarm.model_dump(),
            daily_alarm.model_dump(),
        ]
    }


@pytest.fixture
def empty_alarms_json():
    """空的 alarms.json"""
    return {"alarms": []}


# ============================================================================
# Temporary File Fixtures
# ============================================================================


@pytest.fixture
def temp_config_file(tmp_path, mock_config_json):
    """建立暫存設定檔"""
    import json

    config_file = tmp_path / "config.json"
    with open(config_file, "w", encoding="utf-8") as f:
        json.dump(mock_config_json, f, indent=2)
    return config_file


@pytest.fixture
def temp_alarms_file(tmp_path, mock_alarms_json):
    """建立暫存鬧鐘檔案"""
    import json

    alarms_file = tmp_path / "alarms.json"
    with open(alarms_file, "w", encoding="utf-8") as f:
        json.dump(mock_alarms_json, f, indent=2)
    return alarms_file


@pytest.fixture
def temp_data_dir(tmp_path):
    """建立暫存資料目錄結構"""
    data_dir = tmp_path / "data"
    data_dir.mkdir()

    (data_dir / "audio" / "default").mkdir(parents=True)
    (data_dir / "audio" / "custom").mkdir(parents=True)
    (data_dir / "logs").mkdir()

    return data_dir
