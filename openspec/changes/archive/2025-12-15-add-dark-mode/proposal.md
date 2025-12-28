# Change: Add Dark Mode Theme

## Why
目前的應用程式僅支持淺色主題，長時間使用可能造成眼睛疲勞。新增深色模式可以：
- 減少夜間使用時的眼睛負擔
- 節省 OLED 螢幕電量
- 提供更現代的使用體驗

## What Changes
- **NEW**: 主題切換開關 (Light/Dark toggle)
- **MODIFIED**: CSS 樣式改為 CSS 變數 (CSS Variables)
- **NEW**: 深色主題色彩方案
- **MODIFIED**: 所有圖表配色適配深淺主題
- **NEW**: 記住使用者偏好設定 (localStorage)

## Impact
- **Affected specs**: ui-theme (new)
- **Affected code**: 
  - `src/app.py` - CSS 樣式重構 + 主題切換邏輯
- **Performance**: 無影響
- **Breaking Changes**: 無
