# 介護施設データ送信ツール統合パッケージ

介護施設で記録された各種CSVデータをWebhook APIに自動送信するPythonツール群です。
バイタル、食事、ケアプラン、データ分析など、複数のデータタイプに対応しています。

---

## 📁 プロジェクト概要

このフォルダには、介護施設のデータ管理を支援する**4つの主要ツール**が含まれています：

| # | ツール名 | 用途 | 主要ファイル | 優先度 |
|---|---------|------|------------|-------|
| 1️⃣ | **単一データ送信ツール** | 1つのCSVファイルを送信 | `send_csv_to_webhook.py` | ⭐⭐⭐ 基本 |
| 2️⃣ | **一括データ送信ツール** | 複数CSVを自動統合して送信 | `send_all_data.py` | ⭐⭐⭐ 最重要 |
| 3️⃣ | **ケアプラン送信ツール** | ケアプランデータをAI処理 | `send_careplan_to_api.py` | ⭐⭐ 応用 |
| 4️⃣ | **データ分析送信ツール** | データ分析APIに一括送信 | `send_data_analysis.py` | ⭐⭐ 応用 |
| 5️⃣ | **ケアプラン詳細抽出ツール** | ケアプラン詳細データを抽出 | `extract_careplan_details.py` | ⭐ 補助 |

---

## 🎯 クイックスタート（初心者向け）

### Windows で最も簡単に使う方法

1. **`send_data_interactive.bat`** をダブルクリック
2. CSVファイルのパスを入力
3. データタイプを選択
4. 完了！

詳細は [QUICKSTART.md](QUICKSTART.md) を参照してください。

---

## 📋 ファイル一覧と役割

### 🔵 主要スクリプト（実行用）

| ファイル名 | 説明 | 使用頻度 |
|-----------|------|---------|
| `send_csv_to_webhook.py` | **単一CSV送信ツール**<br>1つのCSVファイルを指定してAPI送信 | ⭐⭐⭐ 高 |
| `send_all_data.py` | **一括データ送信ツール**<br>複数CSVファイルを自動統合して全利用者分送信 | ⭐⭐⭐ 最高 |
| `send_careplan_to_api.py` | **ケアプラン送信ツール**<br>ケアプランデータをAI処理用API送信 | ⭐⭐ 中 |
| `send_data_analysis.py` | **データ分析送信ツール**<br>データ分析API用の一括送信 | ⭐⭐ 中 |
| `extract_careplan_details.py` | **ケアプラン詳細抽出ツール**<br>ケアプラン詳細情報をCSVから抽出 | ⭐ 低 |

### 🔷 バッチファイル（Windows用ショートカット）

| ファイル名 | 対応スクリプト | 説明 |
|-----------|--------------|------|
| `send_data_interactive.bat` | `send_csv_to_webhook.py` | 対話モードで単一CSV送信 |
| `send_data.bat` | `send_all_data.py` | 一括データ送信（全利用者） |
| `send-careplan.bat` | `send_careplan_to_api.py` | ケアプラン送信 |
| `send-data-analysis.bat` | `send_data_analysis.py` | データ分析送信 |
| `extract-careplan-details.bat` | `extract_careplan_details.py` | ケアプラン詳細抽出 |

### 📘 ドキュメント

| ファイル名 | 説明 |
|-----------|------|
| `README.md` | 本ファイル - プロジェクト全体の説明 |
| `QUICKSTART.md` | クイックスタートガイド |
| `README_batch_send.md` | 一括データ送信ツールの詳細 |
| `README_careplan.md` | ケアプラン送信ツールの詳細 |
| `README_data_analysis.md` | データ分析送信ツールの詳細 |
| `README_careplan_details.md` | ケアプラン詳細抽出ツールの詳細 |
| `使い方.txt` | 基本的な使い方（日本語） |
| `一括送信_使い方.txt` | 一括送信の使い方（日本語） |
| `ケアプラン送信_使い方.txt` | ケアプラン送信の使い方（日本語） |
| `データ分析送信_使い方.txt` | データ分析送信の使い方（日本語） |
| `ケアプラン詳細抽出_使い方.txt` | ケアプラン詳細抽出の使い方（日本語） |

