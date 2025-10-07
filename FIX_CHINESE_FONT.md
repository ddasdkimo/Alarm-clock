# 中文字型顯示修復指南

## 問題

UI 中中文顯示為方塊或亂碼。

## 解決方案

### 方式 1: 安裝 Noto CJK 字型 (推薦)

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install fonts-noto-cjk

# 驗證安裝
ls /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc
```

### 方式 2: 安裝文泉驛字型

```bash
# Ubuntu/Debian
sudo apt install fonts-wqy-microhei

# 驗證安裝
ls /usr/share/fonts/truetype/wqy/wqy-microhei.ttc
```

### 方式 3: 安裝 AR PL UMing 字型

```bash
# Ubuntu/Debian
sudo apt install fonts-arphic-uming

# 驗證安裝
ls /usr/share/fonts/truetype/arphic/uming.ttc
```

## 安裝後

重新啟動應用程式:

```bash
python3 src/main.py --dev
```

應用程式會自動偵測並載入系統中文字型。

## 已修復的問題

✅ 1. **顯示秒數**: 時鐘現在顯示 HH:MM:SS 格式
✅ 2. **中文字型支援**: 自動載入系統中文字型
✅ 3. **中文文字**: 所有 UI 文字恢復為繁體中文

## 支援的中文字型 (按優先順序)

應用程式會依序嘗試以下字型:

1. Noto Sans CJK Regular (Ubuntu/Debian)
2. AR PL UMing (Ubuntu/Debian)
3. 文泉驛微米黑 (Ubuntu/Debian)
4. PingFang (macOS)
5. Arial Unicode (macOS)

## 驗證字型載入

啟動應用程式後,在 console 或日誌中查看:

```
成功載入中文字型: /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc
```

或如果未找到字型:

```
未找到系統中文字型,文字可能顯示為方塊
建議安裝: sudo apt install fonts-noto-cjk
```

## macOS 使用者

macOS 通常已內建中文字型,應該不需要額外安裝。如果仍有問題:

```bash
# 檢查 PingFang 字型
ls /System/Library/Fonts/PingFang.ttc

# 檢查 Arial Unicode
ls /Library/Fonts/"Arial Unicode.ttf"
```

## 測試中文顯示

成功安裝字型後,UI 應該正確顯示:

- ✓ 主畫面按鈕: 「鬧鐘列表」、「設定」
- ✓ 日期顯示: 「2025年10月7日 週一」
- ✓ 下一個鬧鐘: 「⏰ 下一個鬧鐘: 07:00 (早晨鬧鐘)」
- ✓ 鬧鐘列表: 「單次」、「每日」、「工作日」、「週末」
- ✓ 所有按鈕與標籤文字
