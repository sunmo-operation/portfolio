"""⑤ 답변·판단 제안.

지식베이스에서 개념을 찾아 정의·확정도·근거·변경 이력과 함께 답한다.
찾지 못하면 지어내지 않고 「없음」으로 답한 뒤 질문을 unanswered.jsonl에 남긴다.
사용: python3 pipeline/ask.py "졸업 기업이 뭐야?"
"""
import json
import os
import sys

from common import KNOW, load, today


def find(question, concepts):
    hits = []
    for name, card in concepts.items():
        keys = [name] + card.get("aliases", [])
        score = max((len(k) for k in keys if k in question), default=0)
        if score:
            hits.append((score, name, card))
    return sorted(hits, key=lambda x: -x[0])


def rules_for(name):
    path = os.path.join(KNOW, "rules.md")
    return [l.strip("- \n") for l in open(path, encoding="utf-8") if l.startswith("- ") and f"[{name}]" in l]


def answer(question):
    concepts = load("concepts.json")
    hits = find(question, concepts)
    if not hits:
        with open(os.path.join(KNOW, "unanswered.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"date": today(), "question": question}, ensure_ascii=False) + "\n")
        return "지식베이스에 없습니다. 질문을 기록해 두었고, 담당자 확인 뒤 추가합니다."
    _, name, card = hits[0]
    out = [f"{name}: {card['definition']}", f"- 확정도: {card['status']} · 담당: {card['owner']}", f"- 근거: {card['source']}"]
    if card["history"]:
        h = card["history"][-1]
        out.append(f"- 최근 변경: {h['change']} ({h['date']}, {h['by']} 승인)")
    out += [f"- 적용 규칙: {r}" for r in rules_for(name)]
    return "\n".join(out)


if __name__ == "__main__":
    print(answer(" ".join(sys.argv[1:]) or "성장 프로그램"))
