#!/bin/bash
# UI 測試啟動腳本

echo "================================================================"
echo "  AlarmClock Embedded Edition - UI 測試"
echo "================================================================"
echo ""

# 檢查是否在虛擬環境中
if [ -z "$VIRTUAL_ENV" ]; then
    echo "⚠️  未偵測到虛擬環境"
    echo ""
    echo "請先執行以下指令建立虛擬環境:"
    echo "  sudo apt install python3.12-venv  # 安裝 venv 套件"
    echo "  python3 -m venv venv               # 建立虛擬環境"
    echo "  source venv/bin/activate           # 啟用虛擬環境"
    echo "  pip install -r requirements.txt    # 安裝依賴"
    echo ""
    exit 1
fi

echo "✓ 虛擬環境已啟用: $VIRTUAL_ENV"
echo ""

# 檢查 Kivy 是否安裝
python3 -c "import kivy" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  Kivy 未安裝"
    echo ""
    echo "正在安裝依賴..."
    pip install -r requirements.txt
    echo ""
fi

echo "啟動 UI 測試模式 (視窗模式 800x600)..."
echo ""
echo "操作說明:"
echo "  - 點擊「鬧鐘列表」查看所有鬧鐘"
echo "  - 點擊「+ 新增」新增鬧鐘"
echo "  - 可編輯、刪除、啟用/停用鬧鐘"
echo "  - 點擊「← 返回」回到主時鐘畫面"
echo ""
echo "================================================================"
echo ""

# 執行應用程式 (開發模式)
python3 src/main.py --dev

echo ""
echo "UI 測試結束"
