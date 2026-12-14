"""교정 루프: 틀린 답을 바로잡으면 규칙과 시험 질문을 함께 남긴다.

사용:
  python3 pipeline/correct.py "졸업 기업" "수료 기업과 졸업 기업을 같은 말로 답하지 않는다. 졸업은 수료 판정까지 받은 기업만 가리킨다" \
      --test "수료 기업도 졸업 기업이야?" --must "수료 판정까지" --by "리드 C"
규칙은 knowledge/rules.md에 날짜와 함께 쌓이고 ask.py가 해당 개념을 답할 때 함께 붙인다.
시험 질문은 eval/questions.json에 추가돼 같은 실수가 다시 나오면 평가에서 실패한다.
"""
import argparse
import json
import os

from common import KNOW, ROOT, today


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("concept")
    ap.add_argument("rule")
    ap.add_argument("--test", required=True, help="같은 실수를 잡을 시험 질문")
    ap.add_argument("--must", required=True, action="append", help="답에 꼭 들어가야 할 말")
    ap.add_argument("--by", required=True, help="교정한 사람")
    a = ap.parse_args()
    with open(os.path.join(KNOW, "rules.md"), "a", encoding="utf-8") as f:
        f.write(f"- {today()} · [{a.concept}] {a.rule} ({a.by})\n")
    qpath = os.path.join(ROOT, "eval", "questions.json")
    qs = json.load(open(qpath, encoding="utf-8"))
    qs.append({"q": a.test, "must": a.must, "added_by_correction": today()})
    json.dump(qs, open(qpath, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"규칙 추가 · 시험 질문 추가 → 평가 {len(qs)}문항")


if __name__ == "__main__":
    main()