### 📝 更新履歴

| ファイル名 | バージョン |
|-----------|----------|
| `更新履歴_v2.6.txt` | 最新版（v2.6） |
| `更新履歴_v2.2.txt` | v2.2 |
| `更新履歴_v2.1.txt` | v2.1 |
| `更新履歴_v2.0.txt` | v2.0 |

### 📊 サンプルCSVファイル

| ファイル名 | データタイプ | 説明 |
|-----------|------------|------|
| `sample_vital.csv` | バイタル | 体温、血圧、脈拍などのサンプル |
| `sample_meal.csv` | 食事 | 食事摂取量のサンプル |
| `sample_careplan.csv` | ケアプラン | ケアプランデータのサンプル |
| `sample_data_analysis.csv` | データ分析 | データ分析リクエストのサンプル |

### 📈 実データファイル（実行結果）

| ファイル名 | 説明 |
|-----------|------|
| `バイタル.csv` | 実際のバイタルデータ（1446件） |
| `careplan_results.csv` | ケアプラン送信結果（1050件） |
| `careplan_details.csv` | ケアプラン詳細抽出結果 |
| `data_analysis_results.csv` | データ分析結果（68件） |
| `send_results.csv` | 一括送信結果（427件） |
| `request_data.csv` | リクエストデータ（242件） |
| `response_data.csv` | レスポンスデータ（179件） |

### 🔧 その他

| ファイル名 | 説明 |
|-----------|------|
| `requirements.txt` | Python依存パッケージ一覧 |
| `send-careplan-data.ps1` | PowerShellスクリプト（ケアプラン送信） |
| `send-meal-data.ps1` | PowerShellスクリプト（食事データ送信） |
| `send-water-data.ps1` | PowerShellスクリプト（水分データ送信） |

---

## 🚀 各ツールの詳細説明

### 1️⃣ 単一データ送信ツール（基本）

**ファイル**: `send_csv_to_webhook.py`

#### 概要
1つのCSVファイルを指定してWebhook APIに送信する基本ツールです。

#### 使い方

**対話モード（推奨）:**
```powershell
# バッチファイルで実行
send_data_interactive.bat

# またはPythonで直接実行
python send_csv_to_webhook.py
```

**コマンドライン:**
```powershell
python send_csv_to_webhook.py --file バイタル.csv --type vital
```

#### 対応データタイプ
- `vital` - バイタル（体温、血圧、脈拍）
- `meal` - 食事
- `water` - 水分
- `bathing` - 入浴
- `medication` - 服薬
- `excretion` - 排泄
- その他カスタムタイプ

#### 入力CSVフォーマット

**バイタルデータの例:**
```csv
所属No,所属名称,利用者No,利用者名,実施日時,体温,血圧,脈拍,SpO2
5300,チャームプレミア御影,4766,津田　康,2024-07-01 09:10:00,36.5,131/65,78,97
```

**食事データの例:**
```csv
所属No,所属名称,利用者No,利用者名,実施日時,食事,主,副,水分種類,水分量
5300,チャームプレミア御影,4766,津田　康,2024-07-01 8:00:00,朝食,10,10,牛乳+茶,350cc
```

**必須カラム:**
- `利用者名` - 利用者の名前
- `実施日時` - データ記録日時（YYYY-MM-DD HH:MM:SS形式）

#### 詳細ドキュメント
→ 本ファイルの後半セクション参照

---

### 2️⃣ 一括データ送信ツール（最重要）⭐⭐⭐

**ファイル**: `send_all_data.py`

#### 概要
複数のCSVファイルを自動的に検出・統合し、全利用者分のデータを一括送信する最も強力なツールです。

#### 特徴
- ✅ **複数ファイル自動統合**: 同じデータタイプの複数CSVを自動マージ
- ✅ **日付付きファイル名対応**: `20250703_バイタル_入居者軸.csv` のような形式に対応
- ✅ **13種類のデータタイプ対応**: vital, meal, water, bathing, medication, excretion, weight, treatment_plan, treatment_record, eye_drops, sleep, incident, care_schedule
- ✅ **利用者別自動送信**: CSVから利用者名を自動抽出し、利用者ごとに送信
- ✅ **プログレス表示**: リアルタイムで進捗確認

