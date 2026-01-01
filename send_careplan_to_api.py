"""
CSVファイルからケアプランデータを読み込み、APIに送信するスクリプト
各行のデータをケアプラン作成APIに送信し、結果をCSVに保存します。
"""

import csv
import json
import requests
import sys
import os
from datetime import datetime
from typing import Dict, List, Optional


class CarePlanSender:
    """ケアプランデータをAPIに送信するクラス"""
    
    def __init__(self, url: str, api_key: str):
        """
        初期化
        
        Args:
            url: APIのURL
            api_key: APIキー
        """
        self.url = url
        self.api_key = api_key
        self.headers = {
            "Content-Type": "application/json; charset=utf-8",
            "X-API-Key": self.api_key
        }
        self.results = []  # 結果を格納するリスト
    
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
    
    def build_request_body(self, record: Dict) -> Dict:
        """
        CSVレコードからAPIリクエストボディを構築
        
        Args:
            record: CSVの1行のデータ
            
        Returns:
            APIリクエストボディ
        """
        # raw_dataのマッピング（CSVの列名 → APIのキー）
        raw_data_keys = [
            'vital', 'treatment_record', 'treatment_plan', 'meal', 'water',
            'weight', 'eye_drops', 'bathing', 'excretion', 'medication', 'sleep',
            'care_schedule', 'incident'
        ]
        
        raw_data = {}
        for key in raw_data_keys:
            value = record.get(key, '').strip()
            if value:  # 空でない場合のみ追加
                raw_data[key] = value
        
        # previous_care_plan, this_time_care_assessment, this_time_life_assessment を取得
        previous_care_plan = record.get('前回ケアプラン:previous_care_plan', '').strip()
        this_time_care_assessment = record.get('今回ケアアセスメントまとめ:this_time_care_assessment', '').strip()
        this_time_life_assessment = record.get('今回生活アセスメントまとめ:this_time_life_assessment', '').strip()
        
        # リクエストボディを構築
        request_body = {
            "previous_care_plan": previous_care_plan,
            "this_time_care_assessment": this_time_care_assessment,
            "this_time_life_assessment": this_time_life_assessment,
            "raw_data": raw_data
        }
        
        return request_body
    
    def send_request(self, name: str, record: Dict) -> Dict:
        """
        APIリクエストを送信
        
        Args:
            name: 利用者名
            record: CSVレコード
            
        Returns:
            結果の辞書
        """
        result = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'name': name,
            'status': 'pending',
            'status_code': None,
            'message': '',
            'request_body': '',
            'response_body': ''
        }
        
        try:
            # リクエストボディを構築
            request_body = self.build_request_body(record)
            
            # JSONに変換（日本語をエスケープしない）
            json_data = json.dumps(request_body, ensure_ascii=False, indent=2)
            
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
        print("ケアプラン作成 - 一括送信ツール")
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
        
        # 各レコードを処理
        for idx, record in enumerate(records, 1):
            name = record.get('名前', '').strip()
            if not name:
                print(f"[{idx}/{len(records)}] ⚠️  スキップ: 名前が空です")
                continue
            
            print(f"[{idx}/{len(records)}] 処理中: {name}")
            
            # APIリクエスト送信
            result = self.send_request(name, record)
            self.results.append(result)
            
            # 結果表示
            if result['status'] == 'success':
                print(f"  ✓ 成功")
            else:
                print(f"  ✗ 失敗: {result['message']}")
            
            print()
        
        return self.results
    
    def save_results_to_csv(self, output_file: str = 'careplan_results.csv'):
        """
        結果をCSVファイルに保存
        
        Args:
            output_file: 出力ファイル名
        """
        if not self.results:
            print("保存する結果がありません")
            return
        
        try:
            with open(output_file, 'w', encoding='utf-8-sig', newline='') as f:
                fieldnames = ['timestamp', 'name', 'status', 'status_code', 
                              'message', 'request_body', 'response_body']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                
                writer.writeheader()
                writer.writerows(self.results)
            
            print(f"✓ 結果を保存しました: {output_file}")
            
        except Exception as e:
            print(f"✗ エラー: 結果の保存に失敗しました: {str(e)}")


def main():
    """メイン処理"""
    
    # 設定
    url = 'https://dev.charmcc-nttdxpn.com/webhook/9be2bbf6-8f7e-4b57-b9b6-45c2c6ed6250'
    api_key = 'api-key-oijasdfioa!721334ASDFA'
    
    print()
    print("=" * 60)
    print("ケアプラン作成 - 一括送信ツール")
    print("=" * 60)
    print()
    print("CSVファイルのパスを入力してください。")
    print()
    print("例:")
    print("  C:\\Users\\user\\Documents\\careplan_data.csv")
    print("  .\\careplan_data.csv")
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
    
    # ケアプラン送信処理
    sender = CarePlanSender(url, api_key)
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
            print("⚠️  一部のリクエストが失敗しました。詳細は careplan_results.csv を確認してください。")
            sys.exit(1)
        else:
            print("✓ すべてのリクエストが正常に完了しました")
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == '__main__':
    main()
