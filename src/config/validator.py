"""
Config Validator - 設定檔驗證器

驗證設定檔格式、資料完整性與業務邏輯規則。
符合憲章原則 12 (Fail-Soft Philosophy) 與原則 15 (Spec-Driven Process)。
"""

from pathlib import Path
from typing import List, Tuple, Optional
from datetime import datetime

from pydantic import ValidationError

from src.config.models import Alarm, SystemConfig, RepeatMode
from src.utils.exceptions import ConfigValidationError, AlarmValidationError


class ConfigValidator:
    """設定檔驗證器"""

    @staticmethod
    def validate_system_config(config: SystemConfig) -> Tuple[bool, List[str]]:
        """
        驗證系統設定

        Args:
            config: SystemConfig 物件

        Returns:
            (是否通過驗證, 錯誤訊息列表)
        """
        errors = []

        # 驗證亮度範圍
        if not 0 <= config.brightness <= 100:
            errors.append(f"brightness 必須在 0-100 之間 (當前: {config.brightness})")

        # 驗證音量範圍
        if not 0 <= config.default_volume <= 100:
            errors.append(f"default_volume 必須在 0-100 之間 (當前: {config.default_volume})")

        # 驗證 NTP 伺服器格式
        if config.ntp_enabled:
            if not config.ntp_server or len(config.ntp_server.strip()) == 0:
                errors.append("ntp_enabled=true 時必須指定 ntp_server")

            if config.ntp_interval < 3600:
                errors.append(f"ntp_interval 不可小於 3600 秒 (當前: {config.ntp_interval})")

        # 驗證 Web port 範圍
        if not 1024 <= config.web_port <= 65535:
            errors.append(f"web_port 必須在 1024-65535 之間 (當前: {config.web_port})")

        # 驗證 Web 認證設定
        if config.web_auth_enabled and not config.web_password:
            errors.append("web_auth_enabled=true 時必須設定 web_password")

        # 驗證 WebSocket 連線數
        if not 1 <= config.max_concurrent_web_clients <= 10:
            errors.append(f"max_concurrent_web_clients 必須在 1-10 之間 (當前: {config.max_concurrent_web_clients})")

        # 驗證音訊淡入時長
        if not 10 <= config.audio_fade_in_duration <= 300:
            errors.append(f"audio_fade_in_duration 必須在 10-300 秒之間 (當前: {config.audio_fade_in_duration})")

        if not 0 <= config.audio_start_volume <= 50:
            errors.append(f"audio_start_volume 必須在 0-50% 之間 (當前: {config.audio_start_volume})")

        # 驗證日誌設定
        valid_log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if config.log_level.upper() not in valid_log_levels:
            errors.append(f"log_level 必須為 {valid_log_levels} 之一 (當前: {config.log_level})")

        if not 1 <= config.log_max_size_mb <= 100:
            errors.append(f"log_max_size_mb 必須在 1-100 之間 (當前: {config.log_max_size_mb})")

        if not 1 <= config.log_backup_count <= 10:
            errors.append(f"log_backup_count 必須在 1-10 之間 (當前: {config.log_backup_count})")

        return len(errors) == 0, errors

    @staticmethod
    def validate_alarm(alarm: Alarm, audio_dir: str = "data/audio") -> Tuple[bool, List[str]]:
        """
        驗證鬧鐘設定

        Args:
            alarm: Alarm 物件
            audio_dir: 音效檔目錄路徑

        Returns:
            (是否通過驗證, 錯誤訊息列表)
        """
        errors = []

        # 驗證時間格式 (已由 Pydantic 驗證,這裡做額外檢查)
        try:
            hour, minute = map(int, alarm.time.split(":"))
            if not (0 <= hour < 24 and 0 <= minute < 60):
                errors.append(f"時間格式錯誤: {alarm.time}")
        except (ValueError, AttributeError):
            errors.append(f"時間格式必須為 HH:MM (當前: {alarm.time})")

        # 驗證音量範圍
        if not 0 <= alarm.volume <= 100:
            errors.append(f"volume 必須在 0-100 之間 (當前: {alarm.volume})")

        # 驗證音效檔存在
        audio_path = Path(audio_dir) / alarm.sound_path
        if not audio_path.exists():
            errors.append(f"音效檔不存在: {alarm.sound_path}")

        # 驗證音效檔格式
        allowed_formats = [".mp3", ".wav", ".ogg"]
        if not any(alarm.sound_path.lower().endswith(fmt) for fmt in allowed_formats):
            errors.append(f"音效檔格式不支援 (僅支援 {allowed_formats}): {alarm.sound_path}")

        # 驗證自訂重複日期
        if alarm.repeat == RepeatMode.CUSTOM:
            if not alarm.custom_days or len(alarm.custom_days) == 0:
                errors.append("repeat=custom 時必須指定 custom_days")
            else:
                # 檢查日期範圍
                invalid_days = [day for day in alarm.custom_days if not 0 <= day <= 6]
                if invalid_days:
                    errors.append(f"custom_days 包含無效日期: {invalid_days} (必須在 0-6 之間)")

                # 檢查是否有重複
                if len(alarm.custom_days) != len(set(alarm.custom_days)):
                    errors.append("custom_days 不可包含重複日期")

        # 驗證貪睡時長
        if not 1 <= alarm.snooze_duration <= 30:
            errors.append(f"snooze_duration 必須在 1-30 分鐘之間 (當前: {alarm.snooze_duration})")

        # 驗證標籤長度
        if len(alarm.label) > 50:
            errors.append(f"label 長度不可超過 50 字元 (當前: {len(alarm.label)})")

        # 驗證遊戲難度對應目標數量
        expected_targets = {"easy": 3, "medium": 5, "hard": 7}
        game_config = alarm.game.config
        if "target_count" in game_config:
            expected = expected_targets.get(alarm.game.difficulty, 5)
            if game_config["target_count"] != expected:
                errors.append(
                    f"遊戲難度 {alarm.game.difficulty} 應有 {expected} 個目標 "
                    f"(當前: {game_config['target_count']})"
                )

        return len(errors) == 0, errors

    @staticmethod
    def validate_alarm_list(
        alarms: List[Alarm],
        max_alarms: int = 10,
        audio_dir: str = "data/audio"
    ) -> Tuple[bool, List[str]]:
        """
        驗證鬧鐘列表

        Args:
            alarms: Alarm 物件列表
            max_alarms: 最大鬧鐘數量
            audio_dir: 音效檔目錄路徑

        Returns:
            (是否通過驗證, 錯誤訊息列表)
        """
        errors = []

        # 驗證數量限制
        if len(alarms) > max_alarms:
            errors.append(f"鬧鐘數量超過限制 (最大: {max_alarms}, 當前: {len(alarms)})")

        # 驗證每個鬧鐘
        for i, alarm in enumerate(alarms):
            valid, alarm_errors = ConfigValidator.validate_alarm(alarm, audio_dir)
            if not valid:
                errors.append(f"鬧鐘 {i + 1} (ID: {alarm.id}) 驗證失敗:")
                errors.extend([f"  - {err}" for err in alarm_errors])

        # 驗證 ID 唯一性
        alarm_ids = [alarm.id for alarm in alarms]
        if len(alarm_ids) != len(set(alarm_ids)):
            duplicates = [aid for aid in alarm_ids if alarm_ids.count(aid) > 1]
            errors.append(f"鬧鐘 ID 重複: {set(duplicates)}")

        # 檢查是否有過多同時觸發的鬧鐘 (效能考量)
        time_groups = {}
        for alarm in alarms:
            if alarm.enabled:
                time_groups.setdefault(alarm.time, []).append(alarm.id)

        for time_str, alarm_ids in time_groups.items():
            if len(alarm_ids) > 3:
                errors.append(
                    f"時間 {time_str} 有 {len(alarm_ids)} 個啟用鬘鐘同時觸發,建議分散時間"
                )

        return len(errors) == 0, errors

    @staticmethod
    def validate_audio_file_path(file_path: str, audio_dir: str = "data/audio") -> Tuple[bool, Optional[str]]:
        """
        驗證音效檔路徑安全性

        Args:
            file_path: 音效檔相對路徑
            audio_dir: 音效檔目錄路徑

        Returns:
            (是否通過驗證, 錯誤訊息)
        """
        # 防止路徑遍歷攻擊
        if ".." in file_path or file_path.startswith("/"):
            return False, "音效檔路徑包含非法字元 (不可使用 .. 或絕對路徑)"

        # 驗證檔案存在
        full_path = Path(audio_dir) / file_path
        if not full_path.exists():
            return False, f"音效檔不存在: {file_path}"

        # 驗證檔案在允許的目錄內
        try:
            full_path.resolve().relative_to(Path(audio_dir).resolve())
        except ValueError:
            return False, "音效檔路徑超出允許範圍"

        # 驗證檔案格式
        allowed_formats = [".mp3", ".wav", ".ogg"]
        if not any(file_path.lower().endswith(fmt) for fmt in allowed_formats):
            return False, f"音效檔格式不支援 (僅支援 {allowed_formats})"

        # 驗證檔案大小 (≤50MB)
        max_size = 50 * 1024 * 1024
        if full_path.stat().st_size > max_size:
            return False, f"音效檔大小超過限制 (最大 50MB)"

        return True, None

    @staticmethod
    def validate_total_audio_size(audio_dir: str = "data/audio", max_total_mb: int = 100) -> Tuple[bool, Optional[str]]:
        """
        驗證音效檔總容量

        Args:
            audio_dir: 音效檔目錄路徑
            max_total_mb: 最大總容量 (MB)

        Returns:
            (是否通過驗證, 錯誤訊息)
        """
        audio_path = Path(audio_dir)
        if not audio_path.exists():
            return True, None

        total_size = 0
        for file in audio_path.rglob("*"):
            if file.is_file() and file.suffix.lower() in [".mp3", ".wav", ".ogg"]:
                total_size += file.stat().st_size

        total_mb = total_size / (1024 * 1024)
        if total_mb > max_total_mb:
            return False, f"音效檔總容量超過限制 (最大 {max_total_mb}MB, 當前 {total_mb:.2f}MB)"

        return True, None

    @staticmethod
    def sanitize_config(config: SystemConfig) -> SystemConfig:
        """
        清理與修正設定值 (Fail-Soft)

        Args:
            config: SystemConfig 物件

        Returns:
            修正後的 SystemConfig
        """
        # 修正範圍外的值
        if not 0 <= config.brightness <= 100:
            config.brightness = max(0, min(100, config.brightness))

        if not 0 <= config.default_volume <= 100:
            config.default_volume = max(0, min(100, config.default_volume))

        if not 1024 <= config.web_port <= 65535:
            config.web_port = 8080  # 恢復預設值

        if config.ntp_interval < 3600:
            config.ntp_interval = 86400  # 恢復預設值

        if not 10 <= config.audio_fade_in_duration <= 300:
            config.audio_fade_in_duration = 60

        if not 0 <= config.audio_start_volume <= 50:
            config.audio_start_volume = 10

        # 修正日誌等級
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if config.log_level.upper() not in valid_levels:
            config.log_level = "INFO"

        return config


