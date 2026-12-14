"""실제 업무 질문 묶음으로 답의 근거와 정확도를 확인한다.
답에 꼭 들어가야 할 사실(must)이 모두 있으면 통과. 지식베이스에 없는 질문은 「없음」이라고 답해야 통과다.
"""
import json
import os
import sys

from ask import answer
from ontology import judge
from common import ROOT


def main():
    qs = json.load(open(os.path.join(ROOT, "eval", "questions.json"), encoding="utf-8"))
    ok = 0
    for item in qs:
        a = answer(item["q"])
        passed = all(m in a for m in item["must"])
        ok += passed
        print(f"{'통과' if passed else '실패'} · {item['q']}")
    js = json.load(open(os.path.join(ROOT, "eval", "judgments.json"), encoding="utf-8"))
    jok = 0
    for j in js:
        r, _ = judge(j["fn"], j["obj"])
        passed = r == j["expect"]
        jok += passed
        print(f"{'통과' if passed else '실패'} · 판정 {j['fn']} {j['obj']} → {r}")
    print(f"\n질문 {ok}/{len(qs)} · 판정 {jok}/{len(js)} 통과")
    sys.exit(0 if ok == len(qs) and jok == len(js) else 1)


if __name__ == "__main__":
    main()
