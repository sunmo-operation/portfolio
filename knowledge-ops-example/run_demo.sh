#!/bin/bash
# 전체 흐름을 처음부터 시연한다: 수집 → 제안 → 승인 → 답변 → 평가
set -e
cd "$(dirname "$0")"
git checkout -- knowledge eval ontology 2>/dev/null || true
rm -rf proposals/*
export KO_TODAY=2027-01-09
python3 pipeline/ontology.py check
python3 pipeline/ingest.py
echo; echo "■ 승인 전 평가"; python3 pipeline/evaluate.py || true
echo; echo "■ 승인"
python3 pipeline/approve.py auto
python3 pipeline/approve.py ok P-002 --by "프로그램 담당 B"
python3 pipeline/approve.py ok P-003 --by "프로그램 담당 B"
python3 pipeline/approve.py ok P-005 --by "리드 C"
python3 pipeline/approve.py ok P-006 --by "프로그램 담당 B"
echo; echo "■ 승인 후 평가"; python3 pipeline/evaluate.py
echo; echo "■ 질문 예시"; python3 pipeline/ask.py "선발 심사 매출 기준 알려줘"

echo; echo "■ 교정 전 답변"; python3 pipeline/ask.py "수료 기업도 졸업 기업이야?"
echo; echo "■ 교정"
python3 pipeline/correct.py "졸업 기업" "수료 기업과 졸업 기업을 같은 말로 답하지 않는다. 졸업은 수료 판정까지 받은 기업만 가리킨다" \
  --test "수료 기업도 졸업 기업이야?" --must "수료 판정까지" --by "리드 C"
echo; echo "■ 교정 후 답변"; python3 pipeline/ask.py "수료 기업도 졸업 기업이야?"
echo; echo "■ 교정 후 평가"; python3 pipeline/evaluate.py

echo; echo "■ 액션: 졸업 판정 기록 (담당자 확인 등급)"
python3 pipeline/ontology.py act "졸업 판정 기록" --company C-001 --result 졸업 --by "프로그램 담당 B"
python3 pipeline/ontology.py act "졸업 판정 기록" --company C-003 --result 졸업 --by "프로그램 담당 B" || echo "→ 진행 중 기업이라 전제 조건에서 막힘"
echo; echo "■ 판정 예시"; python3 pipeline/ontology.py judge "선발 매출 기준" C-002
