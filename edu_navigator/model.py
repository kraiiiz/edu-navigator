"""Модель данных: направление подготовки и профиль абитуриента."""
from __future__ import annotations

from dataclasses import dataclass, field

SUBJECTS = {
    "русский язык", "математика", "информатика", "физика", "химия", "биология",
    "обществознание", "история", "литература", "иностранный язык", "география",
}


@dataclass(frozen=True)
class Program:
    code: str                 # код направления, например 09.03.03
    name: str                 # наименование направления
    subjects: tuple[str, ...] # предметы ЕГЭ, необходимые для поступления
    passing_score: int        # проходной балл (сумма по предметам)
    cost: int                 # стоимость года обучения, руб.; 0 — бюджет
    form: str                 # форма обучения: очная / очно-заочная / заочная
    tags: frozenset[str] = field(default_factory=frozenset)

    @staticmethod
    def from_dict(d: dict) -> "Program":
        return Program(d["code"], d["name"], tuple(d["subjects"]), int(d["passing_score"]),
                       int(d["cost"]), d["form"], frozenset(d.get("tags", [])))


@dataclass
class Applicant:
    scores: dict[str, int]                 # баллы ЕГЭ по предметам
    interests: set[str]                    # интересы абитуриента
    max_cost: int = 0                      # готов платить в год, руб.
    form: str = "очная"
    weights: dict[str, float] = field(default_factory=lambda: {
        "interests": 0.40, "chance": 0.35, "cost": 0.15, "form": 0.10})

    def __post_init__(self) -> None:
        for subj, val in self.scores.items():
            if subj not in SUBJECTS:
                raise ValueError(f"Неизвестный предмет ЕГЭ: {subj}")
            if not 0 <= val <= 100:
                raise ValueError(f"Балл по предмету «{subj}» должен быть от 0 до 100")
        if sum(self.weights.values()) <= 0:
            raise ValueError("Сумма весов критериев должна быть больше нуля")

    @staticmethod
    def from_dict(d: dict) -> "Applicant":
        a = Applicant({k: int(v) for k, v in d["scores"].items()}, set(d.get("interests", [])),
                      int(d.get("max_cost", 0)), d.get("form", "очная"))
        if "weights" in d:
            a.weights = {k: float(v) for k, v in d["weights"].items()}
            a.__post_init__()
        return a