#### 使い方

```powershell
# バッチファイルで実行（推奨）
send_data.bat

# またはPythonで直接実行
python send_all_data.py
```

#### 対応ファイル名パターン

| データタイプ | ファイル名パターン |
|------------|------------------|
| vital | `バイタル.csv`, `*_バイタル_*.csv` |
| meal | `食事.csv`, `*_食事_*.csv` |
| water | `水分.csv`, `*_水分_*.csv` |
| weight | `体重.csv`, `*_体重_*.csv` |
| excretion | `排泄.csv`, `*_排泄_*.csv` |
| medication | `服薬.csv`, `*_服薬_*.csv` |
| treatment_plan | `処置予定.csv`, `*_処置予定_*.csv` |
| treatment_record | `処置記録.csv`, `*_処置記録_*.csv`, `*_ケア実績_*.csv` |
| eye_drops | `点眼.csv`, `*_点眼_*.csv` |
| bathing | `入浴.csv`, `*_入浴_*.csv` |
| sleep | `睡眠.csv`, `*_睡眠_*.csv`, `ArchiveData_*_*_*.csv` |
| incident | `インシデント.csv`, `*_インシデント_*.csv` |
| care_schedule | `ケア予定.csv`, `*_ケア予定_*.csv`, `*_ケア予定実績_*.csv` |

**※ すべて任意です。存在するファイルのみ処理されます。**

#### 実行例

```
============================================================
介護施設データ一括送信ツール v2.6
============================================================

✓ 検出されたファイル:
  - バイタル.csv (1446件)
  - 20250703_ケア実績_入居者軸.csv (245件)
  - 食事.csv (890件)

✓ 利用者を抽出中...
  検出された利用者: 23名

[1/23] 津田　康 のデータを送信中...
  ✓ vital: 送信成功 (100件)
  ✓ meal: 送信成功 (90件)
  ✓ treatment_record: 送信成功 (25件)

[2/23] 山田花子 のデータを送信中...
  ...

✓ すべての処理が完了しました
結果: send_results.csv に保存されました
```

#### 詳細ドキュメント
→ [README_batch_send.md](README_batch_send.md)

---

### 3️⃣ ケアプラン送信ツール

**ファイル**: `send_careplan_to_api.py`

#### 概要
ケアプランデータをCSVから読み込み、AI処理用APIに送信します。

#### 使い方

```powershell
# バッチファイルで実行
send-careplan.bat

# またはPythonで直接実行
python send_careplan_to_api.py sample_careplan.csv
```

#### 入力CSVフォーマット

```csv
名前,vital,meal,water,treatment_plan,前回ケアプラン:previous_care_plan,...
山田太郎,血圧:125-138/72-82...,朝食:7-9割...,1日平均900-1100ml...,褥瘡予防:2時間ごと...,要介護3...
```

**必須カラム:**
- `名前` - 利用者名

**任意カラム（13種類のデータタイプ）:**
- `vital`, `meal`, `water`, `weight`, `excretion`, `medication`, `treatment_plan`, `treatment_record`, `eye_drops`, `bathing`, `sleep`, `care_schedule`, `incident`

**任意カラム（アセスメント情報）:**
- `今回ケアアセスメントまとめ:this_time_care_assessment`
- `今回生活アセスメントまとめ:this_time_life_assessment`
- `前回ケアプラン:previous_care_plan`

#### 出力
- `careplan_results.csv` - 送信結果とAI生成されたケアプラン

#### 詳細ドキュメント
→ [README_careplan.md](README_careplan.md)

---

### 4️⃣ データ分析送信ツール

**ファイル**: `send_data_analysis.py`

#### 概要
データ分析APIに複数のリクエストを一括送信し、AI分析結果を取得します。

#### 使い方

```powershell
# バッチファイルで実行
send-data-analysis.bat

# またはPythonで直接実行
python send_data_analysis.py sample_data_analysis.csv
```

#### 入力CSVフォーマット

