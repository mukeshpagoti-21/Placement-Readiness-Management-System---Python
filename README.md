# Placement Readiness Management System (Python)

A command-line **Placement Readiness Management System** built with pure Python (standard library only). It helps training institutes manage batches, track student progress across attendance, assessments, projects, practice, and mock interviews, evaluate placement eligibility, and persist records and reports using safe TXT-based storage.

## Features

- **Batch Management**: Create training batches and view enrolled students.
- **Student Registration**: Register students with input validation (non-empty fields, alphabets-only names/tracks/instructors, 10-digit phone numbers, `@gmail.com` validation in the CLI, and delimiter-safe IDs).
- **Attendance Tracking**: Record `attended` / `total` sessions and calculate attendance percentage.
- **Assessment Tracking**:
  - Weighted **Python** composite score: `30% Theory + 40% Coding + 30% MCQ`.
  - Core subject score entry (`python`, `sql`, `fast_api`, `reactjs`) supporting `*args` and `**kwargs`.
- **Activity Tracking**:
  - **Capstone Project** (`Not Started`, `In Progress`, `Submitted`, `Approved`) with score.
  - **Practice Sessions** and coding problems solved.
  - **Mock Interviews** (`Not Scheduled`, `Scheduled`, `Cleared`, `Failed`) with technical and communication ratings.
- **Overall Progress & Categories**: Weighted readiness score (0–100%) and automatic tier classification (`Platinum`, `Gold`, `Silver`, `Bronze`).
- **Placement Eligibility Check**: Evaluates all readiness criteria and lists exact gaps to address.
- **Search & Directory**: Search students by `name`, `id`, `batch`, or `category`, or list all batches and students.
- **Performance Analytics**: Rank top performers and flag students needing improvement.
- **Batch Skill Analysis**: Auto-derived skills combined with custom skill tags, analyzed via Python set operations (`union` for all skills, `intersection` for common skills).
- **Safe TXT Persistence & Reports**:
  - Delimiter-escaped TXT storage (`batches.txt`, `students.txt`) with round-trip validation, temp-file staging, `.bak` backups, and rollback on failure.
  - Export formatted summary and single-student TXT reports.
- **Back Navigation**: Type `back` at any prompt to return to the previous question or main menu.

## Python & OOP Concepts Demonstrated

- **OOP**: Classes, encapsulation (`@property` getters/setters), inheritance (`Student` extends `Person`; `StudentReport` and `SummaryReport` extend abstract base class `ReportGenerator`), and polymorphism (`get_summary()`, `generate()`).
- **Data Structures**: Tuples for immutable constants, dictionaries for structured metrics, lists for rankings/reports, and sets for skill tracking and batch analysis.
- **Flexible Arguments**: `*args` and `**kwargs` in `update_scores()`, `record_subject_scores()`, and `add_skills()`.
- **Custom Exceptions**: `PlacementError` base class with `ValidationError`, `NotFoundError`, `DuplicateError`, and `FileStorageError`.
- **Safe File Handling**: Atomic replacement via `os.replace`, flushing with `os.fsync`, escaping/unescaping delimiters, and recovery prompts on corrupt files.

## Project Structure

```text
.
├── main.py         # Interactive CLI menu (10 options) and isolated --demo mode
├── manager.py      # PlacementManager coordinating core workflows and analytics
├── models.py       # Domain models (Person, Student, Batch), constants, and validators
├── reports.py      # ReportGenerator subclasses and safe atomic TxtStorage
├── exceptions.py   # Custom exception hierarchy
└── .gitignore      # Ignores cache, virtual environments, backups, and demo_data/
```

## Getting Started

### Prerequisites

- **Python 3.9+** (uses only the Python standard library — no external packages required)

### Clone & Run

```bash
git clone https://github.com/mukeshpagoti-21/Placement-Readiness-Management-System---Python.git
cd Placement-Readiness-Management-System---Python
```

#### Interactive CLI Mode

```bash
python main.py
```

If no saved records exist in `data/`, the application automatically seeds sample batches (`B01`, `B02`) and students (`STU101`, `STU102`, `STU103`) to get started quickly.

#### Isolated Demo Mode

Run a self-contained walkthrough in `demo_data/` without modifying live data in `data/`:

```bash
python main.py --demo
```

Sample output:

```text
=== PLACEMENT READINESS SYSTEM DEMO ===
Batches    : ['B01', 'B02']
Students   : 3

-- Top Performers --
  #1 [STU101] Manoj Ram (Batch: B01) | Att: 92.0% | Progress: 92.36% | Platinum | Eligible: True
  #2 [STU102] Hari Krishna (Batch: B01) | Att: 84.0% | Progress: 80.02% | Gold | Eligible: True
  #3 [STU103] Cheatan (Batch: B02) | Att: 64.0% | Progress: 42.68% | Bronze | Eligible: False

-- Students Needing Improvement --
  STU103 (Cheatan) - 42.68% -> Attendance 64.0% < 80%, Technical average 51.1% < 70%, Project status is 'In Progress' (needs 'Approved'), Mock interview is 'Failed' (needs 'Cleared'), Practice problems 22 < 50

-- Batch B01 Skills (Set Operations) --
  All Skills   : ['CAPSTONE', 'FAST_API', 'INTERVIEW_READY', 'PROBLEM_SOLVING', 'PYTHON', 'REACTJS', 'SQL']
  Common Skills: ['CAPSTONE', 'FAST_API', 'INTERVIEW_READY', 'PROBLEM_SOLVING', 'PYTHON', 'REACTJS', 'SQL']
```

## Interactive Menu

1. Create Batch
2. Register Student
3. Record Attendance
4. Update Student Scores *(Python breakdown or SQL / FastAPI / ReactJS)*
5. Update Student Activities *(Project, Practice Sessions, Mock Interview)*
6. View Student Progress & Eligibility
7. Search Students / List All
8. View Performance *(Top Performers / Students Needing Improvement)*
9. Export TXT Reports *(Summary or Single Student)*
10. Save & Exit

## Scoring & Eligibility Rules

### Overall Progress Weights

| Component | Weight | Calculation |
| :--- | :---: | :--- |
| Attendance | 15% | `(attended / total) * 100` |
| Assessments | 35% | Average of `python`, `sql`, `fast_api`, and `reactjs` |
| Project | 25% | `Approved`: score; `Submitted`: `min(85, score)`; `In Progress`: `40`; `Not Started`: `0` |
| Practice | 10% | `min(100, problems_solved)` |
| Mock Interview | 15% | `Cleared`: avg of tech & comm; `Scheduled`: `40`; `Failed`: `20`; `Not Scheduled`: `0` |

### Performance Categories

- **Platinum**: Progress ≥ 85%, Attendance ≥ 80%, and Project status is `Approved`
- **Gold**: Progress ≥ 75%
- **Silver**: Progress ≥ 60%
- **Bronze**: Progress < 60%

### Placement Eligibility Criteria

A student is marked **Eligible** only when all of the following are met:

- Attendance ≥ `80%`
- Technical subject average ≥ `70%`
- Project status is `Approved`
- Mock interview status is `Cleared`
- Practice problems solved ≥ `50`

### Auto-Derived Skills

Skills are synchronized automatically from current student records:

- Core subject score ≥ `60` → `PYTHON`, `SQL`, `FAST_API`, `REACTJS`
- Project status `Approved` → `CAPSTONE`
- Practice problems solved ≥ `50` → `PROBLEM_SOLVING`
- Mock interview status `Cleared` → `INTERVIEW_READY`

## Data Storage & Exported Reports

- **Live Data**: `data/batches.txt` and `data/students.txt` (previous valid versions are backed up as `.bak` on save).
- **Exported Reports**: Saved under `data/reports/` (`placement_summary.txt`, `student_<ID>.txt`, and `batch_<ID>.txt` when called programmatically).
- **Demo Output**: `demo_data/` (ignored by `.gitignore`).

## Author

- **Mukesh Pagoti** — [@mukeshpagoti-21](https://github.com/mukeshpagoti-21)
