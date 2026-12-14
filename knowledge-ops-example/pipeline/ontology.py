"""온톨로지 층: 객체·링크·액션·판정 로직.

  python3 pipeline/ontology.py check                          # 링크 무결성 검사
  python3 pipeline/ontology.py judge "선발 매출 기준" C-001     # 판정 (근거와 함께)
  python3 pipeline/ontology.py act "졸업 판정 기록" --company C-001 --result 졸업 --by "프로그램 담당 B"

객체 속성은 액션으로만 바뀌고, 액션마다 승인 등급과 기록이 붙는다.
판정 로직은 기준값을 지식베이스(knowledge/concepts.json) 한 곳에서 읽는다.
"""
import argparse
import json
import os
import re
import sys

from common import ROOT, load, today

ONT = os.path.join(ROOT, "ontology")


def jload(*p):
    return json.load(open(os.path.join(ONT, *p), encoding="utf-8"))


def jsave(data, *p):
    json.dump(data, open(os.path.join(ONT, *p), "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def objects(t):
    return jload("objects", f"{t}.json")


def check():
    bad = []
    for link in jload("link_types.json"):
        targets = objects(link["to"])
        for oid, o in objects(link["from"]).items():
            v = o.get(link["property"])
            if v and v not in targets:
                bad.append(f"{oid}.{link['property']} → {v} 없음")
    print("링크 무결성: 이상 없음" if not bad else "\n".join(bad))
    return not bad


def judge(fn, oid):
    c = objects("기업").get(oid)
    if not c:
        return "판정 불가", f"{oid} 객체 없음"
    concepts = load("concepts.json")
    if fn == "선발 매출 기준":
        rule = concepts["선발 심사 매출 기준"]["definition"]
        m = re.search(r"최근 6개월 월평균 (\d+)천만 원 이상", rule)
        if not m:
            return "판정 불가", f"현재 기준 「{rule}」에 필요한 속성이 객체에 없음"
        threshold = int(m.group(1)) * 1000
        ok = c["monthly_revenue_6m_avg"] >= threshold
        return ("충족" if ok else "미충족"), f"기준 「{rule}」(근거 {concepts['선발 심사 매출 기준']['source']}) · {c['name']} 최근 6개월 월평균 {c['monthly_revenue_6m_avg']}만 원"
    if fn == "후속 지원 대상":
        if "후속 지원" not in concepts:
            return "판정 불가", "지식베이스에 「후속 지원」 정의가 없음"
        ok = c["stage"] == "수료"
        return ("대상" if ok else "대상 아님"), f"정의 「{concepts['후속 지원']['definition']}」 · {c['name']} 단계 {c['stage']}"
    return "판정 불가", f"판정 로직 「{fn}」 없음"


def act(name, params, by):
    spec = jload("action_types.json")[name]
    if spec["tier"] != "자동" and by == "자동 반영":
        raise SystemExit(f"「{name}」은 {spec['tier']} 등급이라 --by 로 확인한 사람을 적어야 합니다.")
    if name == "졸업 판정 기록":
        comps = objects("기업")
        c = comps.get(params["company"])
        if not c or c["stage"] != "수료":
            raise SystemExit(f"전제 조건 위반: {spec['precondition']}")
        before = c["graduated"]
        c["graduated"] = params["result"] == "졸업"
        jsave(comps, "objects", "기업.json")
        change = f"{params['company']}.graduated {before} → {c['graduated']}"
    elif name == "미팅 기록":
        if params["company"] not in objects("기업"):
            raise SystemExit(f"전제 조건 위반: {spec['precondition']}")
        ms = objects("미팅")
        mid = f"M-{len(ms) + 1:03d}"
        ms[mid] = {"date": params["date"], "company": params["company"], "topic": params["topic"], "decision": None}
        jsave(ms, "objects", "미팅.json")
        change = f"{mid} 생성"
    with open(os.path.join(ONT, "action_log.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps({"date": today(), "action": name, "by": by, "tier": spec["tier"], "change": change}, ensure_ascii=False) + "\n")
    print(f"{name}: {change} ({spec['tier']}, {by})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "judge", "act"])
    ap.add_argument("name", nargs="?")
    ap.add_argument("obj", nargs="?")
    ap.add_argument("--company"); ap.add_argument("--result"); ap.add_argument("--date"); ap.add_argument("--topic")
    ap.add_argument("--by", default="자동 반영")
    a = ap.parse_args()
    if a.cmd == "check":
        sys.exit(0 if check() else 1)
    if a.cmd == "judge":
        r, why = judge(a.name, a.obj)
        print(f"{a.name} · {a.obj}: {r}\n- 근거: {why}")
    if a.cmd == "act":
        act(a.name, {k: v for k, v in vars(a).items() if v}, a.by)


if __name__ == "__main__":
    main()
