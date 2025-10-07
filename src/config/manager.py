"""
Config Manager - 設定檔管理器

負責讀寫 config.json 與 alarms.json,確保原子性寫入與錯誤恢復。
符合憲章原則 6 (Local First) 與原則 12 (Fail-Soft Philosophy)。
"""

import json
import os
import shutil
from pathlib import Path
from typing import List, Optional
from datetime import datetime

from pydantic import ValidationError

from src.config.models import (
    Alarm,
    SystemConfig,
    ConfigFile,
    AlarmsFile,
)


class ConfigManager:
    """設定檔管理器"""

    def __init__(self, data_dir: str = "data"):
        """
        初始化設定管理器

        Args:
            data_dir: 資料目錄路徑 (預設: "data")
        """
        self.data_dir = Path(data_dir)
        self.config_path = self.data_dir / "config.json"
        self.alarms_path = self.data_dir / "alarms.json"

        # 確保資料目錄存在
        self.data_dir.mkdir(parents=True, exist_ok=True)

        # 載入設定
        self._config: Optional[SystemConfig] = None
        self._alarms: List[Alarm] = []

    # ========================================================================
    # Config.json 管理
    # ========================================================================

    def load_config(self) -> SystemConfig:
        """
        載入系統設定

        Returns:
            SystemConfig 物件

        Raises:
            FileNotFoundError: 設定檔不存在
            ValidationError: 設定檔格式錯誤
        """
        if not self.config_path.exists():
            # 使用預設設定 (Fail-Soft)
            self._config = SystemConfig()
            self.save_config(self._config)
            return self._config

        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            # 支援兩種格式: {"config": {...}} 或直接 {...}
            if "config" in data:
                config_data = data["config"]
            else:
                config_data = data

            self._config = SystemConfig(**config_data)
            return self._config

        except (json.JSONDecodeError, ValidationError) as e:
            # 設定檔損毀,嘗試載入備份
            backup_path = self.config_path.with_suffix(".json.backup")
            if backup_path.exists():
                try:
                    shutil.copy(backup_path, self.config_path)
                    return self.load_config()  # 遞迴重試
                except Exception:
                    pass

            # 無法恢復,使用預設設定
            self._config = SystemConfig()
            self.save_config(self._config)
            raise ValidationError(f"設定檔損毀且無法恢復: {e}")

    def save_config(self, config: SystemConfig) -> None:
        """
        儲存系統設定 (原子性寫入)

        Args:
            config: SystemConfig 物件

        Raises:
            OSError: 寫入失敗
        """
        # 建立備份
        if self.config_path.exists():
            backup_path = self.config_path.with_suffix(".json.backup")
            shutil.copy(self.config_path, backup_path)

        # 原子性寫入: 先寫入暫存檔,再 rename
        temp_path = self.config_path.with_suffix(".json.tmp")
        try:
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(config.model_dump(), f, indent=2, ensure_ascii=False, default=str)

            # 原子性替換
            temp_path.replace(self.config_path)
            self._config = config

        except Exception as e:
            # 清理暫存檔
            if temp_path.exists():
                temp_path.unlink()
            raise OSError(f"儲存設定檔失敗: {e}")

    def update_config(self, **kwargs) -> SystemConfig:
        """
        更新部分設定

        Args:
            **kwargs: 要更新的設定欄位

        Returns:
            更新後的 SystemConfig

        Example:
            config_manager.update_config(brightness=90, ntp_enabled=False)
        """
        if self._config is None:
            self._config = self.load_config()

        # 更新設定
        config_dict = self._config.model_dump()
        config_dict.update(kwargs)

        # 驗證並儲存
        updated_config = SystemConfig(**config_dict)
        self.save_config(updated_config)
        return updated_config

    @property
    def config(self) -> SystemConfig:
        """取得當前設定 (lazy loading)"""
        if self._config is None:
            self._config = self.load_config()
        return self._config

    # ========================================================================
    # Alarms.json 管理
    # ========================================================================

    def load_alarms(self) -> List[Alarm]:
        """
        載入所有鬧鐘

        Returns:
            Alarm 物件列表

        Raises:
            ValidationError: 鬧鐘資料格式錯誤
        """
        if not self.alarms_path.exists():
            # 建立空鬧鐘列表
            self._alarms = []
            self.save_alarms(self._alarms)
            return self._alarms

        try:
            with open(self.alarms_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            # 支援兩種格式: {"alarms": [...]} 或直接 [...]
            if isinstance(data, dict) and "alarms" in data:
                alarms_data = data["alarms"]
            elif isinstance(data, list):
                alarms_data = data
            else:
                alarms_data = []

            self._alarms = [Alarm(**alarm) for alarm in alarms_data]
            return self._alarms

        except (json.JSONDecodeError, ValidationError) as e:
            # 鬧鐘資料損毀,嘗試載入備份
            backup_path = self.alarms_path.with_suffix(".json.backup")
            if backup_path.exists():
                try:
                    shutil.copy(backup_path, self.alarms_path)
                    return self.load_alarms()  # 遞迴重試
                except Exception:
                    pass

            # 無法恢復,使用空列表
            self._alarms = []
            self.save_alarms(self._alarms)
            raise ValidationError(f"鬧鐘資料損毀且無法恢復: {e}")

    def save_alarms(self, alarms: List[Alarm]) -> None:
        """
        儲存所有鬧鐘 (原子性寫入)

        Args:
            alarms: Alarm 物件列表

        Raises:
            OSError: 寫入失敗
        """
        # 建立備份
        if self.alarms_path.exists():
            backup_path = self.alarms_path.with_suffix(".json.backup")
            shutil.copy(self.alarms_path, backup_path)

        # 原子性寫入
        temp_path = self.alarms_path.with_suffix(".json.tmp")
        try:
            alarms_data = [alarm.model_dump() for alarm in alarms]
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(
                    {"alarms": alarms_data},
                    f,
                    indent=2,
                    ensure_ascii=False,
                    default=str
                )

            # 原子性替換
            temp_path.replace(self.alarms_path)
            self._alarms = alarms

        except Exception as e:
            # 清理暫存檔
            if temp_path.exists():
                temp_path.unlink()
            raise OSError(f"儲存鬧鐘資料失敗: {e}")

    def get_alarm(self, alarm_id: str) -> Optional[Alarm]:
        """
        取得指定鬧鐘

        Args:
            alarm_id: 鬧鐘 ID

        Returns:
            Alarm 物件或 None
        """
        if not self._alarms:
            self._alarms = self.load_alarms()

        for alarm in self._alarms:
            if alarm.id == alarm_id:
                return alarm
        return None

    def create_alarm(self, alarm: Alarm) -> Alarm:
        """
        建立新鬧鐘

        Args:
            alarm: Alarm 物件

        Returns:
            建立的 Alarm 物件
        """
        if not self._alarms:
            self._alarms = self.load_alarms()

        # 確保時間戳記
        alarm.created_at = datetime.now()
        alarm.updated_at = datetime.now()

        self._alarms.append(alarm)
        self.save_alarms(self._alarms)
        return alarm

    def update_alarm(self, alarm_id: str, **kwargs) -> Optional[Alarm]:
        """
        更新鬧鐘

        Args:
            alarm_id: 鬧鐘 ID
            **kwargs: 要更新的欄位

        Returns:
            更新後的 Alarm 或 None

        Example:
            config_manager.update_alarm("alarm-001", enabled=False, label="已停用")
        """
        if not self._alarms:
            self._alarms = self.load_alarms()

        for i, alarm in enumerate(self._alarms):
            if alarm.id == alarm_id:
                # 更新欄位
                alarm_dict = alarm.model_dump()
                alarm_dict.update(kwargs)
                alarm_dict["updated_at"] = datetime.now()

                # 驗證並替換
                updated_alarm = Alarm(**alarm_dict)
                self._alarms[i] = updated_alarm
                self.save_alarms(self._alarms)
                return updated_alarm

        return None

    def delete_alarm(self, alarm_id: str) -> bool:
        """
        刪除鬧鐘

        Args:
            alarm_id: 鬧鐘 ID

        Returns:
            是否成功刪除
        """
        if not self._alarms:
            self._alarms = self.load_alarms()

        original_count = len(self._alarms)
        self._alarms = [alarm for alarm in self._alarms if alarm.id != alarm_id]

        if len(self._alarms) < original_count:
            self.save_alarms(self._alarms)
            return True
        return False

    @property
    def alarms(self) -> List[Alarm]:
        """取得所有鬧鐘 (lazy loading)"""
        if not self._alarms:
            self._alarms = self.load_alarms()
        return self._alarms

    def get_enabled_alarms(self) -> List[Alarm]:
        """取得所有已啟用的鬧鐘"""
        return [alarm for alarm in self.alarms if alarm.enabled]

    # ========================================================================
    # 工具方法
    # ========================================================================

    def reset_to_defaults(self) -> None:
        """重設所有設定為預設值 (危險操作!)"""
        self._config = SystemConfig()
        self.save_config(self._config)

        self._alarms = []
        self.save_alarms(self._alarms)

    def export_config(self, export_path: str) -> None:
        """
        匯出設定到指定路徑

        Args:
            export_path: 匯出檔案路徑
        """
        export_data = {
            "config": self.config.model_dump(),
            "alarms": [alarm.model_dump() for alarm in self.alarms],
            "exported_at": datetime.now().isoformat()
        }

        with open(export_path, "w", encoding="utf-8") as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False, default=str)

    def import_config(self, import_path: str) -> None:
        """
        從指定路徑匯入設定

        Args:
            import_path: 匯入檔案路徑

        Raises:
            ValidationError: 匯入資料格式錯誤
        """
        with open(import_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # 驗證並載入設定
        if "config" in data:
            config = SystemConfig(**data["config"])
            self.save_config(config)

        if "alarms" in data:
            alarms = [Alarm(**alarm) for alarm in data["alarms"]]
            self.save_alarms(alarms)


# ============================================================================
# Global Instance (Optional)
# ============================================================================

# 全域單例 (可選用)
_config_manager_instance: Optional[ConfigManager] = None


def get_config_manager(data_dir: str = "data") -> ConfigManager:
    """
    取得 ConfigManager 單例

    Args:
        data_dir: 資料目錄路徑

    Returns:
        ConfigManager 實例
    """
    global _config_manager_instance
    if _config_manager_instance is None:
        _config_manager_instance = ConfigManager(data_dir)
    return _config_manager_instance
