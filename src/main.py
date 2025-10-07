"""
AlarmClock Embedded Edition - 主入口

協調 Kivy UI 與 FastAPI Web 伺服器的啟動與生命週期管理。
符合憲章原則 8 (Deterministic Boot) 與原則 14 (24/7 Reliability)。
"""

import os
import sys
import argparse
import signal
import asyncio
from pathlib import Path
from typing import Optional

# 禁用 Kivy 的參數解析 (必須在 import kivy 之前)
os.environ['KIVY_NO_ARGS'] = '1'

# 設定專案根目錄到 Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.utils.logger import init_logger, get_logger, shutdown_logger
from src.utils.exceptions import SystemInitializationError, SystemShutdownError
from src.config.manager import ConfigManager


class AlarmClockApp:
    """鬧鐘應用程式主類別"""

    def __init__(self, dev_mode: bool = False, data_dir: str = "data"):
        """
        初始化應用程式

        Args:
            dev_mode: 開發模式 (啟用詳細日誌、視窗模式)
            data_dir: 資料目錄路徑
        """
        self.dev_mode = dev_mode
        self.data_dir = Path(data_dir)
        self.logger: Optional[object] = None
        self.config_manager: Optional[ConfigManager] = None

        # 子系統參考
        self.ui_app = None
        self.web_server = None
        self.alarm_scheduler = None

        # 關閉標誌
        self._shutdown_requested = False

    def initialize(self) -> None:
        """
        初始化系統

        步驟:
        1. 初始化日誌系統
        2. 載入設定檔
        3. 驗證資料目錄
        4. 初始化各子系統

        Raises:
            SystemInitializationError: 初始化失敗
        """
        try:
            # 1. 初始化日誌系統
            log_level = "DEBUG" if self.dev_mode else "INFO"
            init_logger(
                log_dir=str(self.data_dir / "logs"),
                log_level=log_level,
                console_output=True,
            )
            self.logger = get_logger(__name__)
            self.logger.info("=" * 60)
            self.logger.info("AlarmClock Embedded Edition 啟動中...")
            self.logger.info(f"開發模式: {self.dev_mode}")
            self.logger.info("=" * 60)

            # 2. 載入設定檔
            self.logger.info("載入設定檔...")
            self.config_manager = ConfigManager(data_dir=str(self.data_dir))
            config = self.config_manager.load_config()
            self.logger.info(f"系統設定: 版本 {config.version}, 主題 {config.theme}")

            # 3. 驗證資料目錄結構
            self._verify_data_directories()

            # 4. 註冊信號處理器 (優雅關閉)
            self._register_signal_handlers()

            self.logger.info("系統初始化完成")

        except Exception as e:
            if self.logger:
                self.logger.error(f"系統初始化失敗: {e}", exc_info=True)
            raise SystemInitializationError(str(e))

    def _verify_data_directories(self) -> None:
        """驗證並建立必要的資料目錄"""
        required_dirs = [
            self.data_dir / "audio" / "default",
            self.data_dir / "audio" / "custom",
            self.data_dir / "logs",
        ]

        for dir_path in required_dirs:
            if not dir_path.exists():
                self.logger.warning(f"目錄不存在,正在建立: {dir_path}")
                dir_path.mkdir(parents=True, exist_ok=True)

    def _register_signal_handlers(self) -> None:
        """註冊系統信號處理器 (SIGINT, SIGTERM)"""
        def signal_handler(signum, frame):
            self.logger.info(f"收到信號 {signum},準備關閉應用程式...")
            self._shutdown_requested = True
            self.shutdown()
            sys.exit(0)

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

    def run(self) -> None:
        """
        啟動應用程式

        在開發模式下,分離啟動 UI 與 Web 伺服器。
        在生產模式下,嵌入式運行所有服務。
        """
        try:
            self.logger.info("啟動應用程式子系統...")

            if self.dev_mode:
                self._run_dev_mode()
            else:
                self._run_production_mode()

        except KeyboardInterrupt:
            self.logger.info("使用者中斷,正在關閉...")
            self.shutdown()
        except Exception as e:
            self.logger.error(f"應用程式執行失敗: {e}", exc_info=True)
            self.shutdown()
            raise

    def _run_dev_mode(self) -> None:
        """開發模式: 視窗 UI + 詳細日誌"""
        self.logger.info("開發模式: 啟動視窗 UI (800x600)")

        try:
            from src.ui.app import run_kivy_app
            run_kivy_app(fullscreen=False)
        except ImportError as e:
            self.logger.error(f"Kivy 未安裝或匯入失敗: {e}")
            self.logger.info("請執行: pip install -r requirements.txt")
            self.logger.info("按 Ctrl+C 停止應用程式")

            # 暫時保持執行
            try:
                while not self._shutdown_requested:
                    import time
                    time.sleep(1)
            except KeyboardInterrupt:
                pass

    def _run_production_mode(self) -> None:
        """生產模式: 全螢幕 UI + 嵌入式 Web 伺服器"""
        self.logger.info("生產模式: 啟動全螢幕 UI + Web 伺服器")

        try:
            # TODO: 完整實作
            # 1. 啟動 Alarm Scheduler (背景執行緒)
            # 2. 啟動 Web Server (背景執行緒)
            # 3. 啟動 Kivy UI (主執行緒)

            from src.ui.app import run_kivy_app
            run_kivy_app(fullscreen=True)
        except ImportError as e:
            self.logger.error(f"Kivy 未安裝或匯入失敗: {e}")
            self.logger.info("請執行: pip install -r requirements.txt")

            # 暫時保持執行
            try:
                while not self._shutdown_requested:
                    import time
                    time.sleep(1)
            except KeyboardInterrupt:
                pass

    def shutdown(self) -> None:
        """
        優雅關閉應用程式

        步驟:
        1. 停止鬧鐘排程器
        2. 停止 Web 伺服器
        3. 關閉 UI
        4. 儲存設定
        5. 關閉日誌系統
        """
        if self._shutdown_requested:
            return

        self._shutdown_requested = True

        try:
            self.logger.info("=" * 60)
            self.logger.info("開始關閉應用程式...")
            self.logger.info("=" * 60)

            # TODO: 停止各子系統
            # if self.alarm_scheduler:
            #     self.alarm_scheduler.stop()
            # if self.web_server:
            #     self.web_server.stop()
            # if self.ui_app:
            #     self.ui_app.stop()

            self.logger.info("所有子系統已停止")

            # 儲存設定
            if self.config_manager:
                self.logger.info("儲存設定...")
                # 設定會在修改時自動儲存,這裡不需額外操作

            self.logger.info("應用程式已關閉")

            # 關閉日誌系統
            shutdown_logger()

        except Exception as e:
            print(f"關閉應用程式時發生錯誤: {e}", file=sys.stderr)
            raise SystemShutdownError(str(e))


# ============================================================================
# CLI Entry Point
# ============================================================================


def parse_arguments():
    """解析命令列參數"""
    parser = argparse.ArgumentParser(
        description="AlarmClock Embedded Edition - 全螢幕嵌入式鬧鐘應用程式",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
範例:
  # 開發模式 (視窗 UI, 詳細日誌)
  python src/main.py --dev

  # 生產模式 (全螢幕)
  python src/main.py

  # 指定資料目錄
  python src/main.py --data-dir /path/to/data
        """,
    )

    parser.add_argument(
        "--dev",
        action="store_true",
        help="開發模式 (視窗 UI, 詳細日誌)",
    )

    parser.add_argument(
        "--data-dir",
        type=str,
        default="data",
        help="資料目錄路徑 (預設: data)",
    )

    parser.add_argument(
        "--version",
        action="version",
        version="AlarmClock Embedded Edition 1.0.0",
    )

    return parser.parse_args()


def main():
    """主函式"""
    args = parse_arguments()

    app = AlarmClockApp(dev_mode=args.dev, data_dir=args.data_dir)

    try:
        app.initialize()
        app.run()
    except SystemInitializationError as e:
        print(f"初始化失敗: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n使用者中斷")
        app.shutdown()
        sys.exit(0)
    except Exception as e:
        print(f"應用程式執行失敗: {e}", file=sys.stderr)
        app.shutdown()
        sys.exit(1)


if __name__ == "__main__":
    main()
