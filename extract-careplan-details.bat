@echo off
chcp 65001 > nul
setlocal

echo ================================
echo ケアプラン詳細抽出ツール
echo ================================
echo.
echo このツールは、careplan_results.csvから
echo new_care_planとlong_term_goalsを抽出して、
echo 詳細な列形式のCSVを作成します。
echo.
echo 必要なもの:
echo   - Python 3.7以上
echo   - careplan_results.csv（同じフォルダに配置）
echo.
echo 出力ファイル:
echo   - careplan_details.csv
echo.
pause

python extract_careplan_details.py

echo.
echo ================================
echo 処理が完了しました
echo ================================
pause


