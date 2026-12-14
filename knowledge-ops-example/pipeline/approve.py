"""③ 담당자 승인 → ④ 지식베이스 반영.

사용:
  python3 pipeline/approve.py list
  python3 pipeline/approve.py auto                      # 「자동」 등급만 반영
  python3 pipeline/approve.py ok P-003 --by "담당자 A"   # 확인·승인한 제안 반영
  python3 pipeline/approve.py reject P-004 --by "리드 C" --reason "다음 분기로 보류"
승인 기록(누가·언제·출처)은 카드의 history에 남는다.
"""
import argparse
import json
import os

from common import PROPOSALS, load, save, today


def latest():
    days = sorted(d for d in os.listdir(PROPOSALS) if not d.startswith("."))
    if not days:
        raise SystemExit("제안이 없습니다. 먼저 pipeline/ingest.py를 실행하세요.")
    return os.path.join(PROPOSALS, days[-1], "proposals.json")


def apply(p, by):
    concepts = load("concepts.json")
    entry = {"date": today(), "by": by, "source": p["source"], "proposal": p["id"]}
    if p["kind"] == "일정":
        sched = load("schedule.json")
        sched["schedule"].append({"text": p["text"], **entry})
        save("schedule.json", sched)
        return
    if p["kind"] == "용어":
        name, _, definition = p["text"].partition("=")
        name, definition = name.strip(), definition.strip()
        card = concepts.setdefault(name, {"aliases": [], "definition": "", "status": "확정", "source": p["source"], "owner": by, "history": []})
        card["history"].append({"change": f"정의: {card['definition'] or '(신규)'} → {definition}", **entry})
        card["definition"], card["source"] = definition, p["source"]
    elif p["kind"] == "기준 변경":
        card = concepts["선발 심사 매출 기준"]
        new = p["text"].split("「")[-1].split("」")[0]
        card["history"].append({"change": f"{card['definition']} → {new}", **entry})
        card["definition"], card["source"] = new, p["source"]
    elif p["kind"] == "결정":
        card = concepts["성장 프로그램"]
        card["history"].append({"change": f"결정 추가: {p['text']}", **entry})
    save("concepts.json", concepts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "auto", "ok", "reject"])
    ap.add_argument("pid", nargs="?")
    ap.add_argument("--by", default="자동 반영")
    ap.add_argument("--reason", default="")
    a = ap.parse_args()
    path = latest()
    props = json.load(open(path, encoding="utf-8"))
    if a.cmd == "list":
        for p in props:
            print(f"{p['id']} [{p['status']}] {p['tier']} · {p['kind']} · {p['text']}")
        return
    targets = [p for p in props if p["status"] == "대기" and (p["tier"] == "자동" if a.cmd == "auto" else p["id"] == a.pid)]
    if not targets:
        raise SystemExit("대상 제안이 없습니다.")
    for p in targets:
        if a.cmd == "reject":
            p["status"], p["reason"] = "반려", a.reason
        else:
            if p["tier"] == "승인 요청" and a.by == "자동 반영":
                raise SystemExit(f"{p['id']}는 승인 요청 등급이라 --by 로 승인자를 적어야 합니다.")
            apply(p, a.by)
            p["status"] = "반영"
        print(f"{p['id']} → {p['status']}")
    json.dump(props, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
