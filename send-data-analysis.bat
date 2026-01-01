@echo off
chcp 65001 > nul
setlocal

echo ================================
echo データ分析API - 一括送信ツール
echo ================================
echo.
echo このツールは、CSVファイルからAPIリクエストデータを読み込み、
echo データ分析APIに一括送信します。
echo.
echo 必要なもの:
echo   - Python 3.7以上
echo   - requestsライブラリ (pip install requests)
echo.
echo CSVファイルの形式:
echo   列: name, type, apiRequest
echo   ※ apiRequestにはJSON形式のリクエストデータを記載
echo.
pause

python send_data_analysis.py

echo.
echo ================================
echo 処理が完了しました
echo ================================
pause

