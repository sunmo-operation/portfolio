"""공통 경로와 입출력. 표준 라이브러리만 사용한다."""
import json
import os
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
KNOW = os.path.join(ROOT, "knowledge")
PROPOSALS = os.path.join(ROOT, "proposals")


def load(name):
    with open(os.path.join(KNOW, name), encoding="utf-8") as f:
        return json.load(f)


def save(name, data):
    with open(os.path.join(KNOW, name), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def today():
    return os.environ.get("KO_TODAY", date.today().isoformat())
