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
print('  TEXT:', txt[:3000])
for m in list(re.finditer('日経225',t2))[:3]:
    print('  RAW:', re.sub(r'\s+',' ',t2[max(0,m.start()-300):m.start()+1500]))
print('  links:', sorted(set(re.findall(r'href="([^"]*(?:F=|disptype|future)[^"]*)"',t)))[:40])
print('  scripts:', sorted(set(re.findall(r'src="([^"]+\.js[^"]*)"',t)))[:20])
PY
done <<'URLS'
https://port.jpx.co.jp/jpxhp/main/index.aspx?F=future&disptype=day_through
https://port.jpx.co.jp/jpxhp/main/index.aspx?F=future&disptype=day
https://port.jpx.co.jp/jpxhp/main/index.aspx?F=future&disptype=night
URLS
