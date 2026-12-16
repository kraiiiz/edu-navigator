"""Интерфейс командной строки «Навигатора абитуриента»."""
from __future__ import annotations

import argparse
import json
import sys

from .model import Applicant
from .scoring import DATA, load_programs, rank

LABELS = {"interests": "интересы", "chance": "шансы", "cost": "стоимость", "form": "форма"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="edu_navigator",
                                 description="Подбор направления обучения по профилю абитуриента")
    ap.add_argument("profile", help="JSON-файл с профилем абитуриента")
    ap.add_argument("--programs", default=str(DATA), help="JSON-справочник направлений")
    ap.add_argument("--top", type=int, default=5, help="сколько направлений показать")
    args = ap.parse_args(argv)
    try:
        with open(args.profile, encoding="utf-8") as f:
            applicant = Applicant.from_dict(json.load(f))
        results = rank(applicant, load_programs(args.programs))
    except (OSError, ValueError, KeyError) as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        return 1
    if not results:
        print("Нет направлений, для которых у абитуриента есть все предметы ЕГЭ.")
        return 0
    print(f"{'№':>2}  {'Код':<9}{'Направление':<38}{'Оценка':>7}  Вклад критериев")
    for i, r in enumerate(results[: args.top], 1):
        parts = ", ".join(f"{LABELS[k]} {v:.2f}" for k, v in r.parts.items())
        print(f"{i:>2}  {r.program.code:<9}{r.program.name:<38}{r.total:>7.3f}  {parts}")
    return 0