```csv
name,type,apiRequest
津田　康,bathing,"{\"type\":\"bathing\",\"start\":\"2025-08-01\",\"end\":\"2025-11-12\",\"data\":[...]}"
```

**必須カラム:**
- `name` - 利用者名
- `type` - データタイプ
- `apiRequest` - APIリクエストのJSON（文字列形式）

#### 出力
- `data_analysis_results.csv` - 送信結果とAI分析結果

#### 詳細ドキュメント
→ [README_data_analysis.md](README_data_analysis.md)

---

### 5️⃣ ケアプラン詳細抽出ツール

**ファイル**: `extract_careplan_details.py`

#### 概要
ケアプラン送信結果から詳細情報を抽出し、CSVに整形します。

#### 使い方

```powershell
# バッチファイルで実行
extract-careplan-details.bat

# またはPythonで直接実行
python extract_careplan_details.py careplan_results.csv
```

#### 詳細ドキュメント
→ [README_careplan_details.md](README_careplan_details.md)

---

## 📦 CSVファイルを読み込んでWebhook APIにデータを送信するPythonスクリプトです。

---

## 📦 セットアップ

### 必要な環境

- **Python**: 3.6以上
- **requests**: HTTPライブラリ

### インストール手順

```powershell
# 1. Pythonがインストールされているか確認
python --version

# 2. 依存パッケージをインストール
pip install -r requirements.txt
```

**requirements.txt の内容:**
```
requests
chardet
```

---

## 📥 入力CSVファイルの形式

### 共通ルール

すべてのCSVファイルで以下のルールが適用されます：

1. **1行目**: ヘッダー行（カラム名）
2. **2行目以降**: データ行
3. **エンコーディング**: UTF-8（BOM付き/なし）またはShift-JIS
4. **日付形式**: `YYYY-MM-DD HH:MM:SS` または `YYYY/MM/DD HH:MM`

### 1. バイタルデータ（vital）

**ファイル名**: `バイタル.csv` または `*_バイタル_*.csv`

```csv
所属No,所属名称,利用者No,利用者名,実施日時,体温,血圧,脈拍,SpO2,呼吸,酸素吸入
5300,チャームプレミア御影,4766,津田　康,2024-07-01 09:10:00,36.5,131/65,78,97,NULL,NULL
```

**必須カラム:**
- `利用者名` - 利用者の名前
- `実施日時` - 測定日時

**任意カラム:**
- `体温`, `血圧`, `脈拍`, `SpO2`, `呼吸`, `酸素吸入`

### 2. 食事データ（meal）

**ファイル名**: `食事.csv` または `*_食事_*.csv`

```csv
所属No,所属名称,利用者No,利用者名,実施日時,食事,主,副,水分種類,水分量,食前･食後
5300,チャームプレミア御影,4766,津田　康,2024-07-01 8:00:00,朝食,10,10,牛乳+茶+水,350cc,食前
```

**必須カラム:**
- `利用者名`, `実施日時`

**任意カラム:**
- `食事`, `主`, `副`, `水分種類`, `水分量`, `食前･食後`

### 3. 水分データ（water）

**ファイル名**: `水分.csv` または `*_水分_*.csv`

```csv
所属No,所属名称,利用者No,利用者名,実施日時,水分種類,水分量
5300,チャームプレミア御影,4766,津田　康,2024-07-01 10:00:00,お茶,200cc
```

### 4. ケアプランデータ（careplan）

**ファイル名**: `sample_careplan.csv`

```csv
名前,vital,meal,water,前回ケアプラン:previous_care_plan,今回ケアアセスメントまとめ:this_time_care_assessment
山田太郎,血圧:125-138/72-82...,朝食:7-9割...,1日平均900-1100ml...,要介護3...,要介護3継続...
```

**必須カラム:**
- `名前` - 利用者名

**任意カラム（13種類）:**
- `vital`, `meal`, `water`, `weight`, `excretion`, `medication`, `treatment_plan`, `treatment_record`, `eye_drops`, `bathing`, `sleep`, `care_schedule`, `incident`

**任意カラム（アセスメント）:**
- `前回ケアプラン:previous_care_plan`
- `今回ケアアセスメントまとめ:this_time_care_assessment`
- `今回生活アセスメントまとめ:this_time_life_assessment`

