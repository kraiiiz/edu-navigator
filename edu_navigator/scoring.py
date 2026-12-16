"""Многокритериальная оценка направлений подготовки."""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

from .model import Applicant, Program

DATA = Path(__file__).with_name("data") / "programs.json"
CRITERIA = ("interests", "chance", "cost", "form")


@dataclass
class Result:
    program: Program
    total: float              # интегральная оценка, 0..1
    parts: dict[str, float]   # значения критериев, 0..1
    exam_sum: int             # сумма баллов абитуриента по требуемым предметам


def load_programs(path: Path | str = DATA) -> list[Program]:
    with open(path, encoding="utf-8") as f:
        return [Program.from_dict(d) for d in json.load(f)]


def interests_score(a: Applicant, p: Program) -> float:
    """Коэффициент Жаккара между интересами абитуриента и тегами направления."""
    if not a.interests or not p.tags:
        return 0.0
    return len(a.interests & p.tags) / len(a.interests | p.tags)


def chance_score(exam_sum: int, passing: int) -> float:
    """Логистическая оценка шансов: 0,5 при сумме, равной проходному баллу."""
    return 1 / (1 + math.exp(-(exam_sum - passing) / 10))


def cost_score(a: Applicant, p: Program) -> float:
    if p.cost == 0 or p.cost <= a.max_cost:
        return 1.0
    if a.max_cost == 0:
        return 0.0
    return max(0.0, 1 - (p.cost - a.max_cost) / a.max_cost)


def form_score(a: Applicant, p: Program) -> float:
    return 1.0 if a.form == p.form else 0.3


def evaluate(a: Applicant, p: Program) -> Result | None:
    """Оценка одного направления; None, если не хватает предметов ЕГЭ."""
    if any(s not in a.scores for s in p.subjects):
        return None
    exam_sum = sum(a.scores[s] for s in p.subjects)
    parts = {
        "interests": interests_score(a, p),
        "chance": chance_score(exam_sum, p.passing_score),
        "cost": cost_score(a, p),
        "form": form_score(a, p),
    }
    w = a.weights
    total = sum(w.get(k, 0) * parts[k] for k in CRITERIA) / sum(w.get(k, 0) for k in CRITERIA)
    return Result(p, round(total, 4), parts, exam_sum)


def rank(a: Applicant, programs: list[Program]) -> list[Result]:
    results = [r for p in programs if (r := evaluate(a, p)) is not None]
    return sorted(results, key=lambda r: r.total, reverse=True)
