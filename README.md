# 🐷 養豬外掛 PigFarm MIX

每台筆電點連結下載外掛，雙擊執行，自動開控制面板，連那台筆電自己的雷電模擬器，自動清糞便＋沒飼料自動補雜糧。

## 下載與使用

1. 到本 repo 的 Releases 下載 `PigFarmAgent.exe`。
2. 開雷電模擬器 9，進《PigFarm MIX》豬豬小屋畫面。
3. 雙擊 `PigFarmAgent.exe`，瀏覽器會自動開控制面板 http://127.0.0.1:8765 。
4. 按「開始」。停止按「停止」，關閉外掛視窗即結束。

## 功能

- 每 10 秒檢查一次
- 糞便自動點擊清理，欄杆遮一半也找得到（尖端模板）
- 沒飼料自動補免費雜糧，每次隨機拖到不同位置，補飼料冷卻 20 秒
- 面板顯示糞便／飼料數量、遊戲即時畫面、紀錄

## 說明

GitHub 只負責放下載；外掛在每台筆電本機執行，連該台的雷電 ADB（自動找 `C:\LDPlayer\LDPlayer9\adb.exe`）。exe 由 GitHub Actions 在 Windows 上自動打包（`.github/workflows/build.yml`），推上 main 就會更新 Releases。
