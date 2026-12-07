from datetime import date, datetime
from models import KnowledgePoint, Student
from planner import build_daily_plan, estimate_minutes, render_report


def add_knowledge_point(student):
    print("\n--- Add Knowledge Point ---")
    kp_id = input("Knowledge point name/ID (required, press Enter to cancel): ").strip()
    if not kp_id: return
    subject = input("Subject (default General): ").strip() or "General"
    
    diff_str = input("Difficulty 1-5 (default 3): ").strip()
    diff = int(diff_str) if diff_str else 3
    
    # 让用户输入考试日期（可留空）
    date_str = input("Exam/Deadline date (YYYY-MM-DD, press Enter to skip): ").strip()
    due_date = None
    if date_str:
        try:
            due_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            print("Invalid date format. Skipping due date.")
    
    try:
        kp = KnowledgePoint(kp_id=kp_id, subject=subject, difficulty=diff, due_date=due_date)
        student.add_knowledge_point(kp)
        print(f"Added knowledge point: {kp_id}")
    except ValueError as e:
        print(f"Failed to add: {e}")


def add_record(student):
    print("\n--- Record Quiz/Review ---")
    if not student.knowledge_points:
        print("Please add a knowledge point first!")
        return
    
    print("Current knowledge points: ", ", ".join(student.knowledge_points.keys()))
    kp_id = input("Enter the knowledge point name to record: ").strip()
    
    if kp_id not in student.knowledge_points:
        print("Knowledge point does not exist!")
        return
        
    # 让用户直接输入正确率 (0.0 - 1.0)
    acc_str = input("Enter accuracy (0.0 - 1.0, e.g., 0.75, default 0.8): ").strip()
    try:
        accuracy = float(acc_str) if acc_str else 0.8
        if not 0.0 <= accuracy <= 1.0:
            raise ValueError
    except ValueError:
        print("Invalid accuracy. Defaulting to 0.8.")
        accuracy = 0.8

    # 自动推导 correct 和 quality
    correct = accuracy >= 0.6
    quality = round(accuracy * 5)
    
    try:
        student.add_record(kp_id, correct, quality)
        print(f"Success: Review result for '{kp_id}' recorded.")
        print(f"   (Accuracy: {accuracy} -> mapped to Quality: {quality}, Correct: {correct})")
    except Exception as e:
        print(f"Failed to record: {e}")


def show_daily_plan(student):
    print("\n--- Today's Plan ---")
    if not student.knowledge_points:
        print("No knowledge points, cannot generate plan.")
        return
        
    budget_str = input("Available time today in minutes (default 60): ").strip()
    budget = int(budget_str) if budget_str else 60
    
    try:
        plan, used, is_limited = build_daily_plan(student, budget_minutes=budget)
        report_text = render_report(student, plan, used, budget, is_limited=is_limited)
        print("\n" + report_text)
    except Exception as e:
        print(f"Failed to generate plan: {e}")


def show_ranking(student):
    print("\n--- Mastery Ranking (Weakest First) ---")
    if not student.knowledge_points:
        print("No data available.")
        return
    
    weak_list = student.weak_points()
    for i, kp in enumerate(weak_list, 1):
        mastery = kp.mastery()
        print(f"{i}. {kp.kp_id:15} | Mastery: {mastery:.2f} | Interval: {kp.interval} days")


def show_estimated_times(student):
    print("\n--- Estimated Time per Knowledge Point ---")
    if not student.knowledge_points:
        print("No data available.")
        return
        
    for kp in student.knowledge_points.values():
        est_minutes = estimate_minutes(kp)
        print(f"- {kp.kp_id:15} (Difficulty {kp.difficulty}) : {est_minutes} minutes")


def main_menu(student):
    while True:
        print("\n====== Smart Learning Companion ======")
        print(f"Current User: {student.name} | Knowledge Points: {len(student.knowledge_points)}")
        print("1. Generate today's plan (using existing data)")
        print("2. Add knowledge point")
        print("3. Record quiz result")
        print("4. View mastery ranking")
        print("5. View estimated time per knowledge point")
        print("0. Exit")
        choice = input("Please select: ").strip()
        
        if choice == "1":
            show_daily_plan(student)
        elif choice == "2":
            add_knowledge_point(student)
        elif choice == "3":
            add_record(student)
        elif choice == "4":
            show_ranking(student)
        elif choice == "5":
            show_estimated_times(student)
        elif choice == "0":
            print("Exiting.")
            break
        else:
            print("Invalid input.")


if __name__ == "__main__":
    print("====== Welcome to Smart Learning Companion ======")
    
    user_name = input("Please enter your name (press Enter for default Student): ").strip()
    if not user_name:
        user_name = "Student"
        
    student = Student(name=user_name)
    main_menu(student)