# ============================================================================
# 便捷函式
# ============================================================================


def validate_config_file(config_path: str = "data/config.json") -> Tuple[bool, List[str]]:
    """
    驗證設定檔

    Args:
        config_path: 設定檔路徑

    Returns:
        (是否通過驗證, 錯誤訊息列表)
    """
    try:
        import json
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # 嘗試載入為 SystemConfig
        if "config" in data:
            config_data = data["config"]
        else:
            config_data = data

        config = SystemConfig(**config_data)
        return ConfigValidator.validate_system_config(config)

    except (FileNotFoundError, json.JSONDecodeError, ValidationError) as e:
        return False, [f"設定檔載入失敗: {e}"]


def validate_alarms_file(alarms_path: str = "data/alarms.json", audio_dir: str = "data/audio") -> Tuple[bool, List[str]]:
    """
    驗證鬧鐘檔案

    Args:
        alarms_path: 鬧鐘檔案路徑
        audio_dir: 音效檔目錄路徑

    Returns:
        (是否通過驗證, 錯誤訊息列表)
    """
    try:
        import json
        with open(alarms_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # 嘗試載入為 Alarm 列表
        if isinstance(data, dict) and "alarms" in data:
            alarms_data = data["alarms"]
        elif isinstance(data, list):
            alarms_data = data
        else:
            return False, ["鬧鐘檔案格式錯誤"]

        alarms = [Alarm(**alarm) for alarm in alarms_data]
        return ConfigValidator.validate_alarm_list(alarms, audio_dir=audio_dir)

    except (FileNotFoundError, json.JSONDecodeError, ValidationError) as e:
        return False, [f"鬧鐘檔案載入失敗: {e}"]
