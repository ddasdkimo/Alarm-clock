"""
Alarm List Screen - 鬧鐘列表畫面

顯示所有鬧鐘,支援新增、編輯、刪除、啟用/停用操作。
符合憲章原則 3 (Touch First) 與原則 11 (Human-Centered Feedback)。
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.switch import Switch

from src.ui.themes.theme_manager import get_theme_manager
from src.config.manager import get_config_manager
from src.utils.logger import get_logger

logger = get_logger(__name__)


class AlarmItemWidget(BoxLayout):
    """
    鬧鐘項目元件

    顯示單一鬘鐘的資訊與操作按鈕。
    """

    def __init__(self, alarm, parent_screen, **kwargs):
        super().__init__(**kwargs)

        self.alarm = alarm
        self.parent_screen = parent_screen
        self.theme_manager = get_theme_manager()

        self.orientation = "horizontal"
        self.size_hint_y = None
        self.height = 120
        self.padding = [10, 10, 10, 10]
        self.spacing = 10

        # 設定背景
        from kivy.graphics import Color, Rectangle

        with self.canvas.before:
            Color(*self.theme_manager.get_color("surface"))
            self.rect = Rectangle(size=self.size, pos=self.pos)

        self.bind(size=self._update_rect, pos=self._update_rect)

        # 左側資訊區域
        info_layout = BoxLayout(orientation="vertical", size_hint=(0.6, 1), spacing=5)

        # 時間
        time_label = Label(
            text=alarm.time,
            font_size=48,
            bold=True,
            halign="left",
            valign="middle",
            color=self.theme_manager.get_color("text_primary"),
        )
        time_label.bind(size=time_label.setter("text_size"))
        info_layout.add_widget(time_label)

        # 標籤與重複模式
        label_text = f"{alarm.label} | {self._get_repeat_text(alarm.repeat)}"
        label_widget = Label(
            text=label_text,
            font_size=20,
            halign="left",
            valign="middle",
            color=self.theme_manager.get_color("text_secondary"),
        )
        label_widget.bind(size=label_widget.setter("text_size"))
        info_layout.add_widget(label_widget)

        self.add_widget(info_layout)

        # 右側控制區域
        control_layout = BoxLayout(
            orientation="vertical", size_hint=(0.4, 1), spacing=10
        )

        # 啟用/停用開關
        switch_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.5))
        switch_label = Label(
            text="啟用",
            font_size=20,
            size_hint=(0.5, 1),
            color=self.theme_manager.get_color("text_secondary"),
        )
        self.enabled_switch = Switch(active=alarm.enabled, size_hint=(0.5, 1))
        self.enabled_switch.bind(active=self.on_switch_change)
        switch_layout.add_widget(switch_label)
        switch_layout.add_widget(self.enabled_switch)
        control_layout.add_widget(switch_layout)

        # 編輯與刪除按鈕
        button_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.5), spacing=5)

        edit_button = Button(
            text="編輯",
            font_size=20,
            size_hint=(0.5, 1),
            background_color=self.theme_manager.get_color("primary"),
        )
        edit_button.bind(on_release=self.on_edit)
        button_layout.add_widget(edit_button)

        delete_button = Button(
            text="刪除",
            font_size=20,
            size_hint=(0.5, 1),
            background_color=self.theme_manager.get_color("error"),
        )
        delete_button.bind(on_release=self.on_delete)
        button_layout.add_widget(delete_button)

        control_layout.add_widget(button_layout)
        self.add_widget(control_layout)

    def _update_rect(self, instance, value) -> None:
        """更新背景矩形"""
        self.rect.pos = self.pos
        self.rect.size = self.size

    def _get_repeat_text(self, repeat_mode: str) -> str:
        """取得重複模式文字"""
        repeat_map = {
            "once": "單次",
            "daily": "每日",
            "weekday": "工作日",
            "weekend": "週末",
            "custom": "自訂",
        }
        return repeat_map.get(repeat_mode, repeat_mode)

    def on_switch_change(self, instance, value) -> None:
        """開關狀態變更"""
        logger.info(f"鬧鐘 {self.alarm.id} 啟用狀態變更: {value}")
        self.parent_screen.toggle_alarm(self.alarm.id, value)

    def on_edit(self, instance) -> None:
        """編輯鬧鐘"""
        logger.info(f"編輯鬧鐘: {self.alarm.id}")
        self.parent_screen.edit_alarm(self.alarm.id)

    def on_delete(self, instance) -> None:
        """刪除鬧鐘"""
        logger.info(f"刪除鬧鐘: {self.alarm.id}")
        self.parent_screen.delete_alarm(self.alarm.id)


class AlarmListScreen(Screen):
    """
    鬧鐘列表畫面

    顯示所有鬧鐘,支援新增、編輯、刪除、啟用/停用操作。
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.name = "alarm_list"
        self.theme_manager = get_theme_manager()
        self.config_manager = get_config_manager()

        # 主佈局
        main_layout = BoxLayout(orientation="vertical", padding=10, spacing=10)

        # 標題列
        title_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.1), spacing=10)

        back_button = Button(
            text="← 返回",
            font_size=28,
            size_hint=(0.3, 1),
            background_color=self.theme_manager.get_color("primary"),
        )
        back_button.bind(on_release=self.go_back)
        title_layout.add_widget(back_button)

        title_label = Label(
            text="鬧鐘列表",
            font_size=36,
            bold=True,
            size_hint=(0.4, 1),
            color=self.theme_manager.get_color("text_primary"),
        )
        title_layout.add_widget(title_label)

        add_button = Button(
            text="+ 新增",
            font_size=28,
            size_hint=(0.3, 1),
            background_color=self.theme_manager.get_color("success"),
        )
        add_button.bind(on_release=self.add_alarm)
        title_layout.add_widget(add_button)

        main_layout.add_widget(title_layout)

        # 鬧鐘列表 (ScrollView)
        scroll_view = ScrollView(size_hint=(1, 0.9))

        self.alarm_container = GridLayout(
            cols=1, spacing=10, size_hint_y=None, padding=[5, 5, 5, 5]
        )
        self.alarm_container.bind(minimum_height=self.alarm_container.setter("height"))

        scroll_view.add_widget(self.alarm_container)
        main_layout.add_widget(scroll_view)

        # 設定背景
        self._update_background()

        self.add_widget(main_layout)

        logger.info("AlarmListScreen 初始化完成")

    def _update_background(self) -> None:
        """更新背景色"""
        from kivy.graphics import Color, Rectangle

        with self.canvas.before:
            Color(*self.theme_manager.get_color("background"))
            self.rect = Rectangle(size=self.size, pos=self.pos)

        self.bind(size=self._update_rect, pos=self._update_rect)

    def _update_rect(self, instance, value) -> None:
        """更新背景矩形"""
        self.rect.pos = self.pos
        self.rect.size = self.size

    def refresh_alarm_list(self) -> None:
        """刷新鬧鐘列表"""
        logger.debug("刷新鬧鐘列表")

        # 清空現有列表
        self.alarm_container.clear_widgets()

        # 載入所有鬧鐘
        alarms = self.config_manager.alarms

        if not alarms:
            # 顯示空狀態
            empty_label = Label(
                text="尚無鬧鐘\n\n點擊「+ 新增」按鈕建立第一個鬧鐘",
                font_size=28,
                halign="center",
                valign="middle",
                color=self.theme_manager.get_color("text_hint"),
            )
            self.alarm_container.add_widget(empty_label)
        else:
            # 依時間排序
            sorted_alarms = sorted(alarms, key=lambda a: a.time)

            # 建立鬧鐘項目元件
            for alarm in sorted_alarms:
                alarm_widget = AlarmItemWidget(alarm, self)
                self.alarm_container.add_widget(alarm_widget)

    def toggle_alarm(self, alarm_id: str, enabled: bool) -> None:
        """
        切換鬧鐘啟用狀態

        Args:
            alarm_id: 鬧鐘 ID
            enabled: 啟用狀態
        """
        try:
            self.config_manager.update_alarm(alarm_id, enabled=enabled)
            logger.info(f"鬧鐘 {alarm_id} 啟用狀態已更新: {enabled}")
        except Exception as e:
            logger.error(f"更新鬧鐘狀態失敗: {e}", exc_info=True)

    def edit_alarm(self, alarm_id: str) -> None:
        """
        編輯鬧鐘

        Args:
            alarm_id: 鬧鐘 ID
        """
        logger.info(f"編輯鬧鐘: {alarm_id}")
        # 傳遞 alarm_id 到編輯畫面
        self.manager.get_screen("alarm_edit").set_alarm(alarm_id)
        self.manager.current = "alarm_edit"

    def delete_alarm(self, alarm_id: str) -> None:
        """
        刪除鬧鐘

        Args:
            alarm_id: 鬧鐘 ID
        """
        try:
            success = self.config_manager.delete_alarm(alarm_id)
            if success:
                logger.info(f"鬧鐘 {alarm_id} 已刪除")
                self.refresh_alarm_list()
            else:
                logger.warning(f"鬧鐘 {alarm_id} 刪除失敗: 不存在")
        except Exception as e:
            logger.error(f"刪除鬧鐘失敗: {e}", exc_info=True)

    def add_alarm(self, instance) -> None:
        """新增鬧鐘"""
        logger.info("新增鬧鐘")
        self.manager.get_screen("alarm_edit").set_alarm(None)  # None 表示新增
        self.manager.current = "alarm_edit"

    def go_back(self, instance) -> None:
        """返回主畫面"""
        logger.info("返回主時鐘畫面")
        self.manager.current = "clock"

    def on_enter(self, *args) -> None:
        """進入畫面時的回調"""
        logger.debug("進入 AlarmListScreen")
        self.refresh_alarm_list()

    def on_leave(self, *args) -> None:
        """離開畫面時的回調"""
        logger.debug("離開 AlarmListScreen")
