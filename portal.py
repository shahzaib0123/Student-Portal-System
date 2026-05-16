import logging
import json
import xml.etree.ElementTree as ET
import pickle
import sqlite3
import os
from dataclasses import dataclass, field
from enum import Enum
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import Dict


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("data/portal.log"),
        logging.StreamHandler()
    ]
)

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)


class Department(Enum):
    CS   = "Computer Science"
    EE   = "Electrical Engineering"
    ME   = "Mechanical Engineering"
    BBA  = "Business Administration"
    MATH = "Mathematics"

class Semester(Enum):
    FALL   = "Fall"
    SPRING = "Spring"
    SUMMER = "Summer"

class GradePoint(Enum):
    A_PLUS  = (4.0, "A+", 90)
    A       = (4.0, "A",  85)
    A_MINUS = (3.7, "A-", 80)
    B_PLUS  = (3.3, "B+", 75)
    B       = (3.0, "B",  70)
    B_MINUS = (2.7, "B-", 65)
    C_PLUS  = (2.3, "C+", 60)
    C       = (2.0, "C",  55)
    C_MINUS = (1.7, "C-", 50)
    D       = (1.0, "D",  45)
    F       = (0.0, "F",   0)

    def __init__(self, points, letter, min_marks):
        self.points = points
        self.letter = letter
        self.min_marks = min_marks

    @staticmethod
    def from_marks(marks: float) -> "GradePoint":
        for grade in [GradePoint.A_PLUS, GradePoint.A, GradePoint.A_MINUS,
                      GradePoint.B_PLUS, GradePoint.B, GradePoint.B_MINUS,
                      GradePoint.C_PLUS, GradePoint.C, GradePoint.C_MINUS,
                      GradePoint.D, GradePoint.F]:
            if marks >= grade.min_marks:
                return grade
        return GradePoint.F

@dataclass
class Course:
    code: str
    title: str
    credit_hours: int
    department: Department
    description: str = ""

    def __str__(self):
        return f"{self.code} - {self.title} ({self.credit_hours} CH)"

@dataclass
class Enrollment:
    course: Course
    semester: Semester
    year: int
    marks: float = None
    grade: GradePoint = None

    def assign_marks(self, marks: float):
        assert 0 <= marks <= 100, "Marks must be between 0 and 100"
        self.marks = marks
        self.grade = GradePoint.from_marks(marks)
        logging.info(f"Marks {marks} assigned → Grade {self.grade.letter}")

@dataclass
class Student:
    name: str
    student_id: str
    department: Department
    email: str
    phone: str
    address: str
    enrollment_year: int
    enrollments: list = field(default_factory=list)

    def enroll(self, course: Course, semester: Semester, year: int):
        # Check not already enrolled in same course+semester+year
        for e in self.enrollments:
            if e.course.code == course.code and e.semester == semester and e.year == year:
                raise ValueError(f"Already enrolled in {course.code}")
        enrollment = Enrollment(course, semester, year)
        self.enrollments.append(enrollment)
        logging.info(f"{self.name} enrolled in {course.code}")
        return enrollment

    def calculate_gpa(self) -> float:
        graded = [e for e in self.enrollments if e.grade is not None]
        if not graded:
            return 0.0
        total_points = sum(e.grade.points * e.course.credit_hours for e in graded)
        total_credits = sum(e.course.credit_hours for e in graded)
        return round(total_points / total_credits, 2) if total_credits > 0 else 0.0

    def calculate_cgpa(self) -> float:
        return self.calculate_gpa()

    def total_credit_hours(self) -> int:
        return sum(e.course.credit_hours for e in self.enrollments if e.grade is not None)

    def get_semester_gpa(self, semester: Semester, year: int) -> float:
        graded = [e for e in self.enrollments
                  if e.grade is not None and e.semester == semester and e.year == year]
        if not graded:
            return 0.0
        total_points = sum(e.grade.points * e.course.credit_hours for e in graded)
        total_credits = sum(e.course.credit_hours for e in graded)
        return round(total_points / total_credits, 2) if total_credits > 0 else 0.0

    def academic_standing(self) -> str:
        gpa = self.calculate_gpa()
        if gpa >= 3.7:   return "Dean's List"
        if gpa >= 3.0:   return "Good Standing"
        if gpa >= 2.0:   return "Satisfactory"
        if gpa >= 1.0:   return "Academic Probation"
        return "Academic Dismissal"


