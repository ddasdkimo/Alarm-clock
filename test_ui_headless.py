#!/usr/bin/env python3
"""
無頭測試模式 - 驗證 UI 模組可正常匯入

在無顯示環境下測試 UI 程式碼結構。
"""

import sys
from pathlib import Path

# 設定專案根目錄
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("=" * 60)
print("  AlarmClock UI 無頭測試")
print("=" * 60)
print()

# 測試基礎模組
print("1. 測試基礎模組匯入...")
try:
    from src.config.models import Alarm, SystemConfig
    from src.config.manager import ConfigManager
    from src.utils.logger import get_logger
    print("   ✓ 基礎模組匯入成功")
except Exception as e:
    print(f"   ✗ 基礎模組匯入失敗: {e}")
    sys.exit(1)

# 測試 ConfigManager
print("\n2. 測試 ConfigManager...")
try:
    config_manager = ConfigManager()
    config = config_manager.load_config()
    print(f"   ✓ 設定載入成功: 版本 {config.version}")

    alarms = config_manager.load_alarms()
    print(f"   ✓ 鬧鐘載入成功: {len(alarms)} 個鬧鐘")
except Exception as e:
    print(f"   ✗ ConfigManager 測試失敗: {e}")
    sys.exit(1)

# 測試建立鬧鐘
print("\n3. 測試建立鬧鐘...")
try:
    from src.config.models import RepeatMode

    test_alarm = Alarm(
        time="07:00",
        label="測試鬧鐘",
        repeat=RepeatMode.DAILY,
        enabled=True
    )

    config_manager.create_alarm(test_alarm)
    print(f"   ✓ 鬧鐘建立成功: {test_alarm.id}")

    # 驗證鬧鐘已儲存
    loaded_alarms = config_manager.load_alarms()
    if any(a.id == test_alarm.id for a in loaded_alarms):
        print("   ✓ 鬧鐘持久化驗證成功")
    else:
        print("   ✗ 鬧鐘持久化驗證失敗")

    # 清理測試鬧鐘
    config_manager.delete_alarm(test_alarm.id)
    print("   ✓ 測試鬧鐘已清理")

except Exception as e:
    print(f"   ✗ 鬧鐘建立測試失敗: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 測試 UI 模組結構 (不啟動 Kivy)
print("\n4. 測試 UI 模組結構...")
try:
    # 檢查檔案存在
    ui_files = [
        "src/ui/themes/theme_manager.py",
        "src/ui/widgets/clock_widget.py",
        "src/ui/screens/clock_screen.py",
        "src/ui/screens/alarm_list_screen.py",
        "src/ui/screens/alarm_edit_screen.py",
        "src/ui/app.py"
    ]

    for file in ui_files:
        if Path(file).exists():
            print(f"   ✓ {file}")
        else:
            print(f"   ✗ {file} 不存在")

except Exception as e:
    print(f"   ✗ UI 模組檢查失敗: {e}")

# 測試資料檔案
print("\n5. 檢查資料檔案...")
try:
    config_path = Path("data/config.json")
    alarms_path = Path("data/alarms.json")

    if config_path.exists():
        print(f"   ✓ config.json 存在 ({config_path.stat().st_size} bytes)")
    else:
        print("   ✗ config.json 不存在")

    if alarms_path.exists():
        print(f"   ✓ alarms.json 存在 ({alarms_path.stat().st_size} bytes)")
    else:
        print("   ✗ alarms.json 不存在")

except Exception as e:
    print(f"   ✗ 資料檔案檢查失敗: {e}")

print()
print("=" * 60)
print("  測試完成!")
print("=" * 60)
print()
print("📝 注意事項:")
print("  - UI 實際運行需要有 X11 顯示環境")
print("  - 在本地機器或 VNC 環境中執行:")
print("    python3 src/main.py --dev")
print()
print("📖 詳細說明請參閱: UI_TEST_GUIDE.md")
print()
