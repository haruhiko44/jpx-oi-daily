#!/bin/bash
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
mkdir -p out
i=0
while read -r u; do
  i=$((i+1))
  code=$(curl -sL -A "$UA" -H "Accept-Language: ja" --max-time 30 -o out/$i.html -w "%{http_code} %{size_download} %{url_effective}" "$u")
  echo "=== [$i] $u -> $code"
  python3 - out/$i.html <<'PY'
import re,sys,html
t=open(sys.argv[1],encoding='utf-8',errors='replace').read()
t2=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
txt=html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',t2)))
for kw in ['始値','Open','日中','ナイト','夜間','ディレイ','遅延','終値','清算']:
    for m in list(re.finditer(kw,txt))[:2]:
        print(f'  [{kw}] ...{txt[max(0,m.start()-150):m.start()+250]}...')
print('  json/xhr hints:', sorted(set(re.findall(r'["\'](/[^"\']*(?:json|api|ajax|Ajax|\.aspx\?[^"\']*)[^"\']*)["\']',t)))[:20])
PY
done <<'URLS'
https://quote.jpx.co.jp/jpxhp/main/index.aspx?f=futures_price
https://quote.jpx.co.jp/jpxhp/main/index.aspx?F=futures_price
https://kabutan.jp/stock/kabuka?code=0950
https://kabutan.jp/stock/?code=0950
https://finance.yahoo.co.jp/quote/O225.OS
https://www.nikkei.com/markets/worldidx/chart/nk225f/
https://nikkei225jp.com/chart/
https://query1.finance.yahoo.com/v8/finance/chart/NIY=F?interval=1d&range=5d
URLS
