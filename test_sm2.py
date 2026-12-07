"""Unit tests for the SM-2 KnowledgePoint class."""
import unittest
from models import KnowledgePoint


class TestSM2(unittest.TestCase):
    def setUp(self):
        self.kp = KnowledgePoint("test-kp", "Math", 3)

    def test_correct_recall_lengthens_interval(self):
        before = self.kp.interval
        self.kp.review(correct=True, quality=4)
        self.assertGreater(self.kp.interval, before)

    def test_failed_recall_resets_interval(self):
        self.kp.review(correct=True, quality=5)
        self.kp.review(correct=False, quality=1)
        self.assertEqual(self.kp.interval, 1)

    def test_ease_factor_has_floor(self):
        for _ in range(10):
            self.kp.review(correct=False, quality=0)
        self.assertGreaterEqual(self.kp.ease, KnowledgePoint.MIN_EASE)

    def test_invalid_quality_raises(self):
        with self.assertRaises(ValueError):
            self.kp.review(correct=True, quality=7)

    def test_invalid_difficulty_raises(self):
        with self.assertRaises(ValueError):
            KnowledgePoint("bad", "Math", 9)

    def test_new_point_is_due_immediately(self):
        self.assertTrue(self.kp.is_due())

    def test_mastery_between_zero_and_one(self):
        for q in [5, 4, 5, 3]:
            self.kp.review(correct=True, quality=q)
        m = self.kp.mastery()
        self.assertTrue(0.0 <= m <= 1.0)


if __name__ == "__main__":
    unittest.main()