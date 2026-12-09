# Smart Learning Companion: An Algorithm-Driven Study Planner

**Author:** Songxi Chen (csx537)

## Project Description
Smart Learning Companion is an algorithm-driven study planner designed to help students optimize their review schedules and manage daily study time. Unlike traditional static to-do lists, this system uses a simplified **SM-2 spaced-repetition algorithm** to calculate memory decay and track topic mastery. It also employs a **priority-weighted greedy scheduling algorithm** to dynamically allocate a user's limited daily time budget across the weakest, most urgent, and hardest topics. The application features both a lightweight Command-Line Interface (CLI) and a full Desktop Graphical User Interface (GUI) built with `tkinter`.

## Inputs & Outputs

**Inputs:**
- Knowledge points (Name, Subject, Difficulty 1-5).
- Optional Exam Dates (using relative dates like "Tomorrow" or "1 Week Later").
- Quiz Accuracy (scored from 0.0 to 1.0, representing practice question correct rates).
- Daily Available Time Budget (in minutes).

**Outputs:**
- **Today's Plan:** A prioritized list of study tasks with allocated time (including anti-fatigue time splitting).
- **Weakest Points:** A ranking of knowledge points based on current calculated mastery.
- **Upcoming Review Schedule:** A calendar view showing which topics are due for review on which future dates.
- **Visual Dashboard:** A color-coded bar chart visualizing the mastery level of each knowledge point.

## Quick Start
Please refer to [REPLICATION.md](REPLICATION.md) for detailed setup and execution instructions.

## Demo & Testing Features
To make testing and demonstration easier, the GUI includes a **"Load Demo Data"** button. 
- **Purpose:** This button instantly populates the system with sample knowledge points (e.g., Python OOP, SM-2 Algorithm, Machine Learning) and mock quiz records. 
- **Benefit:** It allows users (and evaluators) to quickly see the priority-based scheduling, time allocation, and visual charts without spending time on manual data entry.

## Feedback to the suggestions on demo fair

**1. Anti-Fatigue Time Splitting (Pomodoro Technique)**
Instead of scheduling a solid 2-hour block for a single topic, the UI automatically splits long sessions into chunks of 40 minutes or less (e.g., `40 + 40 + 20 min`). This design decision is grounded in cognitive science and the Pomodoro technique. It respects the limits of human sustained attention and prevents cognitive overload, ensuring the student actually retains the material.

**2. Why No Real-Time Timer? (Design Trade-off)**
A deliberate design choice was made to exclude a real-time, "no-rest" countdown timer. While a timer is an execution tool, *Smart Learning Companion* is an **algorithmic planning tool**. Real-time enforcement (like screen-locking) can induce anxiety and contradicts the anti-fatigue philosophy. The system provides the scientifically calculated schedule and exact durations; users are free to use their phones or existing tools for the actual countdown. The computational core focuses on calculating the optimal priority and time allocation, rather than acting as a screen locker.