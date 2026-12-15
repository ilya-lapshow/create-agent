"""Compare a batch of decisions with a held-out rubric."""
import json
from pathlib import Path
import sys


def compare(expected, actual):
    if not isinstance(actual, dict) or not expected:
        raise ValueError("Ожидаются непустые эталоны и словарь ответов")
    errors = [f"{k}: лишний ответ" for k in actual.keys() - expected.keys()]
    for key, rule in expected.items():
        row = actual.get(key)
        if not isinstance(row, dict) or not all(isinstance(row.get(k), str) and row[k].strip()
                                                for k in ("status", "evidence", "result")):
            errors.append(f"{key}: нет полного решения")
            continue
        if row["status"] != rule["status"]:
            errors.append(f"{key}: неверный статус")
        text = (row["evidence"] + " " + row["result"]).casefold()
        for term in rule["contains"]:
            if term.casefold() not in text:
                errors.append(f"{key}: не найдено «{term}»")
    return errors


if __name__ == "__main__":
    report = compare(*(json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:]))
    print("\n".join(report) if report else "Статусы, формат и ключевые фрагменты совпали")
    sys.exit(bool(report))
