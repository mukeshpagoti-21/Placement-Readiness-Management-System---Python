"""Main entry point: Interactive CLI menu and isolated --demo mode."""

import os
import shutil
import sys
from typing import Optional

from exceptions import FileStorageError, PlacementError
from manager import PlacementManager
from reports import APP_DIR

DEFAULT_DEMO_DIR = os.path.join(APP_DIR, "demo_data")


def seed_sample_data(manager: PlacementManager) -> None:
    """Populate realistic sample batches and students for demo/testing."""
    if manager.batches:
        return

    manager.create_batch("B01", "Data Analytics ", "Data Analytics", "SOMU SHEKAR")
    manager.create_batch("B02", "Python Full Stack", "Full Stack", "YASWANTH KUMAR")

    # Top performer (Platinum, Eligible)
    manager.register_student("STU101", "MANOJ RAM", "ram@gmail.com", "9876543210", "B01")
    manager.record_attendance("STU101", 46, 50)
    manager.record_python_score("STU101", 90, 95, 88)
    manager.record_subject_scores("STU101", sql=92, fast_api=88, reactjs=91)
    manager.record_project("STU101", "Sales Forecasting Dashboard", "Approved", 94)
    manager.record_practice("STU101", 25, 110)
    manager.record_mock_interview("STU101", "Cleared", tech=90, comm=88)

    # Solid performer (Gold, Eligible)
    manager.register_student("STU102", "HARI KRISHNA", "krishna@gmail.com", "9876543211", "B01")
    manager.record_attendance("STU102", 42, 50)
    manager.record_python_score("STU102", 80, 82, 78)
    manager.record_subject_scores("STU102", sql=84, fast_api=79, reactjs=81)
    manager.record_project("STU102", "Customer Churn Analysis", "Approved", 82)
    manager.record_practice("STU102", 18, 70)
    manager.record_mock_interview("STU102", "Cleared", tech=78, comm=76)

    # Student needing improvement (Bronze, Not Eligible)
    manager.register_student("STU103", "CHEATAN", "cheathan@gmail.com", "8765439212", "B02")
    manager.record_attendance("STU103", 32, 50)
    manager.record_python_score("STU103", 52, 48, 55)
    manager.record_subject_scores("STU103", sql=45, fast_api=58, reactjs=50)
    manager.record_project("STU103", "Inventory Tracker", "In Progress", 40)
    manager.record_practice("STU103", 6, 22)
    manager.record_mock_interview("STU103", "Failed", tech=42, comm=50)


def run_demo(demo_dir: Optional[str] = None) -> None:
    """Run a concise demonstration in an isolated demo folder without touching live data."""
    target_dir = os.path.abspath(demo_dir) if demo_dir is not None else DEFAULT_DEMO_DIR
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)

    manager = PlacementManager(data_dir=target_dir)
    seed_sample_data(manager)

    print("\n=== PLACEMENT READINESS SYSTEM DEMO ===")
    print(f"Demo Folder: {target_dir}")
    print(f"Batches    : {list(manager.batches.keys())}")
    print(f"Students   : {len(manager.students)}")

    print("\n-- Top Performers --")
    for rank, (student, score, category) in enumerate(manager.get_top_performers(3), start=1):
        eligible, _ = manager.check_placement_eligibility(student)
        print(f"  #{rank} {student.get_summary()} | Progress: {score}% | {category} | Eligible: {eligible}")

    print("\n-- Students Needing Improvement --")
    for student, score, reasons in manager.get_students_needing_improvement():
        print(f"  {student.student_id} ({student.name}) - {score}% -> {', '.join(reasons)}")

    print("\n-- Search Example (query='Manoj') --")
    for s in manager.search_students("Manoj", by="name"):
        print(f"  Found: {s.get_summary()}")

    print("\n-- Batch B01 Skills (Set Operations) --")
    skills = manager.analyze_batch_skills("B01")
    print(f"  All Skills   : {sorted(skills['all_skills'])}")
    print(f"  Common Skills: {sorted(skills['common_skills'])}")

    manager.save_data()
    p1 = manager.export_student_report("STU101")
    p2 = manager.export_summary_report()
    print(f"\nSaved demo TXT data & reports:\n  - {p1}\n  - {p2}")



