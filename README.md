# jpx-oi-daily

日本取引所グループ（JPX）が公開している「日経225オプション 建玉残高」のExcel（`YYYYMMDDopen_interest.xlsx`）を、毎営業日に自動で取得して保存するリポジトリです。

## しくみ
- `scripts/fetch_oi.py`（Python標準ライブラリのみ）が JPX のページから `YYYYMMDDopen_interest.xlsx` のリンクを探し、未保存の日付だけを `data/YYYYMMDD_open_interest.xlsx` として保存します。
- 保存前に、ファイル先頭が `PK`（xlsx形式）であること・10KB以上であることを確認します。
- `data/latest.txt` に保存済みの最新日付（YYYY-MM-DD）を書きます。
- GitHub Actions（`.github/workflows/fetch.yml`）が平日の日本時間 17:00〜23:30 に30分おきに実行し、新しいファイルがあれば `OI YYYY-MM-DD` としてコミットします。手動実行も可能です。

## データの出どころ
JPX「デリバティブ 建玉残高状況」  
https://www.jpx.co.jp/markets/derivatives/trading-volume/

データの権利は株式会社日本取引所グループ／大阪取引所に帰属します。
