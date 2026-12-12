#!/usr/bin/env python3
"""data/YYYYMMDD_open_interest.xlsx から、日経225オプション(通常/ミニ)の権利行使価格別 CSV を作る。

出力: data/oi_history/YYYY-MM-DD.csv （既にあるものは作り直さない）
列:   report_date,product,put_call,contract,strike,volume,oi,oi_change,oi_prev
（darkblue1216-jpg/nikkei225-oi-dashboard の data/oi_history/ と同じ形式）
必要: openpyxl
"""
import csv
import datetime as dt
import os
import re
import sys

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
HISTORY_DIR = os.path.join(DATA_DIR, "oi_history")
CODE_RE = re.compile(r"^(NIKKEI 225|NK225 MINI)\s+([PC])(\S+)-(\d+)$")
FIELDS = ["report_date", "product", "put_call", "contract", "strike",
          "volume", "oi", "oi_change", "oi_prev"]


def parse_code(name):
    m = CODE_RE.match(name.strip())
    if not m:
        return None
    return ("standard" if m.group(1) == "NIKKEI 225" else "mini",
            "Put" if m.group(2) == "P" else "Call", m.group(3), int(m.group(4)))


def parse_sheet(ws, min_row=7):
    rows = []
    for row in ws.iter_rows(min_row=min_row, values_only=True):
        for offset in (0, 6):  # 左ブロック=プット、右ブロック=コール
            if offset >= len(row):
                continue
            name = row[offset]
            if not name or not isinstance(name, str):
                continue
            parsed = parse_code(name)
            if parsed is None:
                continue
            product, put_call, contract, strike = parsed
            v, oi, chg, prev = row[offset + 1:offset + 5]
            rows.append({"product": product, "put_call": put_call, "contract": contract,
                         "strike": strike, "volume": v or 0, "oi": oi or 0,
                         "oi_change": chg or 0, "oi_prev": prev or 0})
    return rows


def convert(xlsx_path, name_date):
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    report_date = None
    for row in wb["別紙1"].iter_rows(min_row=1, max_row=3, values_only=True):
        for cell in row:
            if isinstance(cell, dt.datetime):
                report_date = cell.strftime("%Y%m%d")
    report_date = report_date or name_date
    rows = parse_sheet(wb["別紙1"]) + parse_sheet(wb["別紙2"])
    if not rows:
        raise RuntimeError(f"no rows parsed from {xlsx_path}")
    for r in rows:
        r["report_date"] = report_date
    return report_date, rows


def main():
    os.makedirs(HISTORY_DIR, exist_ok=True)
    made = 0
    for fn in sorted(os.listdir(DATA_DIR)):
        m = re.match(r"(\d{8})_open_interest\.xlsx$", fn)
        if not m:
            continue
        out = os.path.join(HISTORY_DIR, f"{m.group(1)[:4]}-{m.group(1)[4:6]}-{m.group(1)[6:]}.csv")
        if os.path.exists(out):
            continue
        try:
            _, rows = convert(os.path.join(DATA_DIR, fn), m.group(1))
        except Exception as e:
            print(f"skip {fn}: {e}", file=sys.stderr)
            continue
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(rows)
        print(f"wrote {out} ({len(rows)} rows)")
        made += 1
    print(f"{made} new csv")


if __name__ == "__main__":
    sys.exit(main())