class GoBack(Exception):
    """Raised when the user types 'back'."""


def ask(prompt: str) -> str:
    """Read input; typing 'back' returns to the menu."""
    value = input(prompt).strip()
    if value.lower() == "back":
        raise GoBack
    return value


def collect(*steps):
    """Ask questions in order. Typing 'back' returns to the previous question.
    On the first question, 'back' returns to the main menu."""
    answers = {}
    i = 0
    while i < len(steps):
        key, ask_fn = steps[i]
        try:
            answers[key] = ask_fn()
            i += 1
        except GoBack:
            if i == 0:
                raise
            i -= 1
    return answers


def input_required(prompt: str) -> str:
    """Read non-empty text."""
    while True:
        value = ask(prompt)
        if value:
            return value
        print("Invalid input: this field cannot be empty. Please try again.")


def input_letters(prompt: str) -> str:
    """Accept letters and spaces only."""
    while True:
        value = ask(prompt)
        if value and all(ch.isalpha() or ch.isspace() for ch in value) and any(ch.isalpha() for ch in value):
            return value
        print("Invalid input: enter alphabets only. Numbers and special characters are not allowed.")


def input_digits(prompt: str, length: Optional[int] = None) -> str:
    """Accept whole numbers only, optionally with an exact digit count."""
    while True:
        value = ask(prompt)
        if value.isdigit() and (length is None or len(value) == length):
            return value
        rule = f" exactly {length} digits" if length else " digits only"
        print(f"Invalid input: please enter{rule}. Alphabets and special characters are not allowed.")


def input_number(prompt: str, minimum: float = 0, maximum: Optional[float] = None) -> float:
    """Accept numeric values (integer or decimal) within a range."""
    while True:
        raw = ask(prompt)
        try:
            value = float(raw)
            if value < minimum or (maximum is not None and value > maximum):
                upper = f" and at most {maximum}" if maximum is not None else ""
                print(f"Invalid input: enter a number from {minimum}{upper}.")
                continue
            return value
        except ValueError:
            print("Invalid input: numbers only. Please do not enter alphabets.")


def input_gmail(prompt: str = "Gmail address: ") -> str:
    """Require a valid-looking address ending exactly in @gmail.com."""
    import re
    pattern = re.compile(r"^[A-Za-z0-9._%+-]+@gmail\.com$")
    while True:
        value = ask(prompt)
        if pattern.fullmatch(value):
            return value
        print("Invalid email: enter a Gmail address ending with @gmail.com (example: name@gmail.com).")


def input_choice(prompt: str, allowed: set[str]) -> str:
    while True:
        value = ask(prompt)
        if value in allowed:
            return value
        print(f"Invalid choice: enter one of {', '.join(sorted(allowed))}.")


