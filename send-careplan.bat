@echo off
chcp 65001 > nul
setlocal

echo ================================
echo ケアプラン作成 - 一括送信ツール
echo ================================
echo.
echo このツールは、CSVファイルからケアプランデータを読み込み、
echo APIに一括送信します。
echo.
echo 必要なもの:
echo   - Python 3.7以上
echo   - requestsライブラリ (pip install requests)
echo.
echo CSVファイルの形式:
echo   列: 名前, treatment_plan, vital, care_schedule, meal, water, 
echo       eye_drops, medication, excretion, weight, bathing, 
echo       treatment_record, incident, sleep
echo.
pause

python send_careplan_to_api.py

echo.
echo ================================
echo 処理が完了しました
echo ================================
pause
