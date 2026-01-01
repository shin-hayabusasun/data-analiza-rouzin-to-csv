"""
複数のCSVファイルから全利用者のデータを自動的に送信するスクリプト
各データタイプごとに、全利用者分のリクエストを送信し、結果をCSVに出力します。
日付付きファイル名に対応し、同じデータタイプの複数CSVを自動統合します。
"""

import csv
import json
import requests
import sys
import os
import glob
import re
import argparse
from datetime import datetime
from typing import List, Dict, Set, Optional, Tuple
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed


class BatchDataSender:
    """複数CSVファイルから全利用者のデータを一括送信するクラス"""
    
    # データタイプとファイル名パターンのマッピング
    # パターンにマッチする全てのファイルを統合して処理
    FILE_TYPE_PATTERNS = {
        'vital': ['バイタル.csv', '*_バイタル_*.csv'],
        'treatment_plan': ['処置予定.csv', '*_処置予定_*.csv'],
        'meal': ['食事.csv', '*_食事_*.csv'],
        'water': ['水分.csv', '*_水分_*.csv'],
        'weight': ['体重.csv', '*_体重_*.csv'],
        'excretion': ['排泄.csv', '*_排泄_*.csv'],
        'medication': ['服薬.csv', '*_服薬_*.csv'],
        'treatment_record': ['処置記録.csv', '*_処置記録_*.csv', '*_ケア実績_*.csv'],
        'eye_drops': ['点眼.csv', '*_点眼_*.csv'],
        'bathing': ['入浴.csv', '*_入浴_*.csv'],
        'sleep': ['睡眠.csv', '*_睡眠_*.csv', 'ArchiveData_*_*_*.csv'],
        'incident': ['インシデント.csv', '*_インシデント_*.csv'],
        'care_schedule': ['ケア予定.csv', '*_ケア予定_*.csv', '*_ケア予定実績_*.csv'],
    }
    
    def __init__(self, url: str, api_key: str, base_directory: str = '.', 
                 sleep_start_date: Optional[str] = None, sleep_end_date: Optional[str] = None):
        """
        初期化
        
        Args:
            url: Webhook APIのURL
            api_key: APIキー
            base_directory: CSVファイルが格納されているディレクトリ
            sleep_start_date: 睡眠データのフィルタリング開始日 (YYYY-MM-DD形式)
            sleep_end_date: 睡眠データのフィルタリング終了日 (YYYY-MM-DD形式)
        """
        self.url = url
        self.api_key = api_key
        self.base_directory = base_directory
        self.sleep_start_date = sleep_start_date
        self.sleep_end_date = sleep_end_date
        self.headers = {
            "Content-Type": "application/json; charset=utf-8",
            "X-API-Key": self.api_key
        }
        self.results = []  # 結果を格納するリスト
    
    def find_files_by_pattern(self, patterns: List[str]) -> List[str]:
        """
        パターンにマッチするファイルを検索
        
        Args:
            patterns: ファイル名パターンのリスト
            
        Returns:
            マッチしたファイルパスのリスト
        """
        found_files = []
        
        for pattern in patterns:
            # base_directoryを結合してパターンマッチング
            search_pattern = os.path.join(self.base_directory, pattern)
            matches = glob.glob(search_pattern)
            found_files.extend(matches)
        
        # 重複を除去してソート
        return sorted(list(set(found_files)))
    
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
    
    def extract_user_name_from_filename(self, file_path: str) -> Optional[str]:
        """
        睡眠データのファイル名から利用者名を抽出
        
        Args:
            file_path: ファイルパス（例: ArchiveData_202_門倉和子_20250501-20251031.csv）
            
        Returns:
            利用者名。抽出できない場合はNone
        """
        filename = os.path.basename(file_path)
        
        # ArchiveData_*.csv パターンの場合
        if filename.startswith('ArchiveData_'):
            # ArchiveData_202_門倉和子_20250501-20251031.csv
            # → ['ArchiveData', '202', '門倉和子', '20250501-20251031.csv']
            parts = filename.split('_')
            if len(parts) >= 3:
                # 3番目の要素が利用者名
                user_name = parts[2]
                return user_name.strip()
        
        return None
    
    def get_sleep_data_mapping(self, csv_files: List[str]) -> Dict[str, str]:
        """
        睡眠データ用: ファイル名から利用者名とファイルパスのマッピングを作成
        
        Args:
            csv_files: CSVファイルパスのリスト
            
        Returns:
            {利用者名: ファイルパス} の辞書
        """
        user_file_mapping = {}
        
        for csv_file in csv_files:
            user_name = self.extract_user_name_from_filename(csv_file)
            if user_name:
                user_file_mapping[user_name] = csv_file
        
        return user_file_mapping
    
    def get_unique_users_from_files(self, csv_files: List[str]) -> Set[str]:
        """
        複数のCSVファイルから利用者名のユニークリストを取得
        
        Args:
            csv_files: CSVファイルパスのリスト
            
        Returns:
            利用者名のセット
        """
        users = set()
        
        for csv_file in csv_files:
            try:
                # エンコーディングを自動検出
                encoding = self.detect_encoding(csv_file)
                
                with open(csv_file, 'r', encoding=encoding) as f:
                    reader = csv.DictReader(f)
                    
                    for row in reader:
                        user_name = row.get('利用者名', '').strip()
                        if user_name:
                            users.add(user_name)
            
            except FileNotFoundError:
                continue
            except Exception as e:
                print(f"  ⚠️  警告: {csv_file} の読み込み中にエラー: {str(e)}")
                continue
        
        return users
    
    def convert_scientific_notation(self, value: str) -> str:
        """
        科学的記数法（例: 2.02506E+12）を通常の数値文字列に変換
        
        Args:
            value: 変換する値
            
        Returns:
            変換後の値
        """
        if not isinstance(value, str):
            return value
        
        # 科学的記数法のパターンをチェック
        if 'E+' in value or 'e+' in value or 'E-' in value or 'e-' in value:
            try:
                # floatに変換してから整数文字列に
                num = float(value)
                # 小数点以下がない場合は整数として扱う
                if num.is_integer():
                    return str(int(num))
                else:
                    return str(num)
            except ValueError:
                return value
        
        return value
    
    def filter_sleep_records_by_date(self, records: List[Dict]) -> List[Dict]:
        """
        睡眠データのレコードを期間でフィルタリング
        
        Args:
            records: レコードのリスト
            
        Returns:
            フィルタリングされたレコードのリスト
        """
        if not self.sleep_start_date and not self.sleep_end_date:
            # 期間指定がない場合は全レコードを返す
            return records
        
        filtered_records = []
        
        try:
            start_date_obj = None
            end_date_obj = None
            
            if self.sleep_start_date:
                start_date_obj = datetime.strptime(self.sleep_start_date, '%Y-%m-%d')
            if self.sleep_end_date:
                end_date_obj = datetime.strptime(self.sleep_end_date, '%Y-%m-%d')
            
            for record in records:
                # 「日時」列を取得
                date_value = record.get('日時', '')
                if not date_value:
                    continue
                
                # 日時を解析
                date_str = str(date_value).strip()
                if ' ' in date_str:
                    date_str = date_str.split(' ')[0]
                
                try:
                    record_date = datetime.strptime(date_str, '%Y-%m-%d')
                    
                    # 期間チェック
                    if start_date_obj and record_date < start_date_obj:
                        continue
                    if end_date_obj and record_date > end_date_obj:
                        continue
                    
                    filtered_records.append(record)
                    
                except ValueError:
                    # 日付解析に失敗した場合はスキップ
                    continue
        
        except Exception as e:
            print(f"  ⚠️  警告: 睡眠データの期間フィルタリング中にエラー: {str(e)}")
            return records
        
        return filtered_records
    
    def read_csv_filtered_from_files(self, csv_files: List[str], user_name: Optional[str]) -> List[Dict]:
        """
        複数のCSVファイルから指定した利用者名でフィルタリングして読み込み、統合
        
        Args:
            csv_files: CSVファイルパスのリスト
            user_name: フィルタリングする利用者名（Noneの場合は全レコードを取得）
            
        Returns:
            フィルタリング・統合されたレコードのリスト
        """
        all_records = []
        
        for csv_file in csv_files:
            try:
                # エンコーディングを自動検出
                encoding = self.detect_encoding(csv_file)
                
                with open(csv_file, 'r', encoding=encoding) as f:
                    reader = csv.DictReader(f)
                    
                    for row in reader:
                        # user_nameがNoneの場合はフィルタリングせずに全件取得
                        if user_name is None or row.get('利用者名', '').strip() == user_name:
                            # 空の値をNullに変換、数値型の変換
                            processed_row = {}
                            for key, value in row.items():
                                if value == '' or value == 'NULL' or value is None:
                                    processed_row[key] = None
                                elif key in ['主', '副', '利用者No', '所属No']:
                                    try:
                                        processed_row[key] = int(value)
                                    except ValueError:
                                        processed_row[key] = value
                                else:
                                    # 科学的記数法を通常の数値文字列に変換
                                    processed_row[key] = self.convert_scientific_notation(value)
                            
                            all_records.append(processed_row)
            
            except Exception as e:
                print(f"  ⚠️  警告: {csv_file} の読み込み中にエラー: {str(e)}")
                continue
        
        return all_records
    
    def detect_date_range(self, records: List[Dict]) -> Tuple[Optional[str], Optional[str]]:
        """
        レコードから日付範囲を自動検出
        
        Args:
            records: レコードのリスト
            
        Returns:
            (開始日, 終了日) のタプル (YYYY/MM/DD形式)
        """
        if not records:
            return None, None
        
        # 日付フィールドのパターンを拡張
        date_fields = [
            '実施日時', '記録日時', '測定日時', '日時', '実施日', '記録日',
            '作業日', '対象年月日', '開始時刻（実績）', '開始時刻_実績',
            '発生日時', '発生日', 'インシデント発生日時', '報告日時', '報告日', 
            '確認日時', '確認日', '発見日時', '発見日', '作成日時', '作成日',
            '睡眠日時', '睡眠開始日時', '睡眠終了日時', '開始日時', '終了日時',
            '就寝日時', '起床日時', '入眠日時', '覚醒日時'
        ]
        dates = []
        
        for record in records:
            for field in date_fields:
                if field in record and record[field]:
                    date_str = str(record[field]).strip()
                    
                    # 空文字列やNoneの場合はスキップ
                    if not date_str or date_str.lower() in ['none', 'null', 'nan']:
                        continue
                    
                    # 日時から日付部分を抽出
                    if ' ' in date_str:
                        date_str = date_str.split(' ')[0]
                    
                    try:
                        # 様々な日付形式に対応
                        date_obj = None
                        
                        # YYYY-MM-DD形式
                        if '-' in date_str:
                            try:
                                date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                            except:
                                pass
                        
                        # スラッシュ区切りの日付
                        if not date_obj and '/' in date_str:
                            parts = date_str.split('/')
                            if len(parts) == 3:
                                try:
                                    # 各パートを数値に変換
                                    p1, p2, p3 = int(parts[0]), int(parts[1]), int(parts[2])
                                    
                                    # YYYY/M/D形式（最初の値が大きい）
                                    if p1 > 1900:
                                        date_obj = datetime(p1, p2, p3)
                                    # M/D/YYYY形式（最後の値が大きい）
                                    elif p3 > 1900:
                                        date_obj = datetime(p3, p1, p2)
                                    # YY/M/D形式（最初の値が小さい、50-99を2000年代として扱う）
                                    elif p1 >= 50 and p1 < 100:
                                        date_obj = datetime(1900 + p1, p2, p3)
                                    elif p1 < 50:
                                        date_obj = datetime(2000 + p1, p2, p3)
                                except ValueError as e:
                                    # 日付が不正な場合（例: 13月や32日など）
                                    pass
                                except Exception as e:
                                    pass
                        
                        if date_obj:
                            dates.append(date_obj)
                            break  # このレコードで日付が見つかったら次のレコードへ
                    except Exception as e:
                        continue
        
        if not dates:
            return None, None
        
        start_date = min(dates).strftime('%Y/%m/%d')
        end_date = max(dates).strftime('%Y/%m/%d')
        
        return start_date, end_date
    
    def send_request(self, data_type: str, user_name: str, records: List[Dict]) -> Dict:
        """
        APIリクエストを送信
        
        Args:
            data_type: データタイプ
            user_name: 利用者名
            records: レコードのリスト
            
        Returns:
            結果の辞書
        """
        result = {
            'user_name': user_name,
            'data_type': data_type,
            'record_count': len(records),
            'status': 'pending',
            'status_code': None,
            'message': '',
            'request_body': '',
            'response_body': '',
            'analysis': '',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        if not records:
            result['status'] = 'skipped'
            result['message'] = 'レコードなし'
            result['request_body'] = ''
            result['response_body'] = ''
            result['analysis'] = ''
            return result
        
        # 日付範囲を自動検出
        start_date, end_date = self.detect_date_range(records)
        
        # リクエストボディを構築
        request_body = {
            "type": data_type,
            "data": {
                "records": records
            }
        }
        
        if start_date and end_date:
            request_body["start"] = start_date
            request_body["end"] = end_date
        
        try:
            # JSONに変換（日本語をエスケープしない）
            json_data = json.dumps(request_body, ensure_ascii=False, indent=2)
            
            # リクエストボディを全文記録
            result['request_body'] = json_data
            
            # リクエスト送信
            response = requests.post(
                self.url,
                headers=self.headers,
                data=json_data.encode('utf-8')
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
        
        except requests.exceptions.RequestException as e:
            result['status'] = 'error'
            result['message'] = f'リクエストエラー: {str(e)}'
        
        except Exception as e:
            result['status'] = 'error'
            result['message'] = f'予期しないエラー: {str(e)}'
        
        return result
    
    def process_user_parallel(self, user_name: str, available_files: Dict, 
                             current_user_idx: int, total_users: int,
                             sleep_user_file_mapping: Dict[str, str] = None) -> List[Dict]:
        """
        一人の利用者のすべてのデータタイプを並列処理
        
        Args:
            user_name: 利用者名
            available_files: データタイプとファイルリストの辞書
            current_user_idx: 現在の利用者番号
            total_users: 全利用者数
            sleep_user_file_mapping: 睡眠データの利用者名とファイルパスのマッピング
            
        Returns:
            結果のリスト
        """
        print(f"👤 利用者 [{current_user_idx}/{total_users}]: {user_name}")
        print("-" * 60)
        
        results = []
        
        # ThreadPoolExecutorで並列実行（最大10個同時）
        with ThreadPoolExecutor(max_workers=10) as executor:
            # 各データタイプのタスクを投入
            future_to_datatype = {}
            
            for data_type, file_list in available_files.items():
                # 実際に使用するファイルリスト
                actual_file_list = file_list
                
                # 睡眠データの特殊処理
                if data_type == 'sleep' and sleep_user_file_mapping:
                    # ファイル名に利用者名が含まれる場合のみ処理
                    if user_name in sleep_user_file_mapping:
                        # 該当する利用者のファイルのみを使用
                        specific_file = sleep_user_file_mapping[user_name]
                        records = self.read_csv_filtered_from_files([specific_file], None)
                        actual_file_list = [specific_file]  # 実際に使用したファイルのみ
                    else:
                        # 通常のファイルから読み込み（睡眠.csv等）
                        records = self.read_csv_filtered_from_files(file_list, user_name)
                    
                    # 睡眠データの期間フィルタリング
                    records = self.filter_sleep_records_by_date(records)
                else:
                    # データを読み込み
                    records = self.read_csv_filtered_from_files(file_list, user_name)
                
                # 並列タスクを投入
                future = executor.submit(
                    self.send_request, 
                    data_type, 
                    user_name, 
                    records
                )
                future_to_datatype[future] = (data_type, actual_file_list)
            
            # 完了したタスクから順次処理
            for future in as_completed(future_to_datatype):
                data_type, file_list = future_to_datatype[future]
                
                try:
                    result = future.result()
                    results.append(result)
                    
                    # ファイル名表示
                    if len(file_list) == 1:
                        file_info = os.path.basename(file_list[0])
                    else:
                        file_info = f"{len(file_list)}ファイル統合"
                    
                    # 結果表示
                    if result['status'] == 'success':
                        print(f"  ✓ {data_type} ({file_info}): 成功 ({result['record_count']}件)")
                    elif result['status'] == 'skipped':
                        print(f"  - {data_type} ({file_info}): データなし")
                    else:
                        print(f"  ✗ {data_type} ({file_info}): 失敗: {result['message']}")
                    
                    # ピボット形式のCSVに即座に記録
                    self.update_pivot_csvs(result)
                    
                except Exception as e:
                    print(f"  ✗ {data_type}: エラー: {str(e)}")
        
        print()
        return results
    
    def process_all_files(self, selected_data_types: List[str] = None) -> List[Dict]:
        """
        全てのCSVファイルを処理し、全利用者のデータを送信
        
        Args:
            selected_data_types: 処理対象のデータタイプリスト。Noneの場合は全て処理
        
        Returns:
            結果のリスト
        """
        print("=" * 60)
        print("一括データ送信ツール（複数ファイル統合対応版）")
        print("=" * 60)
        print()
        
        # 利用可能なファイルを確認
        available_files = {}
        all_users = set()
        sleep_user_file_mapping = {}  # 睡眠データ用: {利用者名: ファイルパス}
        
        print("📁 ファイルを検索しています...")
        for data_type, patterns in self.FILE_TYPE_PATTERNS.items():
            # 選択されたデータタイプのみ処理（指定がある場合）
            if selected_data_types and data_type not in selected_data_types:
                continue
            
            found_files = self.find_files_by_pattern(patterns)
            
            if found_files:
                # 睡眠データは特殊処理
                if data_type == 'sleep':
                    # ファイル名から利用者名を抽出
                    sleep_user_file_mapping = self.get_sleep_data_mapping(found_files)
                    
                    if sleep_user_file_mapping:
                        # ファイル名に利用者名が含まれる場合
                        print(f"  ✓ {data_type}: {len(found_files)}ファイル（各利用者ごとに個別処理）")
                        for user, filepath in sorted(sleep_user_file_mapping.items()):
                            print(f"      - {user}: {os.path.basename(filepath)}")
                    else:
                        # 通常のファイル名の場合
                        file_list_str = ', '.join([os.path.basename(f) for f in found_files])
                        if len(found_files) == 1:
                            print(f"  ✓ {data_type}: {file_list_str}")
                        else:
                            print(f"  ✓ {data_type}: {len(found_files)}ファイル統合")
                            for f in found_files:
                                print(f"      - {os.path.basename(f)}")
                else:
                    # 他のデータタイプ
                    file_list_str = ', '.join([os.path.basename(f) for f in found_files])
                    if len(found_files) == 1:
                        print(f"  ✓ {data_type}: {file_list_str}")
                    else:
                        print(f"  ✓ {data_type}: {len(found_files)}ファイル統合")
                        for f in found_files:
                            print(f"      - {os.path.basename(f)}")
                
                available_files[data_type] = found_files
                
                # 利用者名を取得
                if data_type == 'sleep':
                    users = set(sleep_user_file_mapping.keys())
                    
                    # 通常のCSVからも利用者を取得（睡眠.csv等の場合）
                    csv_users = self.get_unique_users_from_files(found_files)
                    users.update(csv_users)
                else:
                    users = self.get_unique_users_from_files(found_files)
                
                all_users.update(users)
            else:
                print(f"  - {data_type}: ファイルが見つかりません（スキップ）")
        
        print()
        
        if not available_files:
            print("✗ エラー: 処理可能なCSVファイルが見つかりませんでした")
            return []
        
        if not all_users:
            print("✗ エラー: 利用者名を取得できませんでした")
            return []
        
        print(f"👥 検出された利用者: {len(all_users)}名")
        for user in sorted(all_users):
            print(f"  - {user}")
        print()
        
        print(f"📊 処理対象: {len(available_files)}種類 × {len(all_users)}名 = {len(available_files) * len(all_users)}リクエスト")
        print()
        
        # ユーザー確認
        response = input("送信を開始しますか？ (y/N): ").strip().lower()
        if response not in ['y', 'yes']:
            print("キャンセルしました")
            return []
        
        print()
        print("=" * 60)
        print("送信を開始します...")
        print("=" * 60)
        print()
        
        # ピボット形式のCSVファイルを初期化
        print("📝 結果CSVファイルを準備しています...")
        data_type_list = list(available_files.keys())
        self.initialize_pivot_csvs(all_users, data_type_list)
        print()
        
        # 各利用者を順次処理（各利用者内のデータタイプは並列処理）
        for idx, user_name in enumerate(sorted(all_users), 1):
            # 一人分のデータを並列処理
            user_results = self.process_user_parallel(
                user_name, 
                available_files, 
                idx, 
                len(all_users),
                sleep_user_file_mapping
            )
            self.results.extend(user_results)
        
        return self.results
    
    def initialize_pivot_csvs(self, all_users: Set[str], data_types: List[str]):
        """
        ピボット形式のCSVファイルを初期化（リクエスト用とレスポンス用）
        
        Args:
            all_users: 全利用者名のセット
            data_types: データタイプのリスト
        """
        try:
            # ヘッダー行を作成
            fieldnames = ['名前'] + data_types
            
            # リクエストCSVを初期化
            with open('request_data.csv', 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                # 各利用者の行を初期化
                for user_name in sorted(all_users):
                    row = {'名前': user_name}
                    for dt in data_types:
                        row[dt] = ''  # 空白で初期化
                    writer.writerow(row)
            
            # レスポンスCSVを初期化
            with open('response_data.csv', 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                # 各利用者の行を初期化
                for user_name in sorted(all_users):
                    row = {'名前': user_name}
                    for dt in data_types:
                        row[dt] = ''  # 空白で初期化
                    writer.writerow(row)
            
            print(f"✓ ピボット形式CSVファイルを初期化しました:")
            print(f"  - request_data.csv (リクエスト内容)")
            print(f"  - response_data.csv (レスポンス結果)")
            
        except Exception as e:
            print(f"✗ エラー: ピボット形式CSVファイルの初期化に失敗しました: {str(e)}")
    
    def update_pivot_csvs(self, result: Dict):
        """
        ピボット形式のCSVファイルを更新
        
        Args:
            result: 結果の辞書
        """
        try:
            user_name = result['user_name']
            data_type = result['data_type']
            
            # リクエストCSVを更新
            self._update_csv_cell('request_data.csv', user_name, data_type, result['request_body'])
            
            # レスポンスCSVを更新（analysisを使用）
            if result['status'] == 'success':
                # analysisがあればそれを使用、なければ成功メッセージ
                if result.get('analysis'):
                    response_value = result['analysis']
                else:
                    response_value = f"成功 ({result['record_count']}件)"
            elif result['status'] == 'skipped':
                response_value = "データなし"
            else:
                response_value = f"失敗: {result['message']}"
            
            self._update_csv_cell('response_data.csv', user_name, data_type, response_value)
            
        except Exception as e:
            print(f"  ⚠️  警告: ピボットCSVの更新に失敗しました: {str(e)}")
    
    def _update_csv_cell(self, csv_file: str, user_name: str, data_type: str, value: str):
        """
        CSVファイルの特定セルを更新
        
        Args:
            csv_file: CSVファイル名
            user_name: 利用者名
            data_type: データタイプ
            value: 設定する値
        """
        # CSVを読み込み
        rows = []
        with open(csv_file, 'r', encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            for row in reader:
                if row['名前'] == user_name:
                    row[data_type] = value
                rows.append(row)
        
        # CSVに書き戻し
        with open(csv_file, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
    
    def save_results_to_csv(self, output_file: str = 'send_results.csv'):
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
                fieldnames = ['timestamp', 'user_name', 'data_type', 'record_count', 
                              'status', 'status_code', 'message', 'request_body']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                
                writer.writeheader()
                writer.writerows(self.results)
            
            print(f"✓ 結果を保存しました: {output_file}")
            
        except Exception as e:
            print(f"✗ エラー: 結果の保存に失敗しました: {str(e)}")


def main():
    """メイン処理"""
    
    # コマンドライン引数のパース
    parser = argparse.ArgumentParser(
        description='複数のCSVファイルから全利用者のデータをAPIに一括送信します',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  # 対話モード（引数なしで実行）
  python send_all_data.py
  
  # フォルダを指定して実行
  python send_all_data.py --directory "C:\\Users\\user\\Documents\\csv_data"
  
  # カレントディレクトリを指定
  python send_all_data.py --directory .
        """
    )
    
    parser.add_argument(
        '--directory', '-d',
        help='CSVファイルが格納されているディレクトリのパス'
    )
    
    parser.add_argument(
        '--url', '-u',
        default='https://dev.charmcc-nttdxpn.com/webhook/1dc417fd-c674-4244-9a9b-4a26f4d466e2',
        help='Webhook APIのURL (デフォルト: 設定済みURL)'
    )
    
    parser.add_argument(
        '--key', '-k',
        default='api-key-oijasdfioa!721334ASDFA',
        help='APIキー (デフォルト: 設定済みキー)'
    )
    
    args = parser.parse_args()
    
    # ディレクトリの決定
    if args.directory:
        base_directory = args.directory
    elif len(sys.argv) == 1:
        # 引数なしの場合は対話モード
        print()
        print("=" * 60)
        print("一括データ送信ツール - フォルダ選択")
        print("=" * 60)
        print()
        print("CSVファイルが格納されているフォルダのパスを入力してください。")
        print()
        print("例:")
        print("  C:\\Users\\user\\Documents\\csv_data")
        print("  .  （カレントディレクトリ）")
        print()
        
        while True:
            base_directory = input("フォルダパス: ").strip()
            
            # クォートを削除（ドラッグ&ドロップ対応）
            base_directory = base_directory.strip('"').strip("'")
            
            if not base_directory:
                print("  ✗ フォルダパスを入力してください")
                continue
            
            # パスの存在確認
            if not os.path.exists(base_directory):
                print(f"  ✗ エラー: フォルダが見つかりません: {base_directory}")
                retry = input("  別のパスを入力しますか？ (y/N): ").strip().lower()
                if retry not in ['y', 'yes']:
                    print("キャンセルしました")
                    sys.exit(1)
                continue
            
            if not os.path.isdir(base_directory):
                print(f"  ✗ エラー: 指定されたパスはディレクトリではありません: {base_directory}")
                retry = input("  別のパスを入力しますか？ (y/N): ").strip().lower()
                if retry not in ['y', 'yes']:
                    print("キャンセルしました")
                    sys.exit(1)
                continue
            
            # 絶対パスに変換
            base_directory = os.path.abspath(base_directory)
            print(f"  ✓ フォルダを確認しました: {base_directory}")
            print()
            break
    else:
        base_directory = '.'
    
    # ディレクトリの存在確認
    if not os.path.exists(base_directory):
        print(f"✗ エラー: 指定されたディレクトリが見つかりません: {base_directory}")
        sys.exit(1)
    
    if not os.path.isdir(base_directory):
        print(f"✗ エラー: 指定されたパスはディレクトリではありません: {base_directory}")
        sys.exit(1)
    
    # 絶対パスに変換して表示
    base_directory = os.path.abspath(base_directory)
    print(f"📂 対象ディレクトリ: {base_directory}")
    print()
    
    # 実行モードの選択
    print("=" * 60)
    print("実行モードを選択してください")
    print("=" * 60)
    print()
    print("1. すべてのデータタイプを一括実行（全自動）")
    print("2. 特定のデータタイプのみを選択して実行")
    print()
    
    selected_data_types = None
    
    while True:
        mode = input("モードを選択 (1 または 2): ").strip()
        
        if mode == "1":
            print("  ✓ 一括実行モードを選択しました")
            print()
            break
        elif mode == "2":
            # データタイプを選択
            print()
            print("=" * 60)
            print("データタイプを選択してください")
            print("=" * 60)
            print()
            
            # データタイプと日本語名のマッピング
            data_type_names = {
                'vital': 'バイタル',
                'treatment_plan': '処置予定',
                'meal': '食事',
                'water': '水分',
                'weight': '体重',
                'excretion': '排泄',
                'medication': '服薬',
                'treatment_record': '処置記録',
                'eye_drops': '点眼',
                'bathing': '入浴',
                'sleep': '睡眠',
                'incident': 'インシデント',
                'care_schedule': 'ケア予定'
            }
            
            data_types = list(BatchDataSender.FILE_TYPE_PATTERNS.keys())
            for idx, dt in enumerate(data_types, 1):
                jp_name = data_type_names.get(dt, dt)
                print(f"{idx:2d}. {dt:20s} ({jp_name})")
            print()
            print("例: 1,3,5  （カンマ区切りで複数選択可能）")
            print("    1-5    （範囲指定も可能）")
            print()
            
            while True:
                selection = input("選択 (番号): ").strip()
                
                if not selection:
                    print("  ✗ 番号を入力してください")
                    continue
                
                try:
                    selected_indices = []
                    
                    # カンマ区切りで分割
                    parts = selection.split(',')
                    for part in parts:
                        part = part.strip()
                        
                        # 範囲指定（例: 1-5）
                        if '-' in part:
                            start, end = part.split('-')
                            start, end = int(start.strip()), int(end.strip())
                            selected_indices.extend(range(start, end + 1))
                        else:
                            selected_indices.append(int(part))
                    
                    # 選択されたデータタイプを取得
                    selected_data_types = []
                    for idx in selected_indices:
                        if 1 <= idx <= len(data_types):
                            selected_data_types.append(data_types[idx - 1])
                        else:
                            print(f"  ✗ 無効な番号: {idx}")
                            selected_data_types = None
                            break
                    
                    if selected_data_types:
                        print()
                        print("  ✓ 選択されたデータタイプ:")
                        for dt in selected_data_types:
                            print(f"    - {dt}")
                        print()
                        break
                    
                except ValueError:
                    print("  ✗ 入力形式が正しくありません")
                    continue
            
            break
        else:
            print("  ✗ 1 または 2 を入力してください")
    
    # 睡眠データの期間指定
    sleep_start_date = None
    sleep_end_date = None
    
    # 睡眠データが選択されている場合は期間入力を促す
    if selected_data_types is None or 'sleep' in selected_data_types:
        print("=" * 60)
        print("睡眠データの期間指定")
        print("=" * 60)
        print()
        print("睡眠データを特定の期間で絞り込む場合は、開始日と終了日を入力してください。")
        print("全期間を対象とする場合は、両方とも空白のままEnterを押してください。")
        print()
        print("日付形式: YYYY-MM-DD （例: 2025-04-30）")
        print()
        
        while True:
            start_input = input("開始日 (YYYY-MM-DD): ").strip()
            end_input = input("終了日 (YYYY-MM-DD): ").strip()
            
            # 両方空白の場合は全期間
            if not start_input and not end_input:
                print("  ✓ 全期間を対象とします")
                print()
                break
            
            # 日付の妥当性チェック
            try:
                if start_input:
                    datetime.strptime(start_input, '%Y-%m-%d')
                    sleep_start_date = start_input
                
                if end_input:
                    datetime.strptime(end_input, '%Y-%m-%d')
                    sleep_end_date = end_input
                
                # 開始日が終了日より後でないかチェック
                if sleep_start_date and sleep_end_date:
                    start_obj = datetime.strptime(sleep_start_date, '%Y-%m-%d')
                    end_obj = datetime.strptime(sleep_end_date, '%Y-%m-%d')
                    if start_obj > end_obj:
                        print("  ✗ エラー: 開始日は終了日より前である必要があります")
                        sleep_start_date = None
                        sleep_end_date = None
                        continue
                
                print()
                if sleep_start_date and sleep_end_date:
                    print(f"  ✓ 期間: {sleep_start_date} 〜 {sleep_end_date}")
                elif sleep_start_date:
                    print(f"  ✓ 期間: {sleep_start_date} 以降")
                elif sleep_end_date:
                    print(f"  ✓ 期間: {sleep_end_date} 以前")
                print()
                break
                
            except ValueError:
                print("  ✗ エラー: 日付形式が正しくありません（YYYY-MM-DD形式で入力してください）")
                sleep_start_date = None
                sleep_end_date = None
                continue
    
    # バッチ送信処理（期間指定付き）
    sender = BatchDataSender(args.url, args.key, base_directory, sleep_start_date, sleep_end_date)
    
    # 処理実行
    results = sender.process_all_files(selected_data_types)
    
    if results:
        print()
        print("=" * 60)
        print("📊 結果サマリー")
        print("=" * 60)
        
        # 統計を集計
        total = len(results)
        success = sum(1 for r in results if r['status'] == 'success')
        error = sum(1 for r in results if r['status'] == 'error')
        skipped = sum(1 for r in results if r['status'] == 'skipped')
        
        print(f"  総リクエスト数: {total}")
        print(f"  ✓ 成功: {success}")
        print(f"  ✗ 失敗: {error}")
        print(f"  - スキップ: {skipped}")
        print()
        
        # 結果は既にCSVに記録済み
        print("✓ 結果は以下のCSVファイルに保存されました:")
        print("  - request_data.csv (リクエスト内容、最大600文字)")
        print("  - response_data.csv (analysis情報、最大600文字)")
        print()
        
        if error > 0:
            print("⚠️  一部のリクエストが失敗しました。詳細は response_data.csv を確認してください。")
            sys.exit(1)
        else:
            print("✓ すべてのリクエストが正常に完了しました")
            sys.exit(0)
    else:
        sys.exit(1)


if __name__ == '__main__':
    main()
