"""동행복권에서 연금복권720+ 당첨번호를 받아 data.json에 새 회차를 추가한다."""
import json
import re
import sys
import urllib.request
from pathlib import Path

URL = "https://dhlottery.co.kr/pt720/selectPstPt720WnList.do"
DATA = Path(__file__).resolve().parent.parent / "data.json"


def fetch():
    req = urllib.request.Request(URL, headers={
        "User-Agent": "Mozilla/5.0",
        "X-Requested-With": "XMLHttpRequest",
        "Referer": "https://dhlottery.co.kr/pt720/result",
    })
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)["data"]["result"]


def to_row(x):
    ymd = x["psltRflYmd"]
    row = {"n": int(x["psltEpsd"]), "date": f"{ymd[:4]}-{ymd[4:6]}-{ymd[6:]}",
           "grp": int(x["wnBndNo"]), "num": x["wnRnkVl"], "bonus": x["bnsRnkVl"]}
    ok = 1 <= row["grp"] <= 5 and re.fullmatch(r"\d{6}", row["num"]) and re.fullmatch(r"\d{6}", row["bonus"])
    return row if ok else None


def main():
    rows = json.loads(DATA.read_text(encoding="utf-8"))
    have = {r["n"] for r in rows}
    added = [r for r in map(to_row, fetch()) if r and r["n"] not in have]
    if not added:
        print(f"새 회차 없음 (최신 {max(have)}회)")
        return
    rows = sorted(rows + added, key=lambda r: r["n"])
    DATA.write_text("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n", encoding="utf-8")
    print("추가:", ", ".join(f"{r['n']}회" for r in sorted(added, key=lambda r: r["n"])))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("갱신 실패:", e, file=sys.stderr)
        sys.exit(1)
