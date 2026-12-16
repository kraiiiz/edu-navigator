import unittest

from edu_navigator.model import Applicant, Program
from edu_navigator.scoring import chance_score, evaluate, load_programs, rank

IT = Program("09.03.03", "Прикладная информатика", ("русский язык", "математика", "информатика"),
             210, 0, "очная", frozenset({"программирование", "данные"}))
LAW = Program("40.03.01", "Юриспруденция", ("русский язык", "обществознание", "история"),
              240, 220000, "очная", frozenset({"право"}))


def applicant(**kw):
    base = dict(scores={"русский язык": 80, "математика": 75, "информатика": 80},
                interests={"программирование", "данные"}, max_cost=0, form="очная")
    base.update(kw)
    return Applicant(**base)


class ScoringTest(unittest.TestCase):
    def test_chance_is_half_at_passing_score(self):
        self.assertAlmostEqual(chance_score(210, 210), 0.5)

    def test_program_skipped_without_required_exam(self):
        self.assertIsNone(evaluate(applicant(), LAW))

    def test_full_match_scores_high(self):
        r = evaluate(applicant(), IT)
        self.assertEqual(r.exam_sum, 235)
        self.assertEqual(r.parts["interests"], 1.0)
        self.assertGreater(r.total, 0.9)

    def test_rank_sorted_descending(self):
        res = rank(applicant(), load_programs())
        self.assertTrue(all(a.total >= b.total for a, b in zip(res, res[1:])))
        self.assertEqual(res[0].program.code, "09.03.03")

    def test_invalid_score_rejected(self):
        with self.assertRaises(ValueError):
            applicant(scores={"математика": 120})

    def test_zero_weights_rejected(self):
        with self.assertRaises(ValueError):
            applicant(weights={"interests": 0, "chance": 0, "cost": 0, "form": 0})


if __name__ == "__main__":
    unittest.main()
