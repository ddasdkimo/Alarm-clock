"""
Clock Widget - 時鐘顯示元件

大字體時間顯示 (≥180pt),每秒自動更新。
符合憲章原則 2 (Always-On Minimalism) 與原則 3 (Touch First)。
"""

from datetime import datetime
from kivy.uix.label import Label
from kivy.clock import Clock
from kivy.properties import StringProperty, NumericProperty

from src.ui.themes.theme_manager import get_theme_manager
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ClockWidget(Label):
    """
    時鐘顯示元件

    顯示大字體時間 (HH:MM:SS 格式),每秒自動更新。
    """

    time_text = StringProperty("00:00:00")
    date_text = StringProperty("")
    font_size_sp = NumericProperty(180)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.theme_manager = get_theme_manager()

        # 設定字體與樣式
        self.font_size = self.font_size_sp
        self.bold = True
        self.halign = "center"
        self.valign = "middle"

        # 綁定文字屬性到 Label 的 text
        self.bind(time_text=self._update_display)

        # 更新初始顯示
        self._update_time()

        # 每秒更新時間
        self._clock_schedule = Clock.schedule_interval(
            lambda dt: self._update_time(), 1.0
        )

        logger.debug("ClockWidget 初始化完成")

    def _update_time(self) -> None:
        """更新時間顯示"""
        now = datetime.now()
        self.time_text = now.strftime("%H:%M:%S")
        weekdays = ["週一", "週二", "週三", "週四", "週五", "週六", "週日"]
        weekday = weekdays[now.weekday()]
        self.date_text = f"{now.year}年{now.month}月{now.day}日 {weekday}"

    def _update_display(self, instance, value) -> None:
        """更新顯示文字與色彩"""
        self.text = self.time_text
        self.color = self.theme_manager.get_color("text_primary")

    def set_font_size(self, size: int) -> None:
        """
        設定字體大小

        Args:
            size: 字體大小 (sp)
        """
        self.font_size_sp = size
        self.font_size = size
        logger.debug(f"字體大小設定為: {size}sp")

    def cleanup(self) -> None:
        """清理資源"""
        if self._clock_schedule:
            self._clock_schedule.cancel()
            self._clock_schedule = None
        logger.debug("ClockWidget 清理完成")


class DateWidget(Label):
    """
    日期顯示元件

    顯示當前日期與星期。
    """

    date_text = StringProperty("")
    font_size_sp = NumericProperty(32)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.theme_manager = get_theme_manager()

        # 設定字體與樣式
        self.font_size = self.font_size_sp
        self.halign = "center"
        self.valign = "middle"

        # 綁定文字屬性
        self.bind(date_text=self._update_display)

        # 更新初始顯示
        self._update_date()

        # 每分鐘更新日期 (避免跨日時顯示錯誤)
        self._clock_schedule = Clock.schedule_interval(
            lambda dt: self._update_date(), 60.0
        )

    def _update_date(self) -> None:
        """更新日期顯示"""
        now = datetime.now()
        weekdays = ["週一", "週二", "週三", "週四", "週五", "週六", "週日"]
        weekday = weekdays[now.weekday()]
        self.date_text = f"{now.year}年{now.month}月{now.day}日 {weekday}"

    def _update_display(self, instance, value) -> None:
        """更新顯示文字與色彩"""
        self.text = self.date_text
        self.color = self.theme_manager.get_color("text_secondary")

    def cleanup(self) -> None:
        """清理資源"""
        if self._clock_schedule:
            self._clock_schedule.cancel()
            self._clock_schedule = None


class NextAlarmWidget(Label):
    """
    下一個鬧鐘提示元件

    顯示下一個即將觸發的鬧鐘時間。
    """

    alarm_text = StringProperty("無鬧鐘")
    font_size_sp = NumericProperty(24)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.theme_manager = get_theme_manager()

        # 設定字體與樣式
        self.font_size = self.font_size_sp
        self.halign = "center"
        self.valign = "middle"

        # 綁定文字屬性
        self.bind(alarm_text=self._update_display)

        # 初始顯示
        self._update_display(None, None)

    def set_next_alarm(self, alarm_time: str = None, alarm_label: str = None) -> None:
        """
        設定下一個鬧鐘資訊

        Args:
            alarm_time: 鬧鐘時間 (HH:MM)
            alarm_label: 鬧鐘標籤
        """
        if alarm_time:
            if alarm_label:
                self.alarm_text = f"⏰ 下一個鬧鐘: {alarm_time} ({alarm_label})"
            else:
                self.alarm_text = f"⏰ 下一個鬧鐘: {alarm_time}"
        else:
            self.alarm_text = "無鬧鐘"

    def _update_display(self, instance, value) -> None:
        """更新顯示文字與色彩"""
        self.text = self.alarm_text
        self.color = self.theme_manager.get_color("text_hint")

    def cleanup(self) -> None:
        """清理資源 (此元件無需清理)"""
        pass
