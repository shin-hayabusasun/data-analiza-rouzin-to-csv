#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CSVファイルを読み込んでWebhook APIにリクエストを送信するスクリプト
"""

import csv
import json
import requests
from datetime import datetime
from typing import Dict, List, Any, Optional
import argparse
import sys


class WebhookSender:
    """CSVデータをWebhook APIに送信するクラス"""
    
    def __init__(self, webhook_url: str, api_key: str):
        """
        初期化
        
        Args:
            webhook_url: Webhook APIのURL
            api_key: APIキー
        """
        self.webhook_url = webhook_url
        self.api_key = api_key
        self.headers = {
            "Content-Type": "application/json; charset=utf-8",
            "X-API-Key": self.api_key
        }
    
    def read_csv(self, csv_file: str, encoding: str = 'utf-8-sig', 
                 filter_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        CSVファイルを読み込む
        
        Args:
            csv_file: CSVファイルのパス
            encoding: ファイルのエンコーディング (デフォルト: utf-8-sig)
            filter_name: 利用者名でフィルタリング (指定した場合のみフィルタ)
        
        Returns:
            レコードのリスト
        """
        records = []
        total_count = 0
        
        try:
            with open(csv_file, 'r', encoding=encoding) as f:
                # BOMを自動的にスキップするためにutf-8-sigを使用
                reader = csv.DictReader(f)
                
                for row in reader:
                    total_count += 1
                    
                    # 利用者名でフィルタリング
                    if filter_name:
                        user_name = row.get('利用者名', '').strip()
                        if user_name != filter_name.strip():
                            continue
                    
                    # 空の値をNullに変換、数値型の変換
                    processed_row = {}
                    for key, value in row.items():
                        # 空文字列またはNULLをNoneに変換
                        if value == '' or value == 'NULL' or value is None:
                            processed_row[key] = None
                        # 数値型のカラムを判定して変換
                        elif key in ['主', '副', '利用者No', '所属No']:
                            try:
                                processed_row[key] = int(value)
                            except ValueError:
                                processed_row[key] = value
                        else:
                            processed_row[key] = value
                    
                    records.append(processed_row)
            
            if filter_name:
                print(f"✓ CSVファイルを読み込みました: {len(records)}件のレコード（全{total_count}件中、利用者名「{filter_name}」でフィルタ）")
            else:
                print(f"✓ CSVファイルを読み込みました: {len(records)}件のレコード")
            
            return records
            
        except FileNotFoundError:
            print(f"✗ エラー: ファイルが見つかりません: {csv_file}")
            sys.exit(1)
        except Exception as e:
            print(f"✗ エラー: CSVファイルの読み込みに失敗しました: {str(e)}")
            sys.exit(1)
    
    def get_date_range(self, records: List[Dict[str, Any]], date_field: str = '実施日時') -> tuple:
        """
        レコードから日付範囲を取得
        
        Args:
            records: レコードのリスト
            date_field: 日付フィールドの名前
        
        Returns:
            (開始日, 終了日) のタプル (YYYY/MM/DD形式)
        """
        dates = []
        
        for record in records:
            if date_field in record and record[date_field]:
                # "2024-07-01 8:00:00" -> "2024-07-01"
                date_str = record[date_field].split(' ')[0]
                dates.append(date_str)
        
        if dates:
            start_date = min(dates).replace('-', '/')
            end_date = max(dates).replace('-', '/')
            return start_date, end_date
        
        return None, None
    
    def send_to_webhook(self, data_type: str, records: List[Dict[str, Any]], 
                        start_date: Optional[str] = None, 
                        end_date: Optional[str] = None) -> bool:
        """
        Webhook APIにデータを送信
        
        Args:
            data_type: データのタイプ名 (例: "vital", "meal", "water", "bathing")
            records: レコードのリスト
            start_date: 開始日 (YYYY/MM/DD形式、Noneの場合は自動取得)
            end_date: 終了日 (YYYY/MM/DD形式、Noneの場合は自動取得)
        
        Returns:
            送信が成功したかどうか
        """
        # 日付範囲が指定されていない場合は自動取得
        if start_date is None or end_date is None:
            start_date, end_date = self.get_date_range(records)
        
        # リクエストボディを構成
        request_body = {
            "type": data_type,
            "start": start_date,
            "end": end_date,
            "data": json.dumps({"records": records}, ensure_ascii=False)
        }
        
        try:
            print(f"\n--- リクエスト情報 ---")
            print(f"URL: {self.webhook_url}")
            print(f"データタイプ: {data_type}")
            print(f"期間: {start_date} ~ {end_date}")
            print(f"レコード数: {len(records)}件")
            print(f"----------------------\n")
            
            # JSON文字列に変換
            json_body = json.dumps(request_body, ensure_ascii=False)
            
            # UTF-8バイト列に変換して送信
            response = requests.post(
                self.webhook_url,
                headers=self.headers,
                data=json_body.encode('utf-8')
            )
            
            # レスポンスを確認
            response.raise_for_status()
            
            print(f"✓ リクエストが正常に送信されました")
            print(f"ステータスコード: {response.status_code}")
            
            if response.text:
                print(f"レスポンス: {response.text}")
            
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"✗ エラー: リクエストの送信に失敗しました")
            print(f"詳細: {str(e)}")
            
            if hasattr(e, 'response') and e.response is not None:
                print(f"ステータスコード: {e.response.status_code}")
                print(f"レスポンス: {e.response.text}")
            
            return False