class StudentFactory:
    _counter = 1000

    @classmethod
    def create(cls, name, department: Department, email, phone, address, year=None) -> Student:
        cls._counter += 1
        sid = f"STU-{cls._counter}"
        year = year or datetime.now().year
        student = Student(name, sid, department, email, phone, address, year)
        logging.info(f"Student created: {sid} - {name}")
        return student

class CourseFactory:
    @staticmethod
    def create(code, title, credit_hours, department: Department, description="") -> Course:
        return Course(code, title, credit_hours, department, description)


class PortalRegistry:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.students = {}
            cls._instance.courses = {}
        return cls._instance

    def register_student(self, student: Student):
        self.students[student.student_id] = student
        logging.info(f"Registered student: {student.student_id}")

    def register_course(self, course: Course):
        self.courses[course.code] = course

    def get_student(self, sid: str) -> Student:
        return self.students.get(sid)

    def get_course(self, code: str) -> Course:
        return self.courses.get(code)

    def all_students(self) -> list:
        return list(self.students.values())

    def all_courses(self) -> list:
        return list(self.courses.values())


class TranscriptGenerator(ABC):
    @abstractmethod
    def generate(self, student: Student) -> str:
        pass

class TextTranscript(TranscriptGenerator):
    def generate(self, student: Student) -> str:
        lines = []
        lines.append("=" * 60)
        lines.append("       UNIVERSITY STUDENT PORTAL - TRANSCRIPT")
        lines.append("=" * 60)
        lines.append(f"  Name       : {student.name}")
        lines.append(f"  Student ID : {student.student_id}")
        lines.append(f"  Department : {student.department.value}")
        lines.append(f"  Email      : {student.email}")
        lines.append(f"  CGPA       : {student.calculate_cgpa()}")
        lines.append(f"  Standing   : {student.academic_standing()}")
        lines.append(f"  Credits    : {student.total_credit_hours()} CH Completed")
        lines.append("-" * 60)
        lines.append(f"  {'Code':<10} {'Course':<28} {'CH':<4} {'Marks':<7} {'Grade'}")
        lines.append("-" * 60)
        for e in student.enrollments:
            m = f"{e.marks:.1f}" if e.marks is not None else "N/A"
            g = e.grade.letter if e.grade else "N/A"
            lines.append(f"  {e.course.code:<10} {e.course.title:<28} {e.course.credit_hours:<4} {m:<7} {g}")
        lines.append("=" * 60)
        lines.append(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("=" * 60)
        return "\n".join(lines)

class JSONTranscript(TranscriptGenerator):
    def generate(self, student: Student) -> str:
        data = {
            "student": {
                "id": student.student_id,
                "name": student.name,
                "department": student.department.value,
                "email": student.email,
                "cgpa": student.calculate_cgpa(),
                "standing": student.academic_standing(),
                "total_credits": student.total_credit_hours()
            },
            "courses": [
                {
                    "code": e.course.code,
                    "title": e.course.title,
                    "credits": e.course.credit_hours,
                    "semester": e.semester.value,
                    "year": e.year,
                    "marks": e.marks,
                    "grade": e.grade.letter if e.grade else None,
                    "grade_points": e.grade.points if e.grade else None
                }
                for e in student.enrollments
            ],
            "generated_at": datetime.now().isoformat()
        }
        return json.dumps(data, indent=2)


class StudentNotFoundError(Exception): pass
class CourseNotFoundError(Exception):  pass
class EnrollmentError(Exception):      pass
class GradeError(Exception):           pass



class PersistenceManager:
    DB_PATH = "data/portal.db"

    def __init__(self):
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.DB_PATH)
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                name TEXT, department TEXT, email TEXT,
                phone TEXT, address TEXT, enrollment_year INTEGER
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS courses (
                code TEXT PRIMARY KEY,
                title TEXT, credit_hours INTEGER,
                department TEXT, description TEXT
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS enrollments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT, course_code TEXT,
                semester TEXT, year INTEGER,
                marks REAL, grade TEXT, grade_points REAL,
                FOREIGN KEY(student_id) REFERENCES students(student_id),
                FOREIGN KEY(course_code) REFERENCES courses(code)
            )
        """)
        conn.commit()
        conn.close()

    def save_student(self, student: Student):
        conn = sqlite3.connect(self.DB_PATH)
        c = conn.cursor()
        c.execute("""
            INSERT OR REPLACE INTO students VALUES (?,?,?,?,?,?,?)
        """, (student.student_id, student.name, student.department.value,
              student.email, student.phone, student.address, student.enrollment_year))
        conn.commit()
        conn.close()
        logging.info(f"Student {student.student_id} saved to DB")

    def save_course(self, course: Course):
        conn = sqlite3.connect(self.DB_PATH)
        c = conn.cursor()
        c.execute("""
            INSERT OR REPLACE INTO courses VALUES (?,?,?,?,?)
        """, (course.code, course.title, course.credit_hours,
              course.department.value, course.description))
        conn.commit()
        conn.close()

    def save_enrollment(self, student_id: str, enrollment: Enrollment):
        conn = sqlite3.connect(self.DB_PATH)
        c = conn.cursor()
        c.execute("""
            INSERT INTO enrollments (student_id,course_code,semester,year,marks,grade,grade_points)
            VALUES (?,?,?,?,?,?,?)
        """, (student_id, enrollment.course.code, enrollment.semester.value,
              enrollment.year, enrollment.marks,
              enrollment.grade.letter if enrollment.grade else None,
              enrollment.grade.points if enrollment.grade else None))
        conn.commit()
        conn.close()

    def update_grade(self, student_id: str, course_code: str, semester: str, year: int,
                     marks: float, grade_letter: str, grade_points: float):
        conn = sqlite3.connect(self.DB_PATH)
        c = conn.cursor()
        c.execute("""
            UPDATE enrollments SET marks=?, grade=?, grade_points=?
            WHERE student_id=? AND course_code=? AND semester=? AND year=?
        """, (marks, grade_letter, grade_points, student_id, course_code, semester, year))
        conn.commit()
        conn.close()

    def load_all_students(self) -> list:
        conn = sqlite3.connect(self.DB_PATH)
        c = conn.cursor()
        c.execute("SELECT * FROM students")
        rows = c.fetchall()
        conn.close()
        return rows

    def load_all_courses(self) -> list:
        conn = sqlite3.connect(self.DB_PATH)
        c = conn.cursor()
        c.execute("SELECT * FROM courses")
        rows = c.fetchall()
        conn.close()
        return rows

    def load_student_enrollments(self, student_id: str) -> list:
        conn = sqlite3.connect(self.DB_PATH)
        c = conn.cursor()
        c.execute("""
            SELECT e.*, c.title, c.credit_hours, c.department
            FROM enrollments e
            JOIN courses c ON e.course_code = c.code
            WHERE e.student_id = ?
        """, (student_id,))
        rows = c.fetchall()
        conn.close()
        return rows

    def save_registry_json(self, registry: PortalRegistry):
        data = {
            "students": {
                sid: {
                    "name": s.name, "department": s.department.value,
                    "email": s.email, "phone": s.phone
                }
                for sid, s in registry.students.items()
            },
            "courses": {
                code: {
                    "title": c.title, "credit_hours": c.credit_hours,
                    "department": c.department.value
                }
                for code, c in registry.courses.items()
            }
        }
        with open("data/registry.json", "w") as f:
            json.dump(data, f, indent=2)

    def save_student_pickle(self, student: Student):
        path = f"data/{student.student_id}.pkl"
        with open(path, "wb") as f:
            pickle.dump(student, f)

    def load_student_pickle(self, student_id: str) -> Student:
        path = f"data/{student_id}.pkl"
        with open(path, "rb") as f:
            return pickle.load(f)

    def generate_xml_transcript(self, student: Student):
        root = ET.Element("transcript")
        info = ET.SubElement(root, "student_info")
        ET.SubElement(info, "id").text = student.student_id
        ET.SubElement(info, "name").text = student.name
        ET.SubElement(info, "department").text = student.department.value
        ET.SubElement(info, "cgpa").text = str(student.calculate_cgpa())
        ET.SubElement(info, "standing").text = student.academic_standing()
        courses_el = ET.SubElement(root, "courses")
        for e in student.enrollments:
            ce = ET.SubElement(courses_el, "course")
            ET.SubElement(ce, "code").text = e.course.code
            ET.SubElement(ce, "title").text = e.course.title
            ET.SubElement(ce, "credits").text = str(e.course.credit_hours)
            ET.SubElement(ce, "marks").text = str(e.marks) if e.marks else "N/A"
            ET.SubElement(ce, "grade").text = e.grade.letter if e.grade else "N/A"
        tree = ET.ElementTree(root)
        path = f"data/{student.student_id}_transcript.xml"
        tree.write(path)
        return path


class PortalController:
    def __init__(self):
        self.registry    = PortalRegistry()
        self.persistence = PersistenceManager()
        self._seed_courses()

    def _seed_courses(self):
        courses_data = [
            ("CS101", "Introduction to Programming",    3, Department.CS,   "Basic Python & OOP"),
            ("CS201", "Data Structures & Algorithms",   3, Department.CS,   "Arrays, Trees, Graphs"),
            ("CS301", "Database Systems",               3, Department.CS,   "SQL, NoSQL, ER Diagrams"),
            ("CS401", "Software Engineering",           3, Department.CS,   "SDLC, Agile, Design Patterns"),
            ("CS501", "Artificial Intelligence",        3, Department.CS,   "ML, Neural Networks"),
            ("MATH101","Calculus I",                    3, Department.MATH, "Limits, Derivatives"),
            ("MATH201","Linear Algebra",                3, Department.MATH, "Matrices, Vectors"),
            ("EE101", "Circuit Analysis",               3, Department.EE,   "Ohm's Law, Kirchhoff"),
            ("BBA101","Principles of Management",       3, Department.BBA,  "Planning, Organizing"),
            ("ME101", "Engineering Mechanics",          3, Department.ME,   "Statics, Dynamics"),
        ]
        for data in courses_data:
            c = CourseFactory.create(*data)
            self.registry.register_course(c)
            self.persistence.save_course(c)

    def register_student(self, name, dept_key, email, phone, address) -> Student:
        dept = Department[dept_key]
        student = StudentFactory.create(name, dept, email, phone, address)
        self.registry.register_student(student)
        self.persistence.save_student(student)
        self.persistence.save_student_pickle(student)
        return student

    def enroll_student(self, student_id, course_code, semester_key, year) -> Enrollment:
        student = self.registry.get_student(student_id)
        if not student:
            raise StudentNotFoundError(f"Student {student_id} not found")
        course = self.registry.get_course(course_code)
        if not course:
            raise CourseNotFoundError(f"Course {course_code} not found")
        semester = Semester[semester_key]
        enrollment = student.enroll(course, semester, year)
        self.persistence.save_enrollment(student_id, enrollment)
        return enrollment

    def assign_grade(self, student_id, course_code, semester_key, year, marks) -> GradePoint:
        student = self.registry.get_student(student_id)
        if not student:
            raise StudentNotFoundError(f"Student {student_id} not found")
        semester = Semester[semester_key]
        for e in student.enrollments:
            if (e.course.code == course_code and
                e.semester == semester and e.year == year):
                e.assign_marks(float(marks))
                self.persistence.update_grade(
                    student_id, course_code, semester.value, year,
                    e.marks, e.grade.letter, e.grade.points
                )
                self.persistence.save_student_pickle(student)
                return e.grade
        raise EnrollmentError(f"No enrollment found for {course_code}")

    def generate_transcript(self, student_id, fmt="text") -> str:
        student = self.registry.get_student(student_id)
        if not student:
            raise StudentNotFoundError(f"Student {student_id} not found")
        if fmt == "json":
            gen = JSONTranscript()
        else:
            gen = TextTranscript()
        transcript = gen.generate(student)
        # Also save XML
        self.persistence.generate_xml_transcript(student)
        # Save JSON registry
        self.persistence.save_registry_json(self.registry)
        return transcript

    def get_student_summary(self, student_id) -> dict:
        student = self.registry.get_student(student_id)
        if not student:
            raise StudentNotFoundError(f"Student {student_id} not found")
        return {
            "id": student.student_id,
            "name": student.name,
            "department": student.department.value,
            "email": student.email,
            "phone": student.phone,
            "address": student.address,
            "cgpa": student.calculate_cgpa(),
            "standing": student.academic_standing(),
            "total_credits": student.total_credit_hours(),
            "enrollment_year": student.enrollment_year,
            "enrollments": [
                {
                    "course_code": e.course.code,
                    "course_title": e.course.title,
                    "credit_hours": e.course.credit_hours,
                    "semester": e.semester.value,
                    "year": e.year,
                    "marks": e.marks,
                    "grade": e.grade.letter if e.grade else None,
                    "grade_points": e.grade.points if e.grade else None
                }
                for e in student.enrollments
            ]
        }

    def all_students_summary(self) -> list:
        result = []
        for s in self.registry.all_students():
            result.append({
                "id": s.student_id,
                "name": s.name,
                "department": s.department.value,
                "email": s.email,
                "cgpa": s.calculate_cgpa(),
                "standing": s.academic_standing(),
                "total_credits": s.total_credit_hours()
            })
        return result

    def all_courses_list(self) -> list:
        return [
            {
                "code": c.code,
                "title": c.title,
                "credit_hours": c.credit_hours,
                "department": c.department.value,
                "description": c.description
            }
            for c in self.registry.all_courses()
        ]



if __name__ == "__main__":
    portal = PortalController()

    # Register students
    s1 = portal.register_student("Ali Hassan",    "CS",   "ali@uni.edu",    "0300-1111111", "Lahore")
    s2 = portal.register_student("Sara Malik",    "EE",   "sara@uni.edu",   "0300-2222222", "Karachi")
    s3 = portal.register_student("Umar Farooq",  "BBA",  "umar@uni.edu",   "0300-3333333", "Islamabad")

    # Enroll
    portal.enroll_student(s1.student_id, "CS101",   "FALL",   2024)
    portal.enroll_student(s1.student_id, "MATH101",  "FALL",   2024)
    portal.enroll_student(s1.student_id, "CS201",   "SPRING", 2025)

    portal.enroll_student(s2.student_id, "EE101",   "FALL",   2024)
    portal.enroll_student(s2.student_id, "MATH201", "FALL",   2024)

    # Assign grades
    portal.assign_grade(s1.student_id, "CS101",   "FALL",   2024, 92)
    portal.assign_grade(s1.student_id, "MATH101",  "FALL",   2024, 78)
    portal.assign_grade(s2.student_id, "EE101",   "FALL",   2024, 85)
    portal.assign_grade(s2.student_id, "MATH201", "FALL",   2024, 88)

    # Print transcripts
    print(portal.generate_transcript(s1.student_id))
    print("\nJSON Transcript:")
    print(portal.generate_transcript(s1.student_id, fmt="json"))

    # GPA check
    print(f"\n{s1.name} CGPA: {s1.calculate_cgpa()} | {s1.academic_standing()}")
    print(f"{s2.name} CGPA: {s2.calculate_cgpa()} | {s2.academic_standing()}")