### 5. データ分析リクエスト（data_analysis）

**ファイル名**: `sample_data_analysis.csv`

```csv
name,type,apiRequest
津田　康,bathing,"{\"type\":\"bathing\",\"start\":\"2025-08-01\",\"end\":\"2025-11-12\",\"data\":[{\"datetime\":\"2025/09/01 19:17\",\"bathingMethod\":\"一般浴\"}]}"
```

**必須カラム:**
- `name` - 利用者名
- `type` - データタイプ
- `apiRequest` - JSON形式のAPIリクエスト（文字列）

---

## 🎨 使い方詳細

### 方法1: 対話モード（推奨・初心者向け）

引数なしで実行すると、対話的にファイルとデータタイプを選択できます：

```bash
python send_csv_to_webhook.py
```

または、Windowsバッチファイルで：

```cmd
send_data_interactive.bat
```

**対話モードの実行例：**

```
============================================================
CSV to Webhook 送信ツール - 対話モード
============================================================

CSVファイルのパス: バイタル.csv

データタイプを入力してください:
  例: vital, meal, water, bathing など
  よく使われるタイプ:
    - vital   : バイタルデータ
    - meal    : 食事データ
    - water   : 水分データ
    - bathing : 入浴データ

データタイプ: vital

カスタムURLとAPIキーを使用しますか？ (y/N): n
```

### 方法2: コマンドライン引数（上級者向け）

```bash
python send_csv_to_webhook.py --file <CSVファイル> --type <データタイプ>
```

### 使用例

#### 1. バイタルデータを送信

```bash
python send_csv_to_webhook.py --file バイタル.csv --type vital
```

#### 2. 食事データを送信

```bash
python send_csv_to_webhook.py --file 食事.csv --type meal
```

#### 3. 水分データを送信

```bash
python send_csv_to_webhook.py --file 水分.csv --type water
```

#### 4. 入浴データを送信

```bash
python send_csv_to_webhook.py --file 入浴.csv --type bathing
```

#### 5. カスタムURLとAPIキーを指定

```bash
python send_csv_to_webhook.py \
  --file data.csv \
  --type custom \
  --url https://example.com/webhook \
  --key your-api-key
```

#### 6. 利用者名でフィルタリング

特定の利用者のデータのみを送信：

```bash
# 利用者名「津田　康」のデータのみ送信
python send_csv_to_webhook.py --file バイタル.csv --type vital --filter-name "津田　康"

# 短縮形
python send_csv_to_webhook.py -f 食事.csv -t meal -n "津田　康"
```

#### 7. 期間を手動で指定

```bash
python send_csv_to_webhook.py \
  --file バイタル.csv \
  --type vital \
  --start-date 2024/07/01 \
  --end-date 2024/08/31
```

## オプション

| オプション | 短縮形 | 説明 | デフォルト値 |
|----------|--------|------|------------|
| `--file` | `-f` | CSVファイルのパス（コマンドライン時必須） | - |
| `--type` | `-t` | データのタイプ名（コマンドライン時必須） | - |
| `--filter-name` | `-n`, `--name` | 利用者名でフィルタリング | フィルタなし |
| `--url` | `-u` | Webhook APIのURL | 設定済みURL |
| `--key` | `-k` | APIキー | 設定済みキー |
| `--encoding` | `-e` | CSVファイルのエンコーディング | utf-8-sig |
| `--start-date` | - | 開始日（YYYY/MM/DD形式） | 自動取得 |
| `--end-date` | - | 終了日（YYYY/MM/DD形式） | 自動取得 |

**※ 引数なしで実行すると対話モードになります**

## データタイプ

データタイプは**文字列で自由に指定**できます。

よく使われるタイプ：

- `vital`: バイタルデータ
- `meal`: 食事データ
- `water`: 水分データ
- `bathing`: 入浴データ
- `medication`: 服薬データ
- `excretion`: 排泄データ
- `weight`: 体重データ
- `treatment_plan`: 処置予定
- `treatment_record`: 処置記録
- `eye_drops`: 点眼
- `sleep`: 睡眠
- `care_schedule`: ケア予定
- `incident`: インシデント
- その他任意のカスタムタイプ名（例: `medication`, `activity`, `exercise` など）