def run_cli() -> None:
    """Interactive 10-option menu with grouped student operations."""
    manager = PlacementManager()
    try:
        manager.load_data()
    except FileStorageError as exc:
        print(f"\n[RECOVERY NOTICE] Could not load saved records: {exc}")
        print(f"Original files in '{manager.storage.base_dir}' have been preserved untouched.")
        reply = input("Start with an empty in-memory session instead? (y/N): ").strip().lower()
        if reply != "y":
            print("Exiting without modifying saved files.")
            return
        manager = PlacementManager()

    if not manager.batches and not manager.students:
        seed_sample_data(manager)

    menu = """
--- Placement Readiness Menu ---
1. Create Batch
2. Register Student
3. Record Attendance
4. Update Student Scores
5. Update Student Activities
6. View Student Progress & Eligibility
7. Search Students / List All
8. View Performance
9. Export TXT Reports
10. Save & Exit
"""

    while True:
        print(menu)
        choice = input("Choose an option (1-10): ").strip()
        try:
            if choice == "1":
                f = collect(
                    ("bid", lambda: input_required("Batch ID: ")),
                    ("name", lambda: input_required("Batch Name: ")),
                    ("track", lambda: input_letters("Track (alphabets only): ")),
                    ("inst", lambda: input_letters("Instructor name (alphabets only): ")),
                )
                manager.create_batch(f["bid"], f["name"], f["track"], f["inst"])
                print("Batch created.")

            elif choice == "2":
                f = collect(
                    ("sid", lambda: input_required("Student ID: ")),
                    ("name", lambda: input_letters("Student name (alphabets only): ")),
                    ("email", lambda: input_gmail("Email (must end with @gmail.com): ")),
                    ("phone", lambda: input_digits("Phone (10 digits): ", length=10)),
                    ("bid", lambda: input_required("Batch ID: ")),
                )
                manager.register_student(f["sid"], f["name"], f["email"], f["phone"], f["bid"])
                print("Student registered.")

            elif choice == "3":
                f = collect(
                    ("sid", lambda: input_required("Student ID: ")),
                    ("att", lambda: int(input_digits("Attended sessions (whole numbers only): "))),
                    ("tot", lambda: int(input_digits("Total sessions (whole numbers only): "))),
                )
                pct = manager.record_attendance(f["sid"], f["att"], f["tot"])
                print(f"Attendance updated: {pct}%")

            elif choice == "4":
                print("\n--- Update Student Scores ---")
                print("1. Python Scores")
                print("2. SQL / FastAPI / ReactJS Scores")
                score_choice = input_choice("Choose score type (1-2): ", {"1", "2"})
                if score_choice == "1":
                    f = collect(
                        ("sid", lambda: input_required("Student ID: ")),
                        ("t", lambda: input_number("Theory (0-100): ", 0, 100)),
                        ("c", lambda: input_number("Coding (0-100): ", 0, 100)),
                        ("m", lambda: input_number("MCQ (0-100): ", 0, 100)),
                    )
                    score = manager.record_python_score(f["sid"], f["t"], f["c"], f["m"])
                    print(f"Python composite score: {score}%")
                elif score_choice == "2":
                    f = collect(
                        ("sid", lambda: input_required("Student ID: ")),
                        ("sql", lambda: input_number("SQL score (0-100): ", 0, 100)),
                        ("fast_api", lambda: input_number("FastAPI score (0-100): ", 0, 100)),
                        ("pbi", lambda: input_number("ReactJS score (0-100): ", 0, 100)),
                    )
                    scores = manager.record_subject_scores(
                        f["sid"], sql=f["sql"], fast_api=f["fast_api"], reactjs=f["pbi"]
                    )
                    print(f"Updated scores: {scores}")
                else:
                    print("Invalid score type. No changes made.")

            elif choice == "5":
                print("\n--- Update Student Activities ---")
                print("1. Update Project Status")
                print("2. Update Practice Sessions")
                print("3. Update Mock Interview")
                activity_choice = input_choice("Choose activity (1-3): ", {"1", "2", "3"})
                if activity_choice in {"1", "2", "3"}:
                    if activity_choice == "1":
                        f = collect(
                            ("sid", lambda: input_required("Student ID: ")),
                            ("title", lambda: input_required("Project Title: ")),
                            ("status", lambda: input_choice(
                                "Status (Not Started/In Progress/Submitted/Approved): ",
                                {"Not Started", "In Progress", "Submitted", "Approved"})),
                            ("score", lambda: input_number("Score (0-100): ", 0, 100)),
                        )
                        manager.record_project(f["sid"], f["title"], f["status"], f["score"])
                        print("Project updated.")
                    elif activity_choice == "2":
                        f = collect(
                            ("sid", lambda: input_required("Student ID: ")),
                            ("sess", lambda: int(input_digits("Sessions count (whole numbers only): "))),
                            ("probs", lambda: int(input_digits("Problems solved (whole numbers only): "))),
                        )
                        manager.record_practice(f["sid"], f["sess"], f["probs"])
                        print("Practice updated.")
                    else:
                        f = collect(
                            ("sid", lambda: input_required("Student ID: ")),
                            ("status", lambda: input_choice(
                                "Status (Not Scheduled/Scheduled/Cleared/Failed): ",
                                {"Not Scheduled", "Scheduled", "Cleared", "Failed"})),
                            ("tech", lambda: input_number("Tech rating (0-100): ", 0, 100)),
                            ("comm", lambda: input_number("Comm rating (0-100): ", 0, 100)),
                        )
                        manager.record_mock_interview(f["sid"], f["status"], f["tech"], f["comm"])
                        print("Mock interview updated.")
                else:
                    print("Invalid activity. No changes made.")

            elif choice == "6":
                sid = input_required("Student ID: ")
                student = manager.get_student(sid)
                progress = manager.calculate_overall_progress(student)
                category = manager.get_performance_category(student)
                eligible, reasons = manager.check_placement_eligibility(student)
                print(f"{student.get_summary()} | Progress: {progress}% | Category: {category} | Eligible: {eligible}")
                for reason in reasons:
                    print(f"  - {reason}")

            elif choice == "7":
                print("\n--- Student Directory ---")
                print("1. Search Students")
                print("2. List All Batches & Students")
                directory_choice = input_choice("Choose an option (1-2): ", {"1", "2"})
                if directory_choice == "1":
                    by = input("Search by (name/id/batch/category): ")
                    query = input("Search query: ")
                    results = manager.search_students(query, by=by)
                    print(f"Found {len(results)} student(s):")
                    for student in results:
                        print(" ", student.get_summary())
                elif directory_choice == "2":
                    for batch in manager.batches.values():
                        print(f"Batch {batch.batch_id}: {batch.name} ({batch.track}) - {len(batch.student_ids)} students")
                    for student in manager.students.values():
                        print(" ", student.get_summary())
                else:
                    print("Invalid directory option.")

            elif choice == "8":
                print("\n--- View Performance ---")
                print("1. Top Performers")
                print("2. Students Needing Improvement")
                performance_choice = input_choice("Choose a report (1-2): ", {"1", "2"})
                if performance_choice == "1":
                    n = int(input_digits("How many top performers? (whole number): "))
                    for idx, (student, score, category) in enumerate(manager.get_top_performers(n), start=1):
                        print(f"#{idx} {student.student_id} {student.name} - {score}% ({category})")
                elif performance_choice == "2":
                    flagged = manager.get_students_needing_improvement()
                    if not flagged:
                        print("No students currently need improvement.")
                    for student, score, reasons in flagged:
                        print(f"{student.student_id} {student.name} ({score}%): {', '.join(reasons)}")
                else:
                    print("Invalid performance option.")

            elif choice == "9":
                print("\n--- Export TXT Reports ---")
                print("1. Summary report (all students)")
                print("2. Single student report")
                export_choice = input_choice("Choose a report (1-2): ", {"1", "2"})
                if export_choice == "1":
                    path = manager.export_summary_report()
                    print(f"Summary report exported to {path}")
                else:
                    sid = input_required("Student ID: ")
                    path = manager.export_student_report(sid)
                    print(f"Student report exported to {path}")

            elif choice == "10":
                manager.save_data()
                print("Data saved to TXT files. Goodbye!")
                break

            else:
                print("Invalid option. Choose 1-10.")
        except GoBack:
            print("Going back to the menu.")
        except (PlacementError, ValueError) as exc:
            print(f"Error: {exc}")


if __name__ == "__main__":
    try:
        if "--demo" in sys.argv:
            run_demo()
        else:
            run_cli()

    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user.")
        print("Thank you for using Placement Readiness System!")