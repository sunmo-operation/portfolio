"""① 원자료 수집 → ② 변경 제안.

data/raw의 회의록·메일에서 「일정:」「용어:」「결정:」「기준 변경:」 줄을 찾아
승인 등급을 붙인 변경 제안을 proposals/<날짜>/에 남긴다. 지식베이스는 건드리지 않는다.
"""
import json
import os
import re

from common import PROPOSALS, RAW, load, today

KINDS = ("일정", "용어", "결정", "기준 변경")


def parse(path):
    found = []
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^\s*-\s*(일정|용어|결정|기준 변경):\s*(.+)$", line)
        if m:
            found.append((m.group(1), m.group(2).strip()))
    return found


def main():
    tiers = load("approval_tiers.json")
    out_dir = os.path.join(PROPOSALS, today())
    os.makedirs(out_dir, exist_ok=True)
    proposals = []
    for name in sorted(os.listdir(RAW)):
        if not name.endswith(".md"):
            continue
        for kind, text in parse(os.path.join(RAW, name)):
            proposals.append({
                "id": f"P-{len(proposals) + 1:03d}",
                "kind": kind,
                "text": text,
                "source": f"data/raw/{name}",
                "tier": tiers[kind]["tier"],
                "why": tiers[kind]["why"],
                "status": "대기",
            })
    with open(os.path.join(out_dir, "proposals.json"), "w", encoding="utf-8") as f:
        json.dump(proposals, f, ensure_ascii=False, indent=2)
    lines = [f"# 변경 제안 {today()}", "", "| ID | 종류 | 승인 등급 | 내용 | 출처 |", "|---|---|---|---|---|"]
    lines += [f"| {p['id']} | {p['kind']} | {p['tier']} | {p['text']} | {p['source']} |" for p in proposals]
    with open(os.path.join(out_dir, "summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"제안 {len(proposals)}건 → proposals/{today()}/")
    for tier in ("자동", "담당자 확인", "승인 요청"):
        print(f"  {tier}: {sum(p['tier'] == tier for p in proposals)}건")


if __name__ == "__main__":
    main()
