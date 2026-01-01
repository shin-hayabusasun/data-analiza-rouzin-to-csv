@echo off
chcp 65001 > nul
REM 全CSVファイルから全利用者のデータを自動送信するバッチファイル

echo ================================
echo 一括データ送信ツール
echo ================================
echo.
echo このツールは、指定されたフォルダ内のCSVファイルから
echo 全利用者のデータを自動的に読み込み、APIに送信します。
echo.
echo 対応ファイル:
echo   - バイタル.csv / *_バイタル_*.csv
echo   - 処置予定.csv / *_処置予定_*.csv
echo   - 食事.csv / *_食事_*.csv
echo   - 水分.csv / *_水分_*.csv
echo   - 体重.csv / *_体重_*.csv
echo   - 排泄.csv / *_排泄_*.csv
echo   - 服薬.csv / *_服薬_*.csv
echo   - *_ケア実績_*.csv (treatment_record)
echo   - *_ケア予定実績_*.csv (care_schedule)
echo   その他
echo.
echo ※複数のファイルを自動統合します
echo ※結果は send_results.csv に保存されます
echo.
echo ================================
echo.

REM Pythonスクリプトを実行（対話モード）
python send_all_data.py

echo.
echo ================================
echo 処理が完了しました
echo ================================
echo.
pause

