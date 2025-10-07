"""
Alarm Edit Screen - 鬧鐘編輯畫面

新增或編輯鬧鐘,包含時間選擇、重複模式、啟用/停用等設定。
符合憲章原則 3 (Touch First) 與原則 11 (Human-Centered Feedback)。
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.switch import Switch
from kivy.uix.scrollview import ScrollView

from src.config.models import Alarm, RepeatMode
from src.ui.themes.theme_manager import get_theme_manager
from src.config.manager import get_config_manager
from src.utils.logger import get_logger

logger = get_logger(__name__)


class AlarmEditScreen(Screen):
    """
    鬧鐘編輯畫面

    支援新增與編輯鬧鐘,包含:
    - 時間選擇 (HH:MM)
    - 重複模式 (單次/每日/工作日/週末/自訂)
    - 標籤
    - 啟用/停用開關
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.name = "alarm_edit"
        self.theme_manager = get_theme_manager()
        self.config_manager = get_config_manager()

        self.current_alarm_id = None  # None 表示新增,否則為編輯

        # 主佈局
        main_layout = BoxLayout(orientation="vertical", padding=20, spacing=15)

        # 標題列
        title_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.08), spacing=10)

        back_button = Button(
            text="← 取消",
            font_size=24,
            size_hint=(0.3, 1),
            background_color=self.theme_manager.get_color("error"),
        )
        back_button.bind(on_release=self.go_back)
        title_layout.add_widget(back_button)

        self.title_label = Label(
            text="新增鬧鐘",
            font_size=32,
            bold=True,
            size_hint=(0.4, 1),
            color=self.theme_manager.get_color("text_primary"),
        )
        title_layout.add_widget(self.title_label)

        save_button = Button(
            text="儲存 ✓",
            font_size=24,
            size_hint=(0.3, 1),
            background_color=self.theme_manager.get_color("success"),
        )
        save_button.bind(on_release=self.save_alarm)
        title_layout.add_widget(save_button)

        main_layout.add_widget(title_layout)

        # 表單區域 (ScrollView)
        scroll_view = ScrollView(size_hint=(1, 0.92))
        form_layout = BoxLayout(
            orientation="vertical", size_hint_y=None, padding=10, spacing=20
        )
        form_layout.bind(minimum_height=form_layout.setter("height"))

        # 時間選擇
        time_section = self._create_section("時間", size_hint_y=None, height=120)
        time_input_layout = BoxLayout(orientation="horizontal", spacing=10, size_hint_y=None, height=60)

        self.hour_input = Spinner(
            text="07",
            values=[f"{h:02d}" for h in range(24)],
            font_size=32,
            size_hint=(0.4, 1),
        )
        time_input_layout.add_widget(self.hour_input)

        colon_label = Label(text=":", font_size=36, size_hint=(0.2, 1))
        time_input_layout.add_widget(colon_label)

        self.minute_input = Spinner(
            text="00",
            values=[f"{m:02d}" for m in range(0, 60, 5)],  # 5 分鐘間隔
            font_size=32,
            size_hint=(0.4, 1),
        )
        time_input_layout.add_widget(self.minute_input)

        time_section.add_widget(time_input_layout)
        form_layout.add_widget(time_section)

        # 標籤
        label_section = self._create_section("標籤", size_hint_y=None, height=120)
        self.label_input = TextInput(
            text="鬧鐘",
            font_size=24,
            multiline=False,
            size_hint_y=None,
            height=50,
        )
        label_section.add_widget(self.label_input)
        form_layout.add_widget(label_section)

        # 重複模式
        repeat_section = self._create_section("重複", size_hint_y=None, height=120)
        self.repeat_spinner = Spinner(
            text="單次",
            values=["單次", "每日", "工作日", "週末"],
            font_size=24,
            size_hint_y=None,
            height=50,
        )
        repeat_section.add_widget(self.repeat_spinner)
        form_layout.add_widget(repeat_section)

        # 啟用開關
        enabled_section = self._create_section("啟用", size_hint_y=None, height=100)
        self.enabled_switch = Switch(active=True, size_hint_y=None, height=50)
        enabled_section.add_widget(self.enabled_switch)
        form_layout.add_widget(enabled_section)

        scroll_view.add_widget(form_layout)
        main_layout.add_widget(scroll_view)

        # 設定背景
        self._update_background()

        self.add_widget(main_layout)

        logger.info("AlarmEditScreen 初始化完成")

    def _create_section(self, title: str, **kwargs) -> BoxLayout:
        """
        建立表單區段

        Args:
            title: 區段標題
            **kwargs: BoxLayout 參數

        Returns:
            包含標題的 BoxLayout
        """
        section = BoxLayout(orientation="vertical", spacing=10, **kwargs)

        title_label = Label(
            text=title,
            font_size=26,
            bold=True,
            halign="left",
            valign="middle",
            size_hint_y=None,
            height=40,
            color=self.theme_manager.get_color("text_secondary"),
        )
        title_label.bind(size=title_label.setter("text_size"))
        section.add_widget(title_label)

        return section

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

    def set_alarm(self, alarm_id: str = None) -> None:
        """
        設定要編輯的鬧鐘

        Args:
            alarm_id: 鬧鐘 ID (None 表示新增)
        """
        self.current_alarm_id = alarm_id

        if alarm_id is None:
            # 新增模式
            self.title_label.text = "新增鬧鐘"
            self.hour_input.text = "07"
            self.minute_input.text = "00"
            self.label_input.text = "鬧鐘"
            self.repeat_spinner.text = "單次"
            self.enabled_switch.active = True
        else:
            # 編輯模式
            self.title_label.text = "編輯鬧鐘"
            alarm = self.config_manager.get_alarm(alarm_id)

            if alarm:
                hour, minute = alarm.time.split(":")
                self.hour_input.text = hour
                self.minute_input.text = minute
                self.label_input.text = alarm.label
                self.repeat_spinner.text = self._get_repeat_text(alarm.repeat)
                self.enabled_switch.active = alarm.enabled
            else:
                logger.error(f"鬧鐘 {alarm_id} 不存在")
                self.go_back(None)

    def _get_repeat_text(self, repeat_mode: str) -> str:
        """將 RepeatMode 轉換為顯示文字"""
        repeat_map = {
            "once": "單次",
            "daily": "每日",
            "weekday": "工作日",
            "weekend": "週末",
        }
        return repeat_map.get(repeat_mode, "單次")

    def _get_repeat_mode(self, repeat_text: str) -> str:
        """將顯示文字轉換為 RepeatMode"""
        text_to_mode = {
            "單次": "once",
            "每日": "daily",
            "工作日": "weekday",
            "週末": "weekend",
        }
        return text_to_mode.get(repeat_text, "once")

    def save_alarm(self, instance) -> None:
        """儲存鬧鐘"""
        try:
            # 取得表單資料
            time_str = f"{self.hour_input.text}:{self.minute_input.text}"
            label = self.label_input.text.strip() or "鬧鐘"
            repeat = self._get_repeat_mode(self.repeat_spinner.text)
            enabled = self.enabled_switch.active

            if self.current_alarm_id is None:
                # 新增鬧鐘
                alarm = Alarm(
                    time=time_str,
                    label=label,
                    repeat=RepeatMode(repeat),
                    enabled=enabled,
                )
                self.config_manager.create_alarm(alarm)
                logger.info(f"新增鬧鐘: {time_str} ({label})")
            else:
                # 更新鬧鐘
                self.config_manager.update_alarm(
                    self.current_alarm_id,
                    time=time_str,
                    label=label,
                    repeat=RepeatMode(repeat),
                    enabled=enabled,
                )
                logger.info(f"更新鬧鐘: {self.current_alarm_id}")

            # 返回列表畫面
            self.manager.current = "alarm_list"

        except Exception as e:
            logger.error(f"儲存鬧鐘失敗: {e}", exc_info=True)
            # TODO: 顯示錯誤訊息給使用者

    def go_back(self, instance) -> None:
        """返回列表畫面"""
        logger.info("取消編輯,返回列表畫面")
        self.manager.current = "alarm_list"

    def on_enter(self, *args) -> None:
        """進入畫面時的回調"""
        logger.debug(f"進入 AlarmEditScreen (alarm_id: {self.current_alarm_id})")

    def on_leave(self, *args) -> None:
        """離開畫面時的回調"""
        logger.debug("離開 AlarmEditScreen")
