@echo off
chcp 65001 > nul
REM CSVデータを送信するバッチファイル（対話モード）

echo.
REM Pythonスクリプトを対話モードで実行
python send_csv_to_webhook.py

echo.
pause

