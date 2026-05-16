# 🎓 University Student Portal

A complete digital banking-inspired **Student Management System** built with Python OOP principles, design patterns, and persistence techniques —

\---

## ✨ Features

|Module|Features|
|-|-|
|**Registration**|Student creation via Factory Pattern, auto ID generation|
|**Enrollment**|Course enrollment per semester/year, duplicate prevention|
|**Grade Tracking**|Marks entry with auto grade calculation (A+ to F)|
|**GPA Calculation**|Weighted GPA/CGPA, semester GPA, academic standing|
|**Transcripts**|Text, JSON, XML, Pickle formats|
|**Analytics**|GPA distribution, standings, department breakdown|
|**Persistence**|SQLite DB, JSON, XML, Pickle, text logs|
|**Frontend**|Interactive HTML/CSS/JS single-page application|

\---

## 🧱 OOP Concepts Used 

|Concept|Where Used|
|-|-|
|`@dataclass`|`Customer`, `Course`, `Enrollment`|
|`Enum`|`Department`, `Semester`, `GradePoint`, `AccountType`|
|Encapsulation|`\_balance`, `\_\_account\_number` in `Account`|
|Inheritance|`SavingsAccount`, `CurrentAccount` → `Account`|
|Polymorphism|`account\_type()` overriding in subclasses|
|Factory Pattern|`StudentFactory`, `CourseFactory`|
|Singleton|`PortalRegistry` (single registry instance)|
|Strategy Pattern|`TextTranscript`, `JSONTranscript` via `TranscriptGenerator` ABC|
|Abstraction|`TranscriptGenerator(ABC)` with `@abstractmethod`|
|Custom Exceptions|`StudentNotFoundError`, `EnrollmentError`, `GradeError`|
|Logging|`logging.basicConfig`, file + stream handlers|
|Assertions|`assert 0 <= marks <= 100`|
|Persistence|SQLite, JSON, XML, Pickle|

\---

## 🚀 Setup \& Run

### 1\. Install dependencies

```bash
cd university\_portal
pip install -r requirements.txt
```

### 2\. Run the server

```bash
python app.py
```

### 3\. Open in browser

Visit: **http://127.0.0.1:5000**

\---

## 📁 Project Structure

```
university\_portal/
│
├── portal.py          ← Core OOP system (Step 1–9 from lecture)
├── app.py             ← Flask REST API server
├── requirements.txt   ← Python dependencies
├── README.md
│
├── templates/
│   └── index.html     ← Full interactive frontend (HTML/CSS/JS)
│
├── static/            ← Static assets (if needed)
│
└── data/              ← Auto-created at runtime
    ├── portal.db      ← SQLite database
    ├── portal.log     ← Activity log
    ├── registry.json  ← JSON snapshot
    ├── \*.pkl          ← Pickle backups per student
    └── \*\_transcript.xml ← XML transcripts
```

\---

## 🔌 API Endpoints

|Method|Endpoint|Description|
|-|-|-|
|GET|`/api/students`|List all students|
|POST|`/api/students`|Register new student|
|GET|`/api/students/<id>`|Get student details|
|GET|`/api/courses`|List all courses|
|POST|`/api/enroll`|Enroll student in course|
|POST|`/api/grades`|Assign marks/grade|
|GET|`/api/transcript/<id>`|Generate transcript|

\---

## 🎓 Grade Scale

|Marks|Grade|GPA Points|
|-|-|-|
|90–100|A+|4.0|
|85–89|A|4.0|
|80–84|A-|3.7|
|75–79|B+|3.3|
|70–74|B|3.0|
|65–69|B-|2.7|
|60–64|C+|2.3|
|55–59|C|2.0|
|50–54|C-|1.7|
|45–49|D|1.0|
|< 45|F|0.0|

\---

## 🏅 Academic Standing

|CGPA Range|Standing|
|-|-|
|≥ 3.7|Dean's List|
|≥ 3.0|Good Standing|
|≥ 2.0|Satisfactory|
|≥ 1.0|Academic Probation|
|< 1.0|Academic Dismissal|



