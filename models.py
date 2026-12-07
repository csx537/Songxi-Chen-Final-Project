"""models.py - Student and KnowledgePoint classes (core data model)."""
"""models.py - Student and KnowledgePoint classes (core data model)."""
import math
from datetime import date, timedelta


class KnowledgePoint:
    """A single knowledge point tracked by the SM-2 algorithm."""

    MIN_EASE = 1.3  # SM-2 lower bound for ease factor

    def __init__(self, kp_id: str, subject: str, difficulty: int,
                 due_date: date = None):
        if not 1 <= difficulty <= 5:
            raise ValueError("difficulty must be between 1 and 5")
        self.kp_id = kp_id
        self.subject = subject
        self.difficulty = difficulty
        self.due_date = due_date          # 考试/截止日期，可选
        self.ease = 2.5
        self.interval = 1                 # days until next review
        self.last_review = None
        self.history = []                 # list of (date, correct, quality)

    def review(self, correct: bool, quality: int = 4):
        """Record a review. quality: 0-5 (0=total blackout, 5=perfect recall)."""
        if not 0 <= quality <= 5:
            raise ValueError("quality must be between 0 and 5")
        if correct:
            self.interval = max(1, round(self.interval * self.ease))
            self.ease += 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)
        else:
            self.interval = 1
            self.ease -= 0.2
        self.ease = max(self.MIN_EASE, self.ease)
        self.last_review = date.today()
        self.history.append((self.last_review, correct, quality))

    def is_due(self, today: date = None) -> bool:
        if self.last_review is None:
            return True
        today = today or date.today()
        return today >= self.last_review + timedelta(days=self.interval)

    def days_overdue(self, today: date = None) -> int:
        """0 if not overdue, otherwise days past the due-review date."""
        today = today or date.today()
        if self.is_due(today) and self.last_review is not None:
            due_date = self.last_review + timedelta(days=self.interval)
            return (today - due_date).days
        return 0

    def mastery(self, today: date = None) -> float:
        """0-1 score: recent accuracy + forgetting-curve retention + review count."""
        if not self.history:
            return 0.0
        today = today or date.today()
        recent_acc = sum(c for _, c, _ in self.history) / len(self.history)
        days_since = (today - self.last_review).days
        retention = math.exp(-days_since / max(self.interval, 1))
        reviews = min(1.0, len(self.history) / 5)
        return 0.5 * recent_acc + 0.3 * retention + 0.2 * reviews


class Student:
    """A student: owns knowledge points, time budget, and review records."""

    def __init__(self, name: str):
        self.name = name
        self.knowledge_points = {}

    def add_knowledge_point(self, kp: KnowledgePoint) -> None:
        self.knowledge_points[kp.kp_id] = kp

    def add_record(self, kp_id: str, correct: bool, quality: int) -> None:
        if kp_id not in self.knowledge_points:
            raise KeyError(f"unknown knowledge point: {kp_id}")
        self.knowledge_points[kp_id].review(correct, quality)

    def weak_points(self, today: date = None) -> list:
        """All knowledge points sorted by mastery ascending (weakest first)."""
        return sorted(self.knowledge_points.values(),
                      key=lambda kp: kp.mastery(today))

    def due_points(self, today: date = None) -> list:
        return [kp for kp in self.knowledge_points.values()
                if kp.is_due(today)]