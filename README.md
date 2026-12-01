# jpx-oi-daily

日本取引所グループ（JPX）が公開している「日経225オプション 建玉残高」のExcel（`YYYYMMDDopen_interest.xlsx`）を、毎営業日に自動で取得して保存するリポジトリです。

## しくみ
- `scripts/fetch_oi.py`（Python標準ライブラリのみ）が JPX のページから `YYYYMMDDopen_interest.xlsx` のリンクを探し、未保存の日付だけを `data/YYYYMMDD_open_interest.xlsx` として保存します。
- 保存前に、ファイル先頭が `PK`（xlsx形式）であること・10KB以上であることを確認します。
- `data/latest.txt` に保存済みの最新日付（YYYY-MM-DD）を書きます。
- 取得するのは **建玉残高状況（概算）** です。JPXでは19:21ごろ（JST）に公表されます（ページ上の掲載予定時刻は20:00）。概算値なので、あとで確定値と銘柄別にわずかにずれることがあります。
- GitHub Actions（`.github/workflows/fetch.yml`）が平日の日本時間 19:07 に見張りジョブを1回起動し、当日のファイルが出るまで45秒おきにJPXを確認します（最長およそ50分）。予備として 19:22〜19:57 に5分おき、17:00〜23:30 に30分おきにも実行し、新しいファイルがあれば `OI YYYY-MM-DD` としてコミットします。手動実行も可能です。

## データの出どころ
JPX「デリバティブ 建玉残高状況」  
https://www.jpx.co.jp/markets/derivatives/trading-volume/

データの権利は株式会社日本取引所グループ／大阪取引所に帰属します。
