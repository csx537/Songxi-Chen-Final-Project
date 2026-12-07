"""planner.py - priority scoring, greedy daily-plan builder, report rendering."""
from datetime import date, timedelta


def estimate_minutes(kp) -> int:
    """Estimated study time, capped so one topic can't eat the whole budget."""
    est = 10 * kp.difficulty * (1.5 - kp.mastery())
    return max(5, min(40, round(est)))


def urgency_factor(kp, today: date = None) -> float:
    today = today or date.today()
    if kp.days_overdue(today) > 0:
        return 3.0                                   # overdue: top priority
    if kp.is_due(today):
        return 2.0                                   # due today
    if kp.due_date is not None:
        days_left = (kp.due_date - today).days
        if days_left < 0:
            return 3.0                               # exam passed: catch-up
        return 1.0 + 1.0 / (days_left + 1)           # closer exam -> urgent
    return 1.0


def priority(kp, today: date = None) -> float:
    """priority = low mastery x urgency x difficulty."""
    today = today or date.today()
    return (1 - kp.mastery(today)) * urgency_factor(kp, today) * kp.difficulty


def build_daily_plan(student, budget_minutes: int, today: date = None):
    """Greedy priority-based scheduler with proportional time allocation."""
    today = today or date.today()
    if budget_minutes <= 0:
        raise ValueError("budget_minutes must be positive")
    if not student.knowledge_points:
        return [], 0, False

    # 1. 按优先级排序
    ranked = sorted(student.knowledge_points.values(),
                    key=lambda kp: priority(kp, today), reverse=True)

    plan = []
    used = 0
    remaining_budget = budget_minutes

    # 2. 【情况 A】：时间不够分配所有任务
    # 我们采用贪心法：把时间塞给优先级最高的任务，直到塞不下为止
    total_base = sum(estimate_minutes(kp) for kp in ranked)
    
    if total_base > budget_minutes:
        for kp in ranked:
            if remaining_budget <= 0:
                break
            est = estimate_minutes(kp)
            if est > remaining_budget:
                # 连基础时间都不够了，把剩下的时间全给它，然后结束
                plan.append((kp, remaining_budget))
                used += remaining_budget
                remaining_budget = 0
                break
            else:
                # 塞得下，就分配基础时间
                plan.append((kp, est))
                used += est
                remaining_budget -= est
        return plan, used, True # 触发警告：Limited time

    # 3. 【情况 B】：时间极其充裕，按比例分配剩余时间
    remaining_budget = budget_minutes - total_base
    priorities = [priority(kp, today) for kp in ranked]
    total_priority = sum(priorities)

    for kp, p_weight in zip(ranked, priorities):
        base_est = estimate_minutes(kp)
        if total_priority > 0:
            extra_time = round(remaining_budget * (p_weight / total_priority))
        else:
            extra_time = round(remaining_budget / len(ranked))
            
        final_est = base_est + extra_time
        plan.append((kp, final_est))
        used += final_est

    # 补齐四舍五入的零头
    discrepancy = budget_minutes - used
    if discrepancy != 0 and plan:
        top_kp, top_est = plan[0]
        plan[0] = (top_kp, top_est + discrepancy)
        used = budget_minutes

    return plan, used, False # 不触发警告

def render_report(student, plan, used, budget, is_limited=False, today: date = None) -> str:
    today = today or date.today()
    lines = [f"=== {student.name}'s Study Plan ({today}) ===",
             f"Budget: {used}/{budget} minutes",
             ""]
             
    # 1. 今日时间分配（Limited time 警告）
    if is_limited and plan:
        top_kp = plan[0][0]
        lines.append(f"[!] Limited time! It is recommended to focus only on '{top_kp.kp_id}' today.")
        lines.append("")

    # 2. 今日计划
    lines.append("-- Today's Plan (Time Allocation) --")
    for i, (kp, est) in enumerate(plan, 1):
        flags = []
        if kp.days_overdue(today) > 0: flags.append("OVERDUE")
        if kp.due_date:
            days_left = (kp.due_date - today).days
            if days_left >= 0:
                flags.append(f"Exam in {days_left}d")
            else:
                flags.append("Exam passed")
        
        flag_str = f" [{', '.join(flags)}]" if flags else ""
        lines.append(f"{i}. {kp.kp_id} ({kp.subject}) ~{est} min"
                     f" | mastery={kp.mastery(today):.2f}{flag_str}")
                     
    lines.append("")
    
    # 3. 接下来哪一天复习什么（未来复习日程）
    lines.append("-- Upcoming Review Schedule --")
    schedule = {}
    for kp in student.knowledge_points.values():
        if kp.last_review is None:
            next_review = today
        else:
            next_review = kp.last_review + timedelta(days=kp.interval)
            
        date_str = next_review.strftime("%Y-%m-%d")
        if date_str not in schedule:
            schedule[date_str] = []
        schedule[date_str].append(kp.kp_id)
        
    for d in sorted(schedule.keys()):
        if d == today.strftime("%Y-%m-%d"):
            label = "Today"
        elif d < today.strftime("%Y-%m-%d"):
            label = "Overdue"
        else:
            label = d
            
        kps_str = ", ".join(schedule[d])
        lines.append(f"  {label:10} : {kps_str}")
        
    return "\n".join(lines)