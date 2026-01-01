"""
CSVファイルからデータ分析APIリクエストを読み込み、APIに送信するスクリプト
各行のapiRequestをそのままAPIに送信し、結果をCSVに保存します。
"""

import csv
import json
import requests
import sys
import os
from datetime import datetime
from typing import Dict, List
from concurrent.futures import ThreadPoolExecutor, as_completed


class DataAnalysisSender:
    """データ分析APIにリクエストを送信するクラス"""
    
    def __init__(self, url: str, api_key: str, output_file: str = 'data_analysis_results.csv'):
        """
        初期化
        
        Args:
            url: APIのURL
            api_key: APIキー
            output_file: 出力CSVファイル名
        """
        self.url = url
        self.api_key = api_key
        self.output_file = output_file
        self.headers = {
            "Content-Type": "application/json; charset=utf-8",
            "X-API-Key": self.api_key
        }
        self.results = []  # 結果を格納するリスト
        self.pivot_results = {}  # ピボット形式の結果: {name: {type: analysis}}
    
    def detect_encoding(self, file_path: str) -> str:
        """
        ファイルのエンコーディングを自動検出
        
        Args:
            file_path: ファイルパス
            
        Returns:
            検出されたエンコーディング
        """
        encodings = ['utf-8-sig', 'utf-8', 'cp932', 'shift_jis', 'latin-1']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    f.read(1024)  # 最初の1024文字を読んでテスト
                return encoding
            except UnicodeDecodeError:
                continue
        
        # どのエンコーディングも失敗した場合はデフォルトを返す
        return 'utf-8-sig'
    
    def read_csv(self, csv_file: str) -> List[Dict]:
        """
        CSVファイルを読み込み
        
        Args:
            csv_file: CSVファイルパス
            
        Returns:
            レコードのリスト
        """
        # CSVフィールドサイズの制限を緩和（大きなJSONを扱うため）
        csv.field_size_limit(10485760)  # 10MB
        
        records = []
        
        try:
            # エンコーディングを自動検出
            encoding = self.detect_encoding(csv_file)
            
            with open(csv_file, 'r', encoding=encoding) as f:
                reader = csv.DictReader(f)
                
                for row in reader:
                    records.append(row)
            
            return records
        
        except Exception as e:
            print(f"✗ エラー: CSVファイルの読み込みに失敗しました: {str(e)}")
            return []
    
    def send_request(self, name: str, data_type: str, api_request: str) -> Dict:
        """
        APIリクエストを送信
        
        Args:
            name: 利用者名
            data_type: データタイプ
            api_request: APIリクエスト（JSON文字列）
            
        Returns:
            結果の辞書
        """
        result = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'name': name,
            'type': data_type,
            'status': 'pending',
            'status_code': None,
            'message': '',
            'request_body': '',
            'response_body': '',
            'analysis': ''
        }
        
        try:
            # JSONをパース（エスケープ解除）
            try:
                request_data = json.loads(api_request)
            except json.JSONDecodeError as e:
                result['status'] = 'error'
                result['message'] = f'JSON解析エラー: {str(e)}'
                result['request_body'] = api_request[:500] if len(api_request) > 500 else api_request
                return result
            
            # JSONに再変換（日本語をエスケープしない）
            json_data = json.dumps(request_data, ensure_ascii=False, indent=2)
            
            # リクエストボディを全文記録
            result['request_body'] = json_data
            
            # リクエスト送信
            response = requests.post(
                self.url,
                headers=self.headers,
                data=json_data.encode('utf-8'),
                timeout=300  # タイムアウト300秒（5分）
            )
            
            result['status_code'] = response.status_code
            
            if response.status_code == 200:
                result['status'] = 'success'
                result['message'] = 'OK'
                
                # レスポンスボディを取得
                try:
                    response_json = response.json()
                    response_str = json.dumps(response_json, ensure_ascii=False, indent=2)
                    
                    # レスポンスボディを全文記録
                    result['response_body'] = response_str
                    
                    # analysisフィールドを抽出（全文）
                    if 'analysis' in response_json:
                        result['analysis'] = str(response_json['analysis'])
                except:
                    result['response_body'] = response.text
            else:
                result['status'] = 'error'
                result['message'] = f'HTTP {response.status_code}'
                
                # エラーメッセージを取得
                try:
                    error_body = response.json()
                    error_str = json.dumps(error_body, ensure_ascii=False)
                    result['response_body'] = error_str
                    
                    if 'message' in error_body:
                        result['message'] += f': {error_body["message"]}'
                except:
                    result['response_body'] = response.text
        
        except requests.exceptions.Timeout:
            result['status'] = 'error'
            result['message'] = 'タイムアウト: APIが300秒（5分）以内に応答しませんでした'
        
        except requests.exceptions.RequestException as e:
            result['status'] = 'error'
            result['message'] = f'リクエストエラー: {str(e)}'
        
        except Exception as e:
            result['status'] = 'error'
            result['message'] = f'予期しないエラー: {str(e)}'
        
        return result
    
    def process_csv(self, csv_file: str) -> List[Dict]:
        """
        CSVファイルを処理し、全レコードを送信
        
        Args:
            csv_file: CSVファイルパス
            
        Returns:
            結果のリスト
        """
        print("=" * 60)
        print("データ分析API - 一括送信ツール")
        print("=" * 60)
        print()
        
        # CSVファイルを読み込み
        print(f"📁 CSVファイルを読み込んでいます: {os.path.basename(csv_file)}")
        records = self.read_csv(csv_file)
        
        if not records:
            print("✗ エラー: レコードが見つかりませんでした")
            return []
        
        print(f"✓ {len(records)}件のレコードを読み込みました")
        print()
        
        # ユーザー確認
        response = input(f"送信を開始しますか？ (y/N): ").strip().lower()
        if response not in ['y', 'yes']:
            print("キャンセルしました")
            return []
        
        print()
        print("=" * 60)
        print("送信を開始します...")
        print("=" * 60)
        print()
        
        # 出力CSVファイルを初期化
        self.init_csv_file()
        
        # 並列処理で各レコードを処理
        max_workers = 5  # 同時実行数（必要に応じて変更可能: 1-10程度を推奨）
        completed_count = 0
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # タスクを送信
            future_to_record = {}
            for idx, record in enumerate(records, 1):
                name = record.get('name', '').strip()
                data_type = record.get('type', '').strip()
                api_request = record.get('apiRequest', '').strip()
                
                if not name:
                    print(f"[{idx}/{len(records)}] ⚠️  スキップ: 名前が空です")
                    continue
                
                if not api_request:
                    print(f"[{idx}/{len(records)}] ⚠️  スキップ ({name}): apiRequestが空です")
                    continue
                
                # 非同期でAPIリクエストを送信
                future = executor.submit(self.send_request, name, data_type, api_request)
                future_to_record[future] = (idx, name, data_type)
            
            # 完了したタスクを処理
            for future in as_completed(future_to_record):
                idx, name, data_type = future_to_record[future]
                completed_count += 1
                
                try:
                    result = future.result()
                    self.results.append(result)
                    
                    # ピボット形式の結果に追加
                    if name not in self.pivot_results:
                        self.pivot_results[name] = {}
                    
                    # analysisを取得
                    analysis_text = result.get('analysis', '')
                    self.pivot_results[name][data_type] = analysis_text
                    
                    # CSV即座に更新
                    self.update_csv_file()
                    
                    # 結果表示
                    if result['status'] == 'success':
                        print(f"[{completed_count}/{len(future_to_record)}] ✓ 成功: {name} ({data_type})")
                    else:
                        print(f"[{completed_count}/{len(future_to_record)}] ✗ 失敗: {name} ({data_type}) - {result['message']}")
                
                except Exception as e:
                    print(f"[{completed_count}/{len(future_to_record)}] ✗ エラー: {name} ({data_type}) - {str(e)}")
        
        print()
        return self.results
    
    def init_csv_file(self):
        """
        出力CSVファイルを初期化（ヘッダーのみ作成）
        """
        try:
            # 列名を定義（固定）
            column_names = [
                '名前', 'treatment_plan', 'vital', 'care_schedule', 'meal', 
                'water', 'eye_drops', 'medication', 'excretion', 'weight', 
                'bathing', 'treatment_record', 'incident', 'sleep'
            ]
            
            with open(self.output_file, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(column_names)
            
            print(f"📝 出力CSVファイルを初期化しました: {self.output_file}")
            print(f"   処理中でもこのファイルを開いて進捗を確認できます")
            print()
            
        except Exception as e:
            print(f"✗ エラー: CSVファイルの初期化に失敗しました: {str(e)}")
    
    def update_csv_file(self):
        """
        ピボット形式のCSVファイルを更新（現在の結果で上書き）
        各リクエスト完了時に呼び出される
        """
        if not self.pivot_results:
            return
        
        try:
            # 列名を定義（固定）
            column_names = [
                '名前', 'treatment_plan', 'vital', 'care_schedule', 'meal', 
                'water', 'eye_drops', 'medication', 'excretion', 'weight', 
                'bathing', 'treatment_record', 'incident', 'sleep'
            ]
            
            with open(self.output_file, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.writer(f)
                
                # ヘッダー行を書き込み
                writer.writerow(column_names)
                
                # 各名前ごとに行を作成
                for name in sorted(self.pivot_results.keys()):
                    row = [name]  # 最初の列は名前
                    
                    # 各データタイプの列を追加
                    for col_name in column_names[1:]:  # '名前'以外の列
                        analysis = self.pivot_results[name].get(col_name, '')
                        row.append(analysis)
                    
                    writer.writerow(row)
            
        except Exception as e:
            print(f"  ⚠️  CSV更新エラー: {str(e)}")
    
    def save_results_to_csv(self):
        """
        結果をピボット形式のCSVファイルに保存（最終保存）
        """
        if not self.pivot_results:
            print("保存する結果がありません")
            return
        
        # 最終的な保存（update_csv_fileと同じ処理）
        self.update_csv_file()
        
        print(f"✓ 結果を保存しました: {self.output_file}")
        print(f"  📊 {len(self.pivot_results)}名のデータをピボット形式で保存")


def main():
    """メイン処理"""
    
    # 設定
    url = 'https://dev.charmcc-nttdxpn.com/webhook/1dc417fd-c674-4244-9a9b-4a26f4d466e2'
    api_key = 'api-key-oijasdfioa!721334ASDFA'
    
    print()
    print("=" * 60)
    print("データ分析API - 一括送信ツール")
    print("=" * 60)
    print()
    print("CSVファイルのパスを入力してください。")
    print()
    print("例:")
    print("  C:\\Users\\user\\Documents\\data_analysis.csv")
    print("  .\\data_analysis.csv")
    print()
    
    # CSVファイルパスの入力
    while True:
        csv_file = input("CSVファイルパス: ").strip()
        
        # クォートを削除（ドラッグ&ドロップ対応）
        csv_file = csv_file.strip('"').strip("'")
        
        if not csv_file:
            print("  ✗ ファイルパスを入力してください")
            continue
        
        # パスの存在確認
        if not os.path.exists(csv_file):
            print(f"  ✗ エラー: ファイルが見つかりません: {csv_file}")
            retry = input("  別のパスを入力しますか？ (y/N): ").strip().lower()
            if retry not in ['y', 'yes']:
                print("キャンセルしました")
                sys.exit(1)
            continue
        
        if not os.path.isfile(csv_file):
            print(f"  ✗ エラー: 指定されたパスはファイルではありません: {csv_file}")
            retry = input("  別のパスを入力しますか？ (y/N): ").strip().lower()
            if retry not in ['y', 'yes']:
                print("キャンセルしました")
                sys.exit(1)
            continue
        
        # 絶対パスに変換
        csv_file = os.path.abspath(csv_file)
        print(f"  ✓ ファイルを確認しました: {csv_file}")
        print()
        break
    
    # データ分析API送信処理
    output_file = 'data_analysis_results.csv'
    sender = DataAnalysisSender(url, api_key, output_file)
    results = sender.process_csv(csv_file)
    
    if results:
        print()
        print("=" * 60)
        print("📊 結果サマリー")
        print("=" * 60)
        
        # 統計を集計
        total = len(results)
        success = sum(1 for r in results if r['status'] == 'success')
        error = sum(1 for r in results if r['status'] == 'error')
        
        print(f"  総リクエスト数: {total}")
        print(f"  ✓ 成功: {success}")
        print(f"  ✗ 失敗: {error}")
        print()
        
        # 結果をCSVに保存
        sender.save_results_to_csv()
        print()
        
        if error > 0:
            print("⚠️  一部のリクエストが失敗しました。詳細は data_analysis_results.csv を確認してください。")
            sys.exit(1)
        else:
            print("✓ すべてのリクエストが正常に完了しました")
            sys.exit(0)
    else:
        sys.exit(1)


if __name__ == '__main__':
    main()

