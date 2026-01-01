"""
careplan_results.csvからnew_care_planとlong_term_goalsを抽出して
詳細な列形式のCSVを作成するスクリプト
"""

import csv
import json
import sys
import os
from typing import Dict, List, Any


class CarePlanExtractor:
    """ケアプラン詳細抽出クラス"""
    
    def __init__(self, input_file: str, output_file: str):
        """
        初期化
        
        Args:
            input_file: 入力CSVファイル（careplan_results.csv）
            output_file: 出力CSVファイル
        """
        self.input_file = input_file
        self.output_file = output_file
        self.results = []
    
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
                    f.read(1024)
                return encoding
            except UnicodeDecodeError:
                continue
        
        return 'utf-8-sig'
    
    def extract_goal_data(self, goal: Dict[str, Any], goal_index: int) -> Dict[str, str]:
        """
        1つのゴールからデータを抽出
        
        Args:
            goal: ゴールデータ
            goal_index: ゴール番号（1-4）
            
        Returns:
            抽出されたデータの辞書
        """
        data = {}
        prefix = f"goals{goal_index}"
        
        # 基本情報
        data[prefix] = goal.get('goals', '')  # 短期目標
        data[f"{prefix}_reason"] = goal.get('long_term_reason', '')  # 長期目標の理由
        data[f"{prefix}_goal_sentence"] = goal.get('long_term', '')  # 長期目標
        data[f"{prefix}_duration"] = goal.get('long_term_duration', '')  # 期間
        
        # short_term_goals（アクション）
        short_term_goals = goal.get('short_term_goals', [])
        
        # アクション1
        if len(short_term_goals) >= 1:
            action1 = short_term_goals[0]
            data[f"{prefix}-1"] = action1.get('short_term_goal', '')
            data[f"{prefix}-1_duration"] = action1.get('duration', '')
            data[f"{prefix}-1_service"] = action1.get('service', '')
            data[f"{prefix}-1_person"] = action1.get('person', '')
            data[f"{prefix}-1_frequency"] = action1.get('frequency', '')
            data[f"{prefix}-1_service_duration"] = action1.get('service_duration', '')
        else:
            data[f"{prefix}-1"] = ''
            data[f"{prefix}-1_duration"] = ''
            data[f"{prefix}-1_service"] = ''
            data[f"{prefix}-1_person"] = ''
            data[f"{prefix}-1_frequency"] = ''
            data[f"{prefix}-1_service_duration"] = ''
        
        # アクション2
        if len(short_term_goals) >= 2:
            action2 = short_term_goals[1]
            data[f"{prefix}-2"] = action2.get('short_term_goal', '')
            data[f"{prefix}-2_duration"] = action2.get('duration', '')
            data[f"{prefix}-2_service"] = action2.get('service', '')
            data[f"{prefix}-2_person"] = action2.get('person', '')
            data[f"{prefix}-2_frequency"] = action2.get('frequency', '')
            data[f"{prefix}-2_service_duration"] = action2.get('service_duration', '')
        else:
            data[f"{prefix}-2"] = ''
            data[f"{prefix}-2_duration"] = ''
            data[f"{prefix}-2_service"] = ''
            data[f"{prefix}-2_person"] = ''
            data[f"{prefix}-2_frequency"] = ''
            data[f"{prefix}-2_service_duration"] = ''
        
        return data
    
    def process_row(self, row: Dict[str, str]) -> Dict[str, str]:
        """
        1行を処理してケアプラン詳細を抽出
        
        Args:
            row: CSVの行データ
            
        Returns:
            抽出されたデータの辞書
        """
        result = {
            '名前': row.get('name', ''),
            'policy': '',
            'summary': '',
            'summary_reason': ''
        }
        
        # 全ゴールの列を初期化
        for i in range(1, 5):
            prefix = f"goals{i}"
            result[prefix] = ''
            result[f"{prefix}_reason"] = ''
            result[f"{prefix}_goal_sentence"] = ''
            result[f"{prefix}_duration"] = ''
            
            for j in range(1, 3):
                result[f"{prefix}-{j}"] = ''
                result[f"{prefix}-{j}_duration"] = ''
                result[f"{prefix}-{j}_service"] = ''
                result[f"{prefix}-{j}_person"] = ''
                result[f"{prefix}-{j}_frequency"] = ''
                result[f"{prefix}-{j}_service_duration"] = ''
        
        # response_bodyをパース
        response_body = row.get('response_body', '').strip()
        if not response_body:
            return result
        
        try:
            response_data = json.loads(response_body)
            
            # new_care_planから抽出
            new_care_plan = response_data.get('new_care_plan', {})
            
            # basic_infoから基本情報を抽出
            basic_info = new_care_plan.get('basic_info', {})
            result['policy'] = basic_info.get('policy', '')
            result['summary'] = basic_info.get('summary', '')
            result['summary_reason'] = basic_info.get('summary_reason', '')
            
            # long_term_goalsから各ゴールを抽出（配列）
            long_term_goals = new_care_plan.get('long_term_goals', [])
            for idx, goal in enumerate(long_term_goals[:4], 1):  # 最大4つまで
                goal_data = self.extract_goal_data(goal, idx)
                result.update(goal_data)
            
        except json.JSONDecodeError as e:
            print(f"  ⚠️  JSON解析エラー ({result['名前']}): {str(e)}")
        except Exception as e:
            print(f"  ⚠️  処理エラー ({result['名前']}): {str(e)}")
        
        return result
    
    def process_file(self):
        """
        入力ファイルを処理して出力ファイルを作成
        """
        print("=" * 60)
        print("ケアプラン詳細抽出ツール")
        print("=" * 60)
        print()
        
        # エンコーディング検出
        encoding = self.detect_encoding(self.input_file)
        print(f"📁 入力ファイルを読み込んでいます: {os.path.basename(self.input_file)}")
        print(f"   エンコーディング: {encoding}")
        
        # CSVフィールドサイズの制限を緩和
        csv.field_size_limit(10485760)  # 10MB
        
        try:
            with open(self.input_file, 'r', encoding=encoding, newline='') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            
            print(f"✓ {len(rows)}件のレコードを読み込みました")
            print()
            
            # 各行を処理
            print("🔍 ケアプラン詳細を抽出しています...")
            print()
            
            for idx, row in enumerate(rows, 1):
                name = row.get('name', f'不明{idx}')
                status = row.get('status', '')
                
                if status != 'success':
                    print(f"[{idx}/{len(rows)}] ⚠️  スキップ: {name} (ステータス: {status})")
                    continue
                
                result = self.process_row(row)
                self.results.append(result)
                
                print(f"[{idx}/{len(rows)}] ✓ 抽出完了: {name}")
            
            print()
            print(f"✓ {len(self.results)}件の詳細データを抽出しました")
            print()
            
        except Exception as e:
            print(f"✗ エラー: ファイルの読み込みに失敗しました: {str(e)}")
            return False
        
        # 結果を保存
        return self.save_results()
    
    def save_results(self) -> bool:
        """
        結果をCSVファイルに保存
        
        Returns:
            成功時True
        """
        if not self.results:
            print("保存するデータがありません")
            return False
        
        try:
            # 列名を定義
            columns = ['名前', 'policy', 'summary', 'summary_reason']
            
            # goals1～goals4の列を追加
            for i in range(1, 5):
                prefix = f"goals{i}"
                columns.extend([
                    prefix,
                    f"{prefix}_reason",
                    f"{prefix}_goal_sentence",
                    f"{prefix}_duration"
                ])
                
                # アクション1, 2
                for j in range(1, 3):
                    columns.extend([
                        f"{prefix}-{j}",
                        f"{prefix}-{j}_duration",
                        f"{prefix}-{j}_service",
                        f"{prefix}-{j}_person",
                        f"{prefix}-{j}_frequency",
                        f"{prefix}-{j}_service_duration"
                    ])
            
            # CSVに書き込み
            with open(self.output_file, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=columns)
                writer.writeheader()
                writer.writerows(self.results)
            
            print(f"✓ 結果を保存しました: {self.output_file}")
            print(f"  📊 {len(self.results)}名 × {len(columns)}列")
            
            return True
            
        except Exception as e:
            print(f"✗ エラー: 結果の保存に失敗しました: {str(e)}")
            return False


