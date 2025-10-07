"""
Theme Manager - 主題管理器

管理日間/夜間主題切換,支援 auto/light/dark 模式。
符合憲章原則 2 (Always-On Minimalism)。
"""

from datetime import datetime
from typing import Dict, Any
from enum import Enum

from kivy.utils import get_color_from_hex
from kivy.clock import Clock

from src.config.models import ThemeMode
from src.utils.logger import get_logger

logger = get_logger(__name__)


class Theme(Enum):
    """主題類型"""
    LIGHT = "light"
    DARK = "dark"


class ThemeManager:
    """主題管理器"""

    # 日間主題色彩
    LIGHT_THEME = {
        "background": get_color_from_hex("#FFFFFF"),
        "surface": get_color_from_hex("#F5F5F5"),
        "primary": get_color_from_hex("#2196F3"),
        "primary_dark": get_color_from_hex("#1976D2"),
        "text_primary": get_color_from_hex("#212121"),
        "text_secondary": get_color_from_hex("#757575"),
        "text_hint": get_color_from_hex("#BDBDBD"),
        "divider": get_color_from_hex("#E0E0E0"),
        "error": get_color_from_hex("#F44336"),
        "success": get_color_from_hex("#4CAF50"),
    }

    # 夜間主題色彩
    DARK_THEME = {
        "background": get_color_from_hex("#121212"),
        "surface": get_color_from_hex("#1E1E1E"),
        "primary": get_color_from_hex("#BB86FC"),
        "primary_dark": get_color_from_hex("#9965F4"),
        "text_primary": get_color_from_hex("#FFFFFF"),
        "text_secondary": get_color_from_hex("#B0B0B0"),
        "text_hint": get_color_from_hex("#606060"),
        "divider": get_color_from_hex("#303030"),
        "error": get_color_from_hex("#CF6679"),
        "success": get_color_from_hex("#81C784"),
    }

    def __init__(self, mode: ThemeMode = ThemeMode.AUTO):
        """
        初始化主題管理器

        Args:
            mode: 主題模式 (auto/light/dark)
        """
        self.mode = mode
        self._current_theme = Theme.LIGHT
        self._update_schedule = None

        # 初始化主題
        self._update_theme()

        # 如果是自動模式,每分鐘檢查一次
        if self.mode == ThemeMode.AUTO:
            self._update_schedule = Clock.schedule_interval(
                lambda dt: self._update_theme(), 60
            )

    def _update_theme(self) -> None:
        """根據當前時間或模式設定更新主題"""
        if self.mode == ThemeMode.LIGHT:
            new_theme = Theme.LIGHT
        elif self.mode == ThemeMode.DARK:
            new_theme = Theme.DARK
        else:  # AUTO
            new_theme = self._get_auto_theme()

        if new_theme != self._current_theme:
            self._current_theme = new_theme
            logger.info(f"主題切換: {self._current_theme.value}")

    def _get_auto_theme(self) -> Theme:
        """
        根據時間自動判斷主題

        日間: 06:00 - 20:00
        夜間: 20:00 - 06:00
        """
        current_hour = datetime.now().hour
        if 6 <= current_hour < 20:
            return Theme.LIGHT
        else:
            return Theme.DARK

    @property
    def current_theme(self) -> Theme:
        """取得當前主題"""
        return self._current_theme

    @property
    def colors(self) -> Dict[str, Any]:
        """取得當前主題色彩"""
        if self._current_theme == Theme.LIGHT:
            return self.LIGHT_THEME
        else:
            return self.DARK_THEME

    def get_color(self, key: str) -> tuple:
        """
        取得指定色彩

        Args:
            key: 色彩鍵值

        Returns:
            RGBA tuple (0-1 範圍)
        """
        return self.colors.get(key, (1, 1, 1, 1))

    def set_mode(self, mode: ThemeMode) -> None:
        """
        切換主題模式

        Args:
            mode: 主題模式 (auto/light/dark)
        """
        self.mode = mode
        self._update_theme()

        # 更新自動檢查排程
        if self._update_schedule:
            self._update_schedule.cancel()
            self._update_schedule = None

        if self.mode == ThemeMode.AUTO:
            self._update_schedule = Clock.schedule_interval(
                lambda dt: self._update_theme(), 60
            )

    def cleanup(self) -> None:
        """清理資源"""
        if self._update_schedule:
            self._update_schedule.cancel()
            self._update_schedule = None


# 全域主題管理器實例
_theme_manager_instance = None


def get_theme_manager(mode: ThemeMode = ThemeMode.AUTO) -> ThemeManager:
    """
    取得主題管理器單例

    Args:
        mode: 主題模式

    Returns:
        ThemeManager 實例
    """
    global _theme_manager_instance
    if _theme_manager_instance is None:
        _theme_manager_instance = ThemeManager(mode)
    return _theme_manager_instance