---

## 📤 出力ファイル

### 送信結果CSV

各ツールは実行結果をCSVファイルに保存します：

| ツール | 出力ファイル | 内容 |
|-------|------------|------|
| 一括データ送信 | `send_results.csv` | 送信成功/失敗の記録 |
| ケアプラン送信 | `careplan_results.csv` | AI生成されたケアプラン |
| データ分析送信 | `data_analysis_results.csv` | AI分析結果 |
| ケアプラン詳細抽出 | `careplan_details.csv` | 抽出された詳細データ |

---

## 動作の流れ

1. CSVファイルを読み込み
2. レコードをJSON形式に変換
3. 日付範囲を自動取得（または手動指定）
4. Webhook APIにPOSTリクエストを送信
5. 結果を表示
6. 結果をCSVに保存

## エラー処理

- ファイルが見つからない場合
- CSVの読み込みに失敗した場合
- APIリクエストに失敗した場合

これらのエラーは適切なメッセージとともに表示されます。

## 出力例

```
CSVファイルを読み込んでいます: バイタル.csv
✓ CSVファイルを読み込みました: 100件のレコード

--- リクエスト情報 ---
URL: https://dev.charmcc-nttdxpn.com/webhook-test/1dc417fd-c674-4244-9a9b-4a26f4d466e2
データタイプ: vital
期間: 2024/07/01 ~ 2024/08/31
レコード数: 100件
----------------------

✓ リクエストが正常に送信されました
ステータスコード: 200

✓ 処理が完了しました
```

---

## ⚠️ 注意事項

- CSVファイルは必ず1行目にヘッダー行が必要です
- 日付フィールドは「実施日時」または「日時」というカラム名である必要があります
- 空の値は自動的に`null`に変換されます
- 数値型のカラム（主、副、利用者No、所属No）は自動的に整数型に変換されます
- 日本語を含むデータは自動的にUTF-8エンコーディングで送信されます
- API送信のタイムアウトは300秒（5分）です（AI処理のため）

---

## 🔧 トラブルシューティング

### 文字化けする場合

CSVファイルのエンコーディングを確認し、`--encoding`オプションで指定してください：

```bash
python send_csv_to_webhook.py --file data.csv --type vital --encoding shift-jis
```

### API接続エラー

- Webhook URLとAPIキーが正しいか確認してください
- ネットワーク接続を確認してください
- ファイアウォール設定を確認してください

### ファイルが見つからないエラー

- ファイルパスが正しいか確認してください
- 日本語のパスやスペースが含まれる場合は、引用符で囲んでください
- 相対パスを使用する場合は、スクリプトと同じフォルダにファイルがあるか確認してください

### Pythonがインストールされていない

Windows の場合：
1. [Python公式サイト](https://www.python.org/)からダウンロード
2. インストール時に「Add Python to PATH」にチェック
3. `python --version`で確認

### requestsモジュールがない

```powershell
pip install requests
```

---

## 📚 関連ドキュメント

- [QUICKSTART.md](QUICKSTART.md) - 最も簡単な使い方
- [README_batch_send.md](README_batch_send.md) - 一括データ送信の詳細
- [README_careplan.md](README_careplan.md) - ケアプラン送信の詳細
- [README_data_analysis.md](README_data_analysis.md) - データ分析送信の詳細
- [README_careplan_details.md](README_careplan_details.md) - ケアプラン詳細抽出の詳細

---

## 📞 サポート

問題が発生した場合は、以下を確認してください：

1. ✓ Pythonがインストールされているか（`python --version`）
2. ✓ `pip install -r requirements.txt` を実行したか
3. ✓ CSVファイルが正しい形式か（1行目はヘッダー）
4. ✓ インターネット接続が有効か
5. ✓ ファイルパスに日本語が含まれていないか

それでも解決しない場合は、エラーメッセージをコピーして管理者に連絡してください。

---

## ライセンス

このプロジェクトは内部利用を目的としています。