def main():
    """メイン処理"""
    
    print()
    print("=" * 60)
    print("ケアプラン詳細抽出ツール")
    print("=" * 60)
    print()
    print("careplan_results.csvからnew_care_planとlong_term_goalsを")
    print("抽出して、詳細な列形式のCSVを作成します。")
    print()
    
    # 入力ファイルの確認
    input_file = 'careplan_results.csv'
    
    if not os.path.exists(input_file):
        print(f"✗ エラー: {input_file} が見つかりません")
        print(f"   このスクリプトと同じフォルダに {input_file} を配置してください")
        input("\nEnterキーを押して終了...")
        sys.exit(1)
    
    # 出力ファイル名
    output_file = 'careplan_details.csv'
    
    print(f"📁 入力ファイル: {input_file}")
    print(f"📄 出力ファイル: {output_file}")
    print()
    
    # 処理実行
    extractor = CarePlanExtractor(input_file, output_file)
    success = extractor.process_file()
    
    if success:
        print()
        print("=" * 60)
        print("✓ 処理が正常に完了しました")
        print("=" * 60)
        print()
        print(f"出力ファイル: {output_file}")
        print("Excelなどで開いて確認してください。")
        sys.exit(0)
    else:
        print()
        print("=" * 60)
        print("✗ 処理に失敗しました")
        print("=" * 60)
        sys.exit(1)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n処理を中断しました")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ 予期しないエラーが発生しました: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