def interactive_mode():
    """対話的入力モード"""
    print("=" * 60)
    print("CSV to Webhook 送信ツール - 対話モード")
    print("=" * 60)
    print()
    
    # CSVファイルのパスを入力
    while True:
        csv_file = input("CSVファイルのパス: ").strip()
        if csv_file:
            # クォートを削除（ドラッグ&ドロップ対応）
            csv_file = csv_file.strip('"').strip("'")
            break
        print("  ✗ ファイルパスを入力してください")
    
    # データタイプを文字列で入力
    print()
    print("データタイプを入力してください:")
    print("  例: vital, meal, water, bathing など")
    print("  よく使われるタイプ:")
    print("    - vital   : バイタルデータ")
    print("    - meal    : 食事データ")
    print("    - water   : 水分データ")
    print("    - bathing : 入浴データ")
    print()
    
    while True:
        data_type = input("データタイプ: ").strip()
        if data_type:
            break
        print("  ✗ データタイプを入力してください")
    
    # 利用者名でフィルタリング
    print()
    filter_name = input("利用者名でフィルタしますか？（空Enter=全件送信）: ").strip()
    if filter_name:
        print(f"  → 利用者名「{filter_name}」のデータのみ送信します")
    else:
        print(f"  → 全件送信します")
    
    # 追加オプション
    print()
    use_custom = input("カスタムURLとAPIキーを使用しますか？ (y/N): ").strip().lower()
    
    url = 'https://dev.charmcc-nttdxpn.com/webhook-test/1dc417fd-c674-4244-9a9b-4a26f4d466e2'
    api_key = 'api-key-oijasdfioa!721334ASDFA'
    
    if use_custom == 'y' or use_custom == 'yes':
        url = input("Webhook URL: ").strip() or url
        api_key = input("APIキー: ").strip() or api_key
    
    return {
        'file': csv_file,
        'type': data_type,
        'filter_name': filter_name if filter_name else None,
        'url': url,
        'key': api_key,
        'encoding': 'utf-8-sig',
        'start_date': None,
        'end_date': None
    }


def main():
    """メイン処理"""
    parser = argparse.ArgumentParser(
        description='CSVファイルを読み込んでWebhook APIにリクエストを送信します',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  # 対話モード（引数なしで実行）
  python send_csv_to_webhook.py
  
  # バイタルデータを送信
  python send_csv_to_webhook.py --file バイタル.csv --type vital
  
  # 食事データを送信
  python send_csv_to_webhook.py --file 食事.csv --type meal
  
  # 水分データを送信
  python send_csv_to_webhook.py --file 水分.csv --type water
  
  # 入浴データを送信
  python send_csv_to_webhook.py --file 入浴.csv --type bathing
  
  # 特定の利用者のデータのみ送信（フィルタリング）
  python send_csv_to_webhook.py --file バイタル.csv --type vital --filter-name "津田　康"
  python send_csv_to_webhook.py --file 食事.csv --type meal -n "津田　康"
  
  # カスタムWebhook URLとAPIキーを指定
  python send_csv_to_webhook.py --file data.csv --type custom --url https://example.com/webhook --key your-api-key
        """
    )
    
    parser.add_argument(
        '--file', '-f',
        help='CSVファイルのパス'
    )
    
    parser.add_argument(
        '--type', '-t',
        help='データのタイプ名 (例: vital, meal, water, bathing)'
    )
    
    parser.add_argument(
        '--url', '-u',
        default='https://dev.charmcc-nttdxpn.com/webhook-test/1dc417fd-c674-4244-9a9b-4a26f4d466e2',
        help='Webhook APIのURL (デフォルト: 設定済みURL)'
    )
    
    parser.add_argument(
        '--key', '-k',
        default='api-key-oijasdfioa!721334ASDFA',
        help='APIキー (デフォルト: 設定済みキー)'
    )
    
    parser.add_argument(
        '--encoding', '-e',
        default='utf-8-sig',
        help='CSVファイルのエンコーディング (デフォルト: utf-8-sig)'
    )
    
    parser.add_argument(
        '--filter-name', '--name', '-n',
        help='利用者名でフィルタリング（指定した利用者名のデータのみ送信）'
    )
    
    parser.add_argument(
        '--start-date',
        help='開始日 (YYYY/MM/DD形式、省略時は自動取得)'
    )
    
    parser.add_argument(
        '--end-date',
        help='終了日 (YYYY/MM/DD形式、省略時は自動取得)'
    )
    
    # 引数がない場合は対話モード
    if len(sys.argv) == 1:
        print()
        config = interactive_mode()
        print()
    else:
        args = parser.parse_args()
        
        # 必須引数のチェック（コマンドラインモードの場合）
        if not args.file or not args.type:
            parser.print_help()
            print("\n✗ エラー: --file と --type は必須です")
            sys.exit(1)
        
        config = {
            'file': args.file,
            'type': args.type,
            'filter_name': args.filter_name,
            'url': args.url,
            'key': args.key,
            'encoding': args.encoding,
            'start_date': args.start_date,
            'end_date': args.end_date
        }
    
    # WebhookSenderインスタンスを作成
    sender = WebhookSender(config['url'], config['key'])
    
    # CSVファイルを読み込み
    print(f"CSVファイルを読み込んでいます: {config['file']}")
    if config.get('filter_name'):
        print(f"利用者名「{config['filter_name']}」でフィルタリングします")
    records = sender.read_csv(config['file'], encoding=config['encoding'], 
                              filter_name=config.get('filter_name'))
    
    if not records:
        print("✗ エラー: レコードが空です")
        sys.exit(1)
    
    # Webhook APIに送信
    success = sender.send_to_webhook(
        config['type'],
        records,
        start_date=config['start_date'],
        end_date=config['end_date']
    )
    
    if success:
        print("\n✓ 処理が完了しました")
        sys.exit(0)
    else:
        print("\n✗ 処理が失敗しました")
        sys.exit(1)


if __name__ == '__main__':
    main()

