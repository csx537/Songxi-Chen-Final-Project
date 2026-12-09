import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, timedelta
from models import Student, KnowledgePoint
from planner import build_daily_plan

class StudyPlannerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Learning Companion - Desktop Edition")
        self.root.geometry("1000x850")
        self.root.configure(bg="#f0f0f0")
        
        # 全局字体
        self.default_font = ("Arial", 12)
        self.title_font = ("Arial", 14, "bold")
        self.table_font = ("Arial", 11)
        
        self.student = Student(name="Student")
        self.create_widgets()

    def create_widgets(self):
        # 样式配置
        style = ttk.Style()
        style.configure("TNotebook.Tab", font=("Arial", 12, "bold"), padding=[10, 5])
        style.configure("TLabelframe.Label", font=("Arial", 12, "bold"))
        style.configure("TLabel", font=self.default_font)
        style.configure("TButton", font=self.default_font)
        style.configure("Treeview.Heading", font=("Arial", 12, "bold"))
        style.configure("Treeview", font=self.table_font, rowheight=28, foreground="black") # 确保默认是黑色
        
        # 仅保留高亮Tag
        self.tree_kps_tag_warning = "warning"

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=15, pady=15)
        
        self.tab_manage = ttk.Frame(self.notebook)
        self.tab_plan = ttk.Frame(self.notebook)
        self.tab_visual = ttk.Frame(self.notebook)
        
        self.notebook.add(self.tab_manage, text='Manage Knowledge Points')
        self.notebook.add(self.tab_plan, text='Generate Plan')
        self.notebook.add(self.tab_visual, text='Visual Dashboard')
        
        self.setup_manage_tab()
        self.setup_plan_tab()
        self.setup_visual_tab()

    # ================= 选项卡 1：管理知识点 =================
    def setup_manage_tab(self):
        frame_add = ttk.LabelFrame(self.tab_manage, text="Add Knowledge Point")
        frame_add.pack(fill='x', padx=15, pady=10)
        
        tk.Label(frame_add, text="Subject:", font=self.default_font, bg="#f0f0f0").grid(row=0, column=0, padx=10, pady=10, sticky='e')
        self.entry_subject = tk.Entry(frame_add, width=15, font=self.default_font)
        self.entry_subject.grid(row=0, column=1, padx=10, pady=10, sticky='w')
        
        tk.Label(frame_add, text="Knowledge Point Name:", font=self.default_font, bg="#f0f0f0").grid(row=0, column=2, padx=10, pady=10, sticky='e')
        self.entry_name = tk.Entry(frame_add, width=25, font=self.default_font)
        self.entry_name.grid(row=0, column=3, padx=10, pady=10, sticky='w')
        
        ttk.Separator(frame_add, orient='horizontal').grid(row=1, column=0, columnspan=5, sticky='ew', pady=5)

        tk.Label(frame_add, text="Difficulty (1-5):", font=self.default_font, bg="#f0f0f0").grid(row=2, column=0, padx=10, pady=10, sticky='e')
        self.scale_diff = tk.Scale(frame_add, from_=1, to=5, orient='horizontal', font=self.default_font, bg="#f0f0f0")
        self.scale_diff.set(3)
        self.scale_diff.grid(row=2, column=1, padx=10, pady=10, sticky='w')
        
        tk.Label(frame_add, text="Exam Date:", font=self.default_font, bg="#f0f0f0").grid(row=2, column=2, padx=10, pady=10, sticky='e')
        
        self.combo_date = ttk.Combobox(frame_add, width=15, font=self.default_font, state="readonly")
        self.combo_date['values'] = (
            "No Exam Date", "Today", "Tomorrow", "3 Days Later", 
            "1 Week Later", "2 Weeks Later", "1 Month Later"
        )
        self.combo_date.current(0)
        self.combo_date.grid(row=2, column=3, padx=10, pady=10, sticky='w')

        tk.Button(frame_add, text="Add Point", command=self.add_kp, bg="#2196F3", fg="white", font=self.default_font).grid(row=3, column=1, columnspan=2, pady=15)

        # --- 记录成绩 ---
        frame_record = ttk.LabelFrame(self.tab_manage, text="Record Quiz Result")
        frame_record.pack(fill='x', padx=15, pady=10)
        
        tk.Label(frame_record, text="Select Knowledge Point:", font=self.default_font, bg="#f0f0f0").grid(row=0, column=0, padx=10, pady=10, sticky='e')
        self.combo_record_kp = ttk.Combobox(frame_record, width=30, state="readonly", font=self.default_font)
        self.combo_record_kp.grid(row=0, column=1, padx=10, pady=10, sticky='w')
        
        note_dropdown = tk.Label(frame_record, text="*Note: Dropdown format is 'Knowledge Point (Subject)'.", font=("Arial", 10, "italic"), fg="#555555", bg="#f0f0f0")
        note_dropdown.grid(row=1, column=0, columnspan=2, padx=10, sticky='w')

        tk.Label(frame_record, text="Accuracy (0.0 - 1.0):", font=self.default_font, bg="#f0f0f0").grid(row=2, column=0, padx=10, pady=10, sticky='e')
        self.scale_accuracy = tk.Scale(frame_record, from_=0.0, to=1.0, resolution=0.1, orient='horizontal', font=self.default_font, bg="#f0f0f0", length=200)
        self.scale_accuracy.set(0.8)
        self.scale_accuracy.grid(row=2, column=1, padx=10, pady=10, sticky='w')
        
        note_label = tk.Label(frame_record, text="*Note: Accuracy means the correct rate of your practice questions.", font=("Arial", 10, "italic"), fg="#555555", bg="#f0f0f0")
        note_label.grid(row=3, column=0, columnspan=2, padx=10, sticky='w')

        tk.Button(frame_record, text="Record Result", command=self.record_quiz, bg="#FF9800", fg="white", font=self.default_font).grid(row=4, column=1, pady=10, sticky='w')

        # --- 当前知识点列表 (带删除按钮和滚动条) ---
        frame_list = ttk.LabelFrame(self.tab_manage, text="Current Knowledge Points")
        frame_list.pack(fill='both', expand=True, padx=15, pady=10)
        
        scroll_list = ttk.Scrollbar(frame_list)
        scroll_list.pack(side='right', fill='y')
        
        # 增加 "delete" 列放在最左侧
        columns = ("delete", "subject", "name", "diff", "exam", "mastery")
        self.tree_kps = ttk.Treeview(frame_list, columns=columns, show="headings", height=5, yscrollcommand=scroll_list.set)
        
        self.tree_kps.heading("delete", text="Del")
        self.tree_kps.heading("subject", text="Subject")
        self.tree_kps.heading("name", text="Knowledge Point")
        self.tree_kps.heading("diff", text="Difficulty")
        self.tree_kps.heading("exam", text="Exam Date")
        self.tree_kps.heading("mastery", text="Mastery")
        
        # 调整列宽
        self.tree_kps.column("delete", width=50, anchor='center')
        self.tree_kps.column("subject", width=100, anchor='center')
        self.tree_kps.column("name", width=200, anchor='center')
        self.tree_kps.column("diff", width=80, anchor='center')
        self.tree_kps.column("exam", width=120, anchor='center')
        self.tree_kps.column("mastery", width=80, anchor='center')
        self.tree_kps.pack(fill='both', expand=True, padx=5, pady=5)
        scroll_list.config(command=self.tree_kps.yview)

        # 仅保留高亮背景
        self.tree_kps.tag_configure(self.tree_kps_tag_warning, background="#FFF9C4") 
        
        # 绑定点击事件
        self.tree_kps.bind("<ButtonRelease-1>", self.on_tree_click)

        # 底部 Note
        note_delete = tk.Label(self.tab_manage, text="*Note: Click the 'X' to delete a knowledge point.", font=("Arial", 10, "italic"), fg="#555555", bg="#f0f0f0")
        note_delete.pack(pady=5)

        tk.Button(self.tab_manage, text="Load Demo Data", command=self.load_demo, bg="#9E9E9E", fg="white", font=self.default_font).pack(pady=5)

    def on_tree_click(self, event):
        region = self.tree_kps.identify("region", event.x, event.y)
        if region == "cell":
            column = self.tree_kps.identify_column(event.x)
            item = self.tree_kps.identify_row(event.y)
            
            # 如果点击的是第一列（#1 代表第一列 Delete 列）
            if column == "#1" and item:
                values = self.tree_kps.item(item, "values")
                subject = values[1]
                kp_name = values[2]
                unique_key = f"{subject}_{kp_name}"
                
                # 弹出 Yes/No 确认框 (全英文)
                confirm = messagebox.askyesno(
                    "Confirm Delete", 
                    f"Are you sure you want to delete the knowledge point:\n\n'{kp_name}' from subject '{subject}'?"
                )
                
                if confirm:
                    if unique_key in self.student.knowledge_points:
                        del self.student.knowledge_points[unique_key]
                        messagebox.showinfo("Deleted", f"Removed {kp_name}.")
                        self.update_kp_list()

    def update_kp_list(self, highlight_key=None):
        for item in self.tree_kps.get_children():
            self.tree_kps.delete(item)
        
        combo_values = []
        if self.student.knowledge_points:
            for key, kp in self.student.knowledge_points.items():
                date_str = kp.due_date.strftime('%Y-%m-%d') if kp.due_date else "None"
                
                # 设置Tag（仅当需要高亮重复项时）
                row_tags = ()
                if key == highlight_key:
                    row_tags = (self.tree_kps_tag_warning,)
                
                # 第一列插入黑色的 'X'
                self.tree_kps.insert("", "end", values=("X", kp.subject, kp.kp_id, kp.difficulty, date_str, f"{kp.mastery():.2f}"), tags=row_tags)
                
                combo_values.append(f"{kp.kp_id} ({kp.subject})")
        
        self.combo_record_kp['values'] = combo_values
        if combo_values:
            self.combo_record_kp.current(0)
        else:
            self.combo_record_kp.set('')
            
        self.draw_chart()

    def add_kp(self):
        name = self.entry_name.get().strip()
        subject = self.entry_subject.get().strip() or "General"
        diff = self.scale_diff.get()
        
        date_choice = self.combo_date.get()
        today = date.today()
        due_date = None
        
        try:
            if date_choice == "Today": due_date = today
            elif date_choice == "Tomorrow": due_date = today + timedelta(days=1)
            elif date_choice == "3 Days Later": due_date = today + timedelta(days=3)
            elif date_choice == "1 Week Later": due_date = today + timedelta(days=7)
            elif date_choice == "2 Weeks Later": due_date = today + timedelta(days=14)
            elif date_choice == "1 Month Later": due_date = today + timedelta(days=30)

            if not name:
                messagebox.showerror("Input Error", "Knowledge Point Name cannot be empty.")
                return
                
            unique_key = f"{subject}_{name}"
            
            if unique_key in self.student.knowledge_points:
                messagebox.showwarning("Duplicate Found", f"You have already added this knowledge point under '{subject}'.\n\nThe existing row is highlighted in the table.")
                self.update_kp_list(highlight_key=unique_key)
                return
                
            kp = KnowledgePoint(kp_id=name, subject=subject, difficulty=diff, due_date=due_date)
            kp.kp_id = name
            self.student.knowledge_points[unique_key] = kp
            
            messagebox.showinfo("Success", f"Added: {name} under {subject}")
            self.entry_name.delete(0, tk.END)
            self.entry_subject.delete(0, tk.END)
            self.combo_date.current(0)
            self.update_kp_list()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def record_quiz(self):
        selected = self.combo_record_kp.get().strip()
        if not selected: 
            messagebox.showerror("Error", "Please select a knowledge point first.")
            return
        
        try:
            kp_name = selected.split(" (")[0]
            subject = selected.split(" (")[1][:-1]
            unique_key = f"{subject}_{kp_name}"
            
            if unique_key not in self.student.knowledge_points:
                raise KeyError("Knowledge point not found.")

            accuracy = self.scale_accuracy.get()
            if not 0.0 <= accuracy <= 1.0: 
                raise ValueError("Accuracy must be between 0.0 and 1.0.")
            
            correct = accuracy >= 0.6
            quality = round(accuracy * 5)
            
            self.student.knowledge_points[unique_key].review(correct, quality)
            messagebox.showinfo("Success", f"Recorded {accuracy*100:.0f}% for {kp_name} ({subject})")
            self.update_kp_list()
        except Exception as e:
            messagebox.showerror("Input Error", str(e))

    def load_demo(self):
        self.student = Student(name="DemoStudent")
        kp1 = KnowledgePoint(kp_id="Python OOP", subject="CS", difficulty=4, due_date=date.today()+timedelta(days=2))
        kp2 = KnowledgePoint(kp_id="SM-2 Algorithm", subject="CS", difficulty=5)
        kp3 = KnowledgePoint(kp_id="Machine Learning", subject="AI", difficulty=5)
        kp1.review(correct=True, quality=4)
        kp2.review(correct=False, quality=2)
        
        self.student.knowledge_points["CS_Python OOP"] = kp1
        self.student.knowledge_points["CS_SM-2 Algorithm"] = kp2
        self.student.knowledge_points["AI_Machine Learning"] = kp3
        
        self.update_kp_list()

    # ================= 选项卡 2：生成计划 =================
    def setup_plan_tab(self):
        frame_top = tk.Frame(self.tab_plan, bg="#f0f0f0")
        frame_top.pack(fill='x', padx=15, pady=10)
        
        tk.Label(frame_top, text="Available Time Today (Minutes):", font=self.title_font, bg="#f0f0f0").pack(side='left')
        self.entry_budget = tk.Entry(frame_top, width=10, font=self.title_font)
        self.entry_budget.insert(0, "120")
        self.entry_budget.pack(side='left', padx=10)
        
        tk.Button(frame_top, text="Generate Plan", command=self.generate_plan, bg="#4CAF50", fg="white", font=self.title_font).pack(side='left', padx=10)
        
        self.lbl_warning = tk.Label(self.tab_plan, text="", font=("Arial", 13, "bold"), fg="#F44336", bg="#f0f0f0")
        self.lbl_warning.pack(pady=5)

        ttk.Separator(self.tab_plan, orient='horizontal').pack(fill='x', padx=15, pady=5)

        # 1. Today's Plan
        frame_plan = ttk.LabelFrame(self.tab_plan, text="1. Today's Plan (Time Allocation)")
        frame_plan.pack(fill='x', padx=15, pady=5)
        scroll_plan = ttk.Scrollbar(frame_plan)
        scroll_plan.pack(side='right', fill='y')
        
        self.tree_plan = ttk.Treeview(frame_plan, columns=("kp", "time"), show="headings", height=4, yscrollcommand=scroll_plan.set)
        self.tree_plan.heading("kp", text="Knowledge Point (Subject)")
        self.tree_plan.heading("time", text="Allocated Time")
        self.tree_plan.column("kp", width=400, anchor='center')
        self.tree_plan.column("time", width=200, anchor='center')
        self.tree_plan.pack(fill='x', padx=5, pady=5)
        scroll_plan.config(command=self.tree_plan.yview)

        # 2. Weakest Points
        frame_weak = ttk.LabelFrame(self.tab_plan, text="2. Weakest Knowledge Points")
        frame_weak.pack(fill='x', padx=15, pady=5)
        scroll_weak = ttk.Scrollbar(frame_weak)
        scroll_weak.pack(side='right', fill='y')
        
        self.tree_weak = ttk.Treeview(frame_weak, columns=("kp", "mastery"), show="headings", height=3, yscrollcommand=scroll_weak.set)
        self.tree_weak.heading("kp", text="Knowledge Point (Subject)")
        self.tree_weak.heading("mastery", text="Current Mastery")
        self.tree_weak.column("kp", width=400, anchor='center')
        self.tree_weak.column("mastery", width=200, anchor='center')
        self.tree_weak.pack(fill='x', padx=5, pady=5)
        scroll_weak.config(command=self.tree_weak.yview)

        # 3. Upcoming Schedule
        frame_sched = ttk.LabelFrame(self.tab_plan, text="3. Upcoming Review Schedule")
        frame_sched.pack(fill='both', expand=True, padx=15, pady=5)
        scroll_sched = ttk.Scrollbar(frame_sched)
        scroll_sched.pack(side='right', fill='y')
        
        self.tree_sched = ttk.Treeview(frame_sched, columns=("date", "kp"), show="headings", height=4, yscrollcommand=scroll_sched.set)
        self.tree_sched.heading("date", text="Review Date")
        self.tree_sched.heading("kp", text="Knowledge Points Due")
        self.tree_sched.column("date", width=150, anchor='center')
        self.tree_sched.column("kp", width=450, anchor='center')
        self.tree_sched.pack(fill='both', expand=True, padx=5, pady=5)
        scroll_sched.config(command=self.tree_sched.yview)

    def generate_plan(self):
        for tree in [self.tree_plan, self.tree_weak, self.tree_sched]:
            for item in tree.get_children():
                tree.delete(item)
        self.lbl_warning.config(text="")

        try:
            budget_str = self.entry_budget.get().strip()
            if not budget_str:
                raise ValueError("Please enter a positive number.")
            
            budget = int(budget_str)
            if budget <= 0:
                raise ValueError("Please enter a positive number.")

            if not self.student.knowledge_points:
                raise ValueError("No knowledge points available.")

            plan, used, is_limited = build_daily_plan(self.student, budget_minutes=budget)
            today = date.today()

            for kp, est_time in plan:
                display_name = f"{kp.kp_id} ({kp.subject})"
                
                if est_time <= 40:
                    time_str = f"{est_time} min"
                else:
                    num_full_blocks = est_time // 40
                    remainder = est_time % 40
                    total_segments = num_full_blocks + (1 if remainder > 0 else 0)
                    
                    if total_segments <= 5:
                        base = est_time // total_segments
                        rem = est_time % total_segments
                        segments = [base + 1 if i < rem else base for i in range(total_segments)]
                        time_str = " + ".join(map(str, segments)) + " min"
                    else:
                        if remainder > 0:
                            time_str = f"{num_full_blocks} × 40 + {remainder} min (split to prevent fatigue)"
                        else:
                            time_str = f"{num_full_blocks} × 40 min (split to prevent fatigue)"
                            
                self.tree_plan.insert("", "end", values=(display_name, time_str))
            
            for kp in self.student.weak_points(today)[:3]:
                display_name = f"{kp.kp_id} ({kp.subject})"
                self.tree_weak.insert("", "end", values=(display_name, f"{kp.mastery(today):.2f}"))

            schedule = {}
            for kp in self.student.knowledge_points.values():
                next_review = today if kp.last_review is None else kp.last_review + timedelta(days=kp.interval)
                date_str = next_review.strftime("%Y-%m-%d")
                if date_str not in schedule: 
                    schedule[date_str] = []
                schedule[date_str].append(f"{kp.kp_id} ({kp.subject})")
            
            for d in sorted(schedule.keys()):
                label = "Today" if d == today.strftime("%Y-%m-%d") else ("Overdue" if d < today.strftime("%Y-%m-%d") else d)
                self.tree_sched.insert("", "end", values=(label, ", ".join(schedule[d])))

            if is_limited:
                self.lbl_warning.config(text=f"⚠️ Limited time! Focus only on the first task. (Used: {used}/{budget} min)", fg="#F44336")
            else:
                self.lbl_warning.config(text=f"✅ Plan generated. (Used: {used}/{budget} min)", fg="#4CAF50")
                
        except ValueError as e:
            messagebox.showerror("Input Error", f"Please enter a positive number. (Details: {str(e)})")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ================= 选项卡 3：可视化图表 =================
    def setup_visual_tab(self):
        frame = ttk.Frame(self.tab_visual)
        frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        tk.Label(frame, text="Mastery Overview (Red < 40%, Yellow 40-70%, Green > 70%)", font=self.title_font).pack(pady=10)
        
        canvas_frame = tk.Frame(frame)
        canvas_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.h_scrollbar = ttk.Scrollbar(canvas_frame, orient='horizontal')
        self.h_scrollbar.pack(side='bottom', fill='x')
        
        self.canvas = tk.Canvas(canvas_frame, bg="white", height=400, xscrollcommand=self.h_scrollbar.set)
        self.canvas.pack(fill='both', expand=True)
        self.h_scrollbar.config(command=self.canvas.xview)
        
        tk.Button(frame, text="Refresh Chart", command=self.draw_chart, bg="#2196F3", fg="white", font=self.default_font).pack(pady=5)

    def draw_chart(self):
        self.canvas.delete("all")
        if not self.student.knowledge_points:
            self.canvas.create_text(450, 200, text="No data to visualize", font=("Arial", 14, "italic"))
            self.canvas.config(scrollregion=(0, 0, 1000, 400))
            return
        
        kps = list(self.student.knowledge_points.values())
        
        # --- 核心修改点开始 ---
        bar_width, spacing, max_height = 60, 40, 250
        
        # 获取当前画布的真实宽度（如果窗口拉大，这个值会变大）
        canvas_width = self.canvas.winfo_width()
        if canvas_width <= 1:  # 防止程序刚启动时没获取到宽度
            canvas_width = 900 
            
        # 计算图表的总宽度
        chart_total_width = len(kps) * (bar_width + spacing)
        
        # 计算起始 X 坐标，保证图表居中。
        # 留出左侧 Y 轴刻度的空间（大概 50 像素）
        start_x = max(80, (canvas_width - chart_total_width) // 2 + 20)
        
        start_y = 350
        
        # 动态设置滚动区域 (如果不希望横向滚动，宽度直接固定为 canvas_width)
        # 如果你想保留横向滚动功能，就保留下面的逻辑：
        total_width = max(canvas_width, start_x + chart_total_width + 100)
        self.canvas.config(scrollregion=(0, 0, total_width, 400))
        # --- 核心修改点结束 ---

        # 画坐标轴
        self.canvas.create_line(start_x - 10, start_y, start_x + chart_total_width, start_y, width=2)
        self.canvas.create_line(start_x - 10, start_y, start_x - 10, start_y - max_height, width=2)
        
        # 画 Y 轴刻度和背景线
        for i in range(0, 11, 2):
            y = start_y - (i / 10) * max_height
            self.canvas.create_line(start_x - 15, y, start_x - 10, y)
            # 可以加一条浅灰色的横向辅助线，显得更专业
            self.canvas.create_line(start_x - 10, y, start_x + chart_total_width, y, fill="#eeeeee", dash=(4, 4))
            self.canvas.create_text(start_x - 35, y, text=f"{i*10}%", font=("Arial", 10))
            
        # 画柱状图
        for i, kp in enumerate(kps):
            mastery = kp.mastery()
            x1 = start_x + i * (bar_width + spacing)
            y1 = start_y - (mastery * max_height)
            x2 = x1 + bar_width
            y2 = start_y
            color = "#F44336" if mastery < 0.4 else ("#FFC107" if mastery <= 0.7 else "#4CAF50")
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="black")
            self.canvas.create_text(x1 + bar_width/2, y1 - 15, text=f"{mastery:.0%}", font=("Arial", 11, "bold"))
            
            # 处理名称太长的问题
            display_name = f"{kp.kp_id[:6]}..({kp.subject})" if len(kp.kp_id) > 6 else f"{kp.kp_id}({kp.subject})"
            self.canvas.create_text(x1 + bar_width/2, start_y + 15, text=display_name, font=("Arial", 10))
if __name__ == "__main__":
    root = tk.Tk()
    app = StudyPlannerGUI(root)
    root.mainloop()