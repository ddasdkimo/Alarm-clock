"""
Kivy App - 主應用程式

整合所有 UI 畫面,管理畫面導航與生命週期。
符合憲章原則 8 (Deterministic Boot)。
"""

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, NoTransition
from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.config import Config
from kivy.resources import resource_add_path
import os

from src.ui.screens.clock_screen import ClockScreen
from src.ui.screens.alarm_list_screen import AlarmListScreen
from src.ui.screens.alarm_edit_screen import AlarmEditScreen
from src.ui.themes.theme_manager import get_theme_manager
from src.config.manager import get_config_manager
from src.utils.logger import get_logger

logger = get_logger(__name__)


def register_fonts():
    """註冊中文字型"""
    # 嘗試找到系統中文字型
    font_paths = [
        # Ubuntu/Debian 常見中文字型路徑
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/arphic/uming.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        # macOS 字型
        "/System/Library/Fonts/PingFang.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
    ]

    font_found = False
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                # 註冊為預設字型
                LabelBase.register(
                    name="Roboto",  # 覆蓋 Kivy 預設字型
                    fn_regular=font_path
                )
                logger.info(f"成功載入中文字型: {font_path}")
                font_found = True
                break
            except Exception as e:
                logger.warning(f"載入字型失敗 {font_path}: {e}")

    if not font_found:
        logger.warning("未找到系統中文字型,文字可能顯示為方塊")
        logger.info("建議安裝: sudo apt install fonts-noto-cjk")

    return font_found


class AlarmClockApp(App):
    """
    鬧鐘應用程式主類別

    管理所有畫面與導航邏輯。
    """

    def __init__(self, fullscreen: bool = False, **kwargs):
        super().__init__(**kwargs)

        self.fullscreen = fullscreen
        self.screen_manager = None
        self.theme_manager = None
        self.config_manager = None

    def build(self):
        """建立 UI"""
        logger.info("建立 Kivy UI...")

        # 註冊中文字型
        register_fonts()

        # 初始化管理器
        self.config_manager = get_config_manager()
        config = self.config_manager.config

        self.theme_manager = get_theme_manager(config.theme)

        # 設定視窗
        if self.fullscreen:
            # 全螢幕模式
            Window.fullscreen = "auto"
            logger.info("全螢幕模式")
        else:
            # 視窗模式 (開發用)
            Window.size = (800, 600)
            logger.info(f"視窗模式: {Window.size}")

        # 設定背景色
        Window.clearcolor = self.theme_manager.get_color("background")

        # 建立 ScreenManager
        self.screen_manager = ScreenManager(transition=NoTransition())

        # 添加所有畫面
        self.screen_manager.add_widget(ClockScreen())
        self.screen_manager.add_widget(AlarmListScreen())
        self.screen_manager.add_widget(AlarmEditScreen())

        # 設定初始畫面
        self.screen_manager.current = "clock"

        logger.info("Kivy UI 建立完成")

        return self.screen_manager

    def on_start(self):
        """應用程式啟動完成"""
        logger.info("AlarmClockApp 啟動完成")

    def on_stop(self):
        """應用程式停止"""
        logger.info("AlarmClockApp 停止中...")

        # 清理資源
        if self.screen_manager:
            for screen in self.screen_manager.screens:
                if hasattr(screen, "cleanup"):
                    screen.cleanup()

        if self.theme_manager:
            self.theme_manager.cleanup()

        logger.info("AlarmClockApp 已停止")


def run_kivy_app(fullscreen: bool = False) -> None:
    """
    執行 Kivy 應用程式

    Args:
        fullscreen: 是否全螢幕模式
    """
    # 設定 Kivy 配置 (必須在 import kivy.app.App 之前)
    Config.set("kivy", "exit_on_escape", "0")  # ESC 不退出
    Config.set("graphics", "multisamples", "0")  # 關閉多重採樣 (避免 OpenGL 問題)

    app = AlarmClockApp(fullscreen=fullscreen)
    app.run()
