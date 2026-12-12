#!/usr/bin/env python3
"""JPX「オプション理論価格等情報」から日経225オプション(ラージ)のIV等を data/iv_history/ に保存する。

data/oi_history/ にある日付のうち、まだ無い日だけ取得する（標準ライブラリのみ・冪等）。
出力: data/iv_history/YYYY-MM-DD.csv
列:   report_date,contract,strike,call_iv,put_iv,call_theo,put_theo,call_close,put_close,underlying,base_vol
（darkblue1216-jpg/nikkei225-oi-dashboard の data/iv_history/ と同じ形式）
"""
import csv
import io
import os
import re
import sys
import urllib.error
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OI_DIR = os.path.join(ROOT, "data", "oi_history")
IV_DIR = os.path.join(ROOT, "data", "iv_history")
URL = "https://www.jpx.co.jp/automation/markets/derivatives/option-price/files/ose{d}tp.csv"
FIELDS = ["report_date", "contract", "strike", "call_iv", "put_iv", "call_theo", "put_theo",
          "call_close", "put_close", "underlying", "base_vol"]


def http_get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise
    if data[:9].lower() == b"<!doctype" or data[:5].lower() == b"<html":
        return None  # JPXは無いファイルにHTMLを返す
    return data


def standard_contracts(date_iso):
    with open(os.path.join(OI_DIR, f"{date_iso}.csv"), encoding="utf-8") as f:
        return {r["contract"] for r in csv.DictReader(f) if r["product"] == "standard"}


def main():
    os.makedirs(IV_DIR, exist_ok=True)
    dates = sorted(f[:-4] for f in os.listdir(OI_DIR) if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.csv", f))
    for date_iso in dates:
        out = os.path.join(IV_DIR, f"{date_iso}.csv")
        if os.path.exists(out):
            continue
        d = date_iso.replace("-", "")
        try:
            raw = http_get(URL.format(d=d))
        except Exception as e:
            print(f"{date_iso}: error {e}", file=sys.stderr)
            continue
        if raw is None:
            print(f"{date_iso}: not published yet")
            continue
        want = standard_contracts(date_iso)
        rows = []
        for r in csv.reader(io.StringIO(raw.decode("cp932", errors="replace"))):
            if len(r) < 17 or r[0].strip() != "NK225E":
                continue
            contract = r[2].strip()[2:6]
            if contract not in want:
                continue
            try:
                rows.append({
                    "report_date": d, "contract": contract, "strike": int(float(r[3])),
                    "call_iv": float(r[14]), "put_iv": float(r[9]),
                    "call_theo": float(r[13]), "put_theo": float(r[8]),
                    "call_close": float(r[11]), "put_close": float(r[6]),
                    "underlying": float(r[15]), "base_vol": float(r[16]),
                })
            except ValueError:
                continue
        if not rows:
            print(f"{date_iso}: no matching rows")
            continue
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(rows)
        print(f"wrote {out} ({len(rows)} rows)")


if __name__ == "__main__":
    sys.exit(main())
