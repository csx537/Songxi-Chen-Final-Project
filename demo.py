"""demo.py - build a synthetic student and print a full study plan.

This is the Phase-1 deliverable: algorithm works end-to-end on fake data.
Phase 2 (Week 6) replaces this with an interactive CLI menu.
"""
from datetime import date, timedelta

from models import KnowledgePoint, Student
from planner import build_daily_plan, render_report


def make_student() -> Student:
    """Create a student with 6 knowledge points and ~2 weeks of fake history."""
    today = date.today()
    s = Student("Songxi")
    specs = [
        ("chain-rule",        "Calculus",   3, today + timedelta(days=5)),
        ("integration-parts", "Calculus",   4, today + timedelta(days=5)),
        ("bayes-theorem",     "Statistics", 3, today + timedelta(days=12)),
        ("regularization",    "ML",         4, None),
        ("sql-joins",         "Databases",  2, None),
        ("binary-trees",      "CS",         3, None),
    ]
    for kp_id, subj, diff, due in specs:
        s.add_knowledge_point(KnowledgePoint(kp_id, subj, diff, due_date=due))

    # (days_ago, quality) fake records; quality >= 3 counts as correct
    hist = {
        "chain-rule":        [(14, 5), (12, 4), (9, 5), (6, 2), (3, 3)],
        "integration-parts": [(13, 3), (10, 2), (6, 1), (2, 3)],
        "bayes-theorem":     [(12, 4), (7, 5), (1, 4)],
        "regularization":    [(8, 3), (3, 1)],
        "sql-joins":         [(11, 5), (8, 5), (4, 4)],
        "binary-trees":      [(9, 2)],
    }
    for kp_id, records in hist.items():
        kp = s.knowledge_points[kp_id]
        kp.ease, kp.interval = 2.5, 1
        for days_ago, q in records:
            correct = q >= 3
            if correct:
                kp.interval = max(1, round(kp.interval * kp.ease))
                kp.ease += 0.1 - (5 - q) * (0.08 + (5 - q) * 0.02)
            else:
                kp.interval = 1
                kp.ease -= 0.2
            kp.ease = max(1.3, kp.ease)
            d = today - timedelta(days=days_ago)
            kp.history.append((d, correct, q))
        kp.last_review = today - timedelta(days=records[-1][0])
    return s


if __name__ == "__main__":
    student = make_student()
    plan, used = build_daily_plan(student, budget_minutes=90)
    print(render_report(student, plan, used, budget=90))