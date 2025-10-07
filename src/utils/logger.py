"""
Logger 模組 - 統一日誌系統

提供 RotatingFileHandler 日誌記錄,支援檔案輪替與格式化輸出。
符合憲章原則 9 (Modular Observable) 與原則 12 (Fail-Soft)。
"""

import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler
from typing import Optional


class Logger:
    """統一日誌管理器"""

    _loggers: dict[str, logging.Logger] = {}
    _initialized: bool = False

    @classmethod
    def initialize(
        cls,
        log_dir: str = "data/logs",
        log_level: str = "INFO",
        max_size_mb: int = 10,
        backup_count: int = 3,
        console_output: bool = True,
    ) -> None:
        """
        初始化日誌系統

        Args:
            log_dir: 日誌目錄路徑
            log_level: 日誌等級 (DEBUG/INFO/WARNING/ERROR/CRITICAL)
            max_size_mb: 單一日誌檔最大 MB
            backup_count: 日誌備份檔數量
            console_output: 是否同時輸出到 console
        """
        if cls._initialized:
            return

        # 確保日誌目錄存在
        log_path = Path(log_dir)
        log_path.mkdir(parents=True, exist_ok=True)

        # 設定全域日誌等級
        cls.log_level = getattr(logging, log_level.upper(), logging.INFO)
        cls.log_dir = log_path
        cls.max_size_bytes = max_size_mb * 1024 * 1024
        cls.backup_count = backup_count
        cls.console_output = console_output

        cls._initialized = True

    @classmethod
    def get_logger(cls, name: str) -> logging.Logger:
        """
        取得或建立 logger

        Args:
            name: Logger 名稱 (通常使用模組名稱)

        Returns:
            Logger 實例

        Example:
            logger = Logger.get_logger(__name__)
            logger.info("這是一條日誌訊息")
        """
        if not cls._initialized:
            cls.initialize()

        if name in cls._loggers:
            return cls._loggers[name]

        # 建立 logger
        logger = logging.getLogger(name)
        logger.setLevel(cls.log_level)
        logger.propagate = False  # 避免重複輸出

        # 避免重複添加 handler
        if logger.handlers:
            cls._loggers[name] = logger
            return logger

        # 建立格式器
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        # 添加 RotatingFileHandler (應用程式日誌)
        log_file = cls.log_dir / "alarm-clock.log"
        file_handler = RotatingFileHandler(
            filename=log_file,
            maxBytes=cls.max_size_bytes,
            backupCount=cls.backup_count,
            encoding="utf-8"
        )
        file_handler.setLevel(cls.log_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        # 添加錯誤日誌檔 (僅記錄 ERROR 以上)
        error_log_file = cls.log_dir / "error.log"
        error_handler = RotatingFileHandler(
            filename=error_log_file,
            maxBytes=cls.max_size_bytes,
            backupCount=cls.backup_count,
            encoding="utf-8"
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(formatter)
        logger.addHandler(error_handler)

        # 添加 Console Handler (開發用)
        if cls.console_output:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(cls.log_level)
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)

        cls._loggers[name] = logger
        return logger

    @classmethod
    def set_level(cls, level: str) -> None:
        """
        動態調整所有 logger 的等級

        Args:
            level: 日誌等級 (DEBUG/INFO/WARNING/ERROR/CRITICAL)
        """
        new_level = getattr(logging, level.upper(), logging.INFO)
        cls.log_level = new_level

        for logger in cls._loggers.values():
            logger.setLevel(new_level)
            for handler in logger.handlers:
                # 保留 error.log 的 ERROR 等級
                if not isinstance(handler, RotatingFileHandler) or "error.log" not in str(handler.baseFilename):
                    handler.setLevel(new_level)

    @classmethod
    def shutdown(cls) -> None:
        """關閉所有 logger,確保日誌寫入"""
        for logger in cls._loggers.values():
            for handler in logger.handlers:
                handler.close()
                logger.removeHandler(handler)

        cls._loggers.clear()
        cls._initialized = False


# ============================================================================
# 便捷函式
# ============================================================================


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    便捷函式: 取得 logger

    Args:
        name: Logger 名稱 (預設為呼叫模組名稱)

    Returns:
        Logger 實例

    Example:
        from src.utils.logger import get_logger

        logger = get_logger(__name__)
        logger.info("應用程式啟動")
    """
    if name is None:
        # 取得呼叫者的模組名稱
        import inspect
        frame = inspect.currentframe()
        if frame and frame.f_back:
            name = frame.f_back.f_globals.get("__name__", "unknown")
        else:
            name = "unknown"

    return Logger.get_logger(name)


def init_logger(
    log_dir: str = "data/logs",
    log_level: str = "INFO",
    max_size_mb: int = 10,
    backup_count: int = 3,
    console_output: bool = True,
) -> None:
    """
    便捷函式: 初始化日誌系統

    Args:
        log_dir: 日誌目錄路徑
        log_level: 日誌等級
        max_size_mb: 單一日誌檔最大 MB
        backup_count: 日誌備份檔數量
        console_output: 是否輸出到 console
    """
    Logger.initialize(log_dir, log_level, max_size_mb, backup_count, console_output)


def set_log_level(level: str) -> None:
    """
    便捷函式: 動態調整日誌等級

    Args:
        level: 日誌等級 (DEBUG/INFO/WARNING/ERROR/CRITICAL)
    """
    Logger.set_level(level)


def shutdown_logger() -> None:
    """便捷函式: 關閉日誌系統"""
    Logger.shutdown()


# ============================================================================
# 上下文管理器
# ============================================================================


class LogContext:
    """
    日誌上下文管理器 - 用於臨時調整日誌等級

    Example:
        logger = get_logger(__name__)

        with LogContext("DEBUG"):
            logger.debug("這條 debug 訊息會顯示")

        logger.debug("這條不會顯示 (恢復原本等級)")
    """

    def __init__(self, level: str):
        self.new_level = level
        self.old_level: Optional[int] = None

    def __enter__(self):
        self.old_level = Logger.log_level
        set_log_level(self.new_level)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.old_level is not None:
            Logger.set_level(logging.getLevelName(self.old_level))


# ============================================================================
# 裝飾器
# ============================================================================


def log_function_call(logger: Optional[logging.Logger] = None):
    """
    裝飾器: 記錄函式呼叫

    Args:
        logger: Logger 實例 (預設使用函式所在模組的 logger)

    Example:
        @log_function_call()
        def my_function(x, y):
            return x + y
    """
    def decorator(func):
        import functools

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            nonlocal logger
            if logger is None:
                logger = get_logger(func.__module__)

            logger.debug(f"呼叫函式: {func.__name__}(args={args}, kwargs={kwargs})")
            try:
                result = func(*args, **kwargs)
                logger.debug(f"函式 {func.__name__} 執行成功")
                return result
            except Exception as e:
                logger.error(f"函式 {func.__name__} 執行失敗: {e}", exc_info=True)
                raise

        return wrapper
    return decorator


def log_exceptions(logger: Optional[logging.Logger] = None):
    """
    裝飾器: 捕捉並記錄例外

    Args:
        logger: Logger 實例

    Example:
        @log_exceptions()
        def risky_function():
            raise ValueError("出錯了!")
    """
    def decorator(func):
        import functools

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            nonlocal logger
            if logger is None:
                logger = get_logger(func.__module__)

            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.error(
                    f"例外發生於函式 {func.__name__}: {type(e).__name__}: {e}",
                    exc_info=True
                )
                raise

        return wrapper
    return decorator
