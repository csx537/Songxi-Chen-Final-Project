"""Unit tests for the planner module."""
import random
import unittest
from datetime import date, timedelta

from models import KnowledgePoint, Student
from planner import build_daily_plan, estimate_minutes

today = date.today()


class TestPlanner(unittest.TestCase):
    def setUp(self):
        self.s = Student("tester")
        for kid, diff in [("a", 3), ("b", 2), ("c", 4), ("d", 1)]:
            self.s.add_knowledge_point(
                KnowledgePoint(kid, "X", diff, due_date=today + timedelta(days=3)))
        self.s.knowledge_points["a"].review(correct=True, quality=5)
        self.s.knowledge_points["b"].review(correct=False, quality=1)

    def test_plan_never_exceeds_budget(self):
        random.seed(1)
        for budget in [10, 30, 60, 120, 500]:
            for _ in range(20):
                _, used = build_daily_plan(self.s, budget)
                self.assertLessEqual(used, budget)

    def test_overdue_comes_before_non_overdue(self):
        s = Student("t")
        old = KnowledgePoint("old-kp", "X", 3)
        old.last_review = today - timedelta(days=10)
        old.interval = 1
        # failed history -> low mastery AND overdue
        old.history = [(today - timedelta(days=13), False, 1),
                       (today - timedelta(days=11), False, 2),
                       (old.last_review, False, 1)]
        fresh = KnowledgePoint("fresh-kp", "X", 3)
        s.add_knowledge_point(old)
        s.add_knowledge_point(fresh)
        plan, _ = build_daily_plan(s, 1000)
        self.assertEqual(plan[0][0].kp_id, "old-kp")

    def test_lower_mastery_ranked_first(self):
        plan, _ = build_daily_plan(self.s, 1000)
        ids = [kp.kp_id for kp, _ in plan]
        self.assertLess(ids.index("b"), ids.index("a"))

    def test_negative_budget_raises(self):
        with self.assertRaises(ValueError):
            build_daily_plan(self.s, -10)

    def test_unknown_kp_raises(self):
        with self.assertRaises(KeyError):
            self.s.add_record("nope", True, 4)

    def test_tiny_budget_gives_at_least_one_task(self):
        plan, used = build_daily_plan(self.s, 5)
        self.assertGreaterEqual(len(plan), 1)
        self.assertLessEqual(used, 5)

    def test_estimate_minutes_bounded(self):
        for kp in self.s.knowledge_points.values():
            self.assertTrue(5 <= estimate_minutes(kp) <= 40)


if __name__ == "__main__":
    unittest.main()