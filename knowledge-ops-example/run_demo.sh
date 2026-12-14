#!/bin/bash
# 전체 흐름을 처음부터 시연한다: 수집 → 제안 → 승인 → 답변 → 평가
set -e
cd "$(dirname "$0")"
git checkout -- knowledge 2>/dev/null || true
rm -rf proposals/*
export KO_TODAY=2027-01-09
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
