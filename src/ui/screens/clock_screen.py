"""
Clock Screen - 主時鐘畫面

全螢幕時鐘顯示,包含時間、日期、下一個鬧鐘資訊。
符合憲章原則 1 (單一用途) 與原則 2 (Always-On Minimalism)。
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.clock import Clock

from src.ui.widgets.clock_widget import ClockWidget, DateWidget, NextAlarmWidget
from src.ui.themes.theme_manager import get_theme_manager
from src.config.manager import get_config_manager
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ClockScreen(Screen):
    """
    主時鐘畫面

    顯示:
    - 大字體時間 (≥180pt)
    - 日期與星期
    - 下一個鬧鐘時間
    - 底部操作按鈕 (設定鬧鐘)
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.name = "clock"
        self.theme_manager = get_theme_manager()
        self.config_manager = get_config_manager()

        # 建立主佈局
        self.layout = BoxLayout(orientation="vertical", padding=20, spacing=20)

        # 上方空白區域 (用於觸控手勢預留)
        self.top_spacer = BoxLayout(size_hint=(1, 0.2))
        self.layout.add_widget(self.top_spacer)

        # 時間顯示
        self.clock_widget = ClockWidget(size_hint=(1, 0.4))
        self.layout.add_widget(self.clock_widget)

        # 日期顯示
        self.date_widget = DateWidget(size_hint=(1, 0.1))
        self.layout.add_widget(self.date_widget)

        # 下一個鬧鐘顯示
        self.next_alarm_widget = NextAlarmWidget(size_hint=(1, 0.1))
        self.layout.add_widget(self.next_alarm_widget)

        # 底部操作按鈕
        self.button_layout = BoxLayout(
            orientation="horizontal",
            size_hint=(1, 0.2),
            spacing=10,
            padding=[50, 10, 50, 10],
        )

        self.alarm_list_button = Button(
            text="鬧鐘列表",
            font_size=32,
            size_hint=(0.5, 1),
            background_color=self.theme_manager.get_color("primary"),
        )
        self.alarm_list_button.bind(on_release=self.go_to_alarm_list)
        self.button_layout.add_widget(self.alarm_list_button)

        self.settings_button = Button(
            text="設定",
            font_size=32,
            size_hint=(0.5, 1),
            background_color=self.theme_manager.get_color("primary_dark"),
        )
        self.settings_button.bind(on_release=self.go_to_settings)
        self.button_layout.add_widget(self.settings_button)

        self.layout.add_widget(self.button_layout)

        # 設定背景色
        self._update_background()

        # 每分鐘更新一次下一個鬧鐘資訊
        self._alarm_schedule = Clock.schedule_interval(
            lambda dt: self.update_next_alarm(), 60.0
        )

        # 初始更新下一個鬧鐘
        self.update_next_alarm()

        self.add_widget(self.layout)

        logger.info("ClockScreen 初始化完成")

    def _update_background(self) -> None:
        """更新背景色"""
        from kivy.graphics import Color, Rectangle

        with self.canvas.before:
            Color(*self.theme_manager.get_color("background"))
            self.rect = Rectangle(size=self.size, pos=self.pos)

        self.bind(size=self._update_rect, pos=self._update_rect)

    def _update_rect(self, instance, value) -> None:
        """更新背景矩形大小"""
        self.rect.pos = self.pos
        self.rect.size = self.size

    def update_next_alarm(self) -> None:
        """更新下一個鬧鐘資訊"""
        try:
            # 取得所有已啟用的鬧鐘
            enabled_alarms = self.config_manager.get_enabled_alarms()

            if not enabled_alarms:
                self.next_alarm_widget.set_next_alarm(None)
                return

            # 找出最近的鬧鐘 (簡化版本,僅比較時間字串)
            # TODO: 完整實作需考慮日期與重複模式
            from datetime import datetime

            current_time = datetime.now().strftime("%H:%M")
            next_alarm = None

            for alarm in enabled_alarms:
                if alarm.time > current_time:
                    if next_alarm is None or alarm.time < next_alarm.time:
                        next_alarm = alarm

            # 如果今天沒有更晚的鬧鐘,顯示明天最早的
            if next_alarm is None and enabled_alarms:
                next_alarm = min(enabled_alarms, key=lambda a: a.time)

            if next_alarm:
                self.next_alarm_widget.set_next_alarm(
                    next_alarm.time, next_alarm.label
                )
            else:
                self.next_alarm_widget.set_next_alarm(None)

        except Exception as e:
            logger.error(f"更新下一個鬧鐘資訊失敗: {e}", exc_info=True)
            self.next_alarm_widget.set_next_alarm(None)

    def go_to_alarm_list(self, instance) -> None:
        """切換到鬧鐘列表畫面"""
        logger.info("切換到鬧鐘列表畫面")
        self.manager.current = "alarm_list"

    def go_to_settings(self, instance) -> None:
        """切換到設定畫面"""
        logger.info("切換到設定畫面")
        # TODO: 實作設定畫面
        logger.warning("設定畫面尚未實作")

    def on_enter(self, *args) -> None:
        """進入畫面時的回調"""
        logger.debug("進入 ClockScreen")
        self.update_next_alarm()

    def on_leave(self, *args) -> None:
        """離開畫面時的回調"""
        logger.debug("離開 ClockScreen")

    def cleanup(self) -> None:
        """清理資源"""
        if self._alarm_schedule:
            self._alarm_schedule.cancel()
            self._alarm_schedule = None

        self.clock_widget.cleanup()
        self.date_widget.cleanup()
        self.next_alarm_widget.cleanup()

        logger.info("ClockScreen 清理完成")
