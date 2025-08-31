from __future__ import annotations
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Dict, List, Optional, Set, Tuple

# -----------------------------
# Core Domain Models
# -----------------------------

@dataclass
class Student:
    student_id: int
    full_name: str
    age: int
    grade: str
    guardian_name: Optional[str] = None
    contact_phone: Optional[str] = None
    email: Optional[str] = None

    def profile(self) -> Dict[str, Optional[str]]:
        """Return a dictionary representation of the student's profile."""
        return {
            "student_id": str(self.student_id),
            "full_name": self.full_name,
            "age": str(self.age),
            "grade": self.grade,
            "guardian_name": self.guardian_name,
            "contact_phone": self.contact_phone,
            "email": self.email,
        }


@dataclass
class Course:
    code: str
    title: str
    capacity: int
    enrolled_students: Set[int] = field(default_factory=set)

    def has_space(self) -> bool:
        return len(self.enrolled_students) < self.capacity


@dataclass
class Enrollment:
    enrollment_id: int
    student_id: int
    course_code: str
    enrolled_on: date = field(default_factory=date.today)
    # Attendance keyed by ISO date string -> status ("P" present, "A" absent, "L" late, "E" excused)
    attendance: Dict[str, str] = field(default_factory=dict)

    def mark_attendance(self, for_date: date, status: str) -> None:
        status = status.upper()
        if status not in {"P", "A", "L", "E"}:
            raise ValueError("Invalid attendance status. Use P, A, L, or E.")
        self.attendance[for_date.isoformat()] = status

    def attendance_summary(self, start: Optional[date] = None, end: Optional[date] = None) -> Dict[str, int]:
        """Return counts of attendance statuses in the given date range."""
        counts = {"P": 0, "A": 0, "L": 0, "E": 0}
        for d_str, status in self.attendance.items():
            d = date.fromisoformat(d_str)
            if start and d < start:
                continue
            if end and d > end:
                continue
            counts[status] += 1
        return counts


@dataclass
class FeeAccount:
    student_id: int
    charges: List[Tuple[date, str, float]] = field(default_factory=list)  # (date, description, amount)
    payments: List[Tuple[date, str, float]] = field(default_factory=list)  # (date, method, amount)

    def add_charge(self, amount: float, description: str, when: Optional[date] = None) -> None:
        self.charges.append((when or date.today(), description, float(amount)))

    def record_payment(self, amount: float, method: str, when: Optional[date] = None) -> None:
        self.payments.append((when or date.today(), method, float(amount)))

    @property
    def total_charges(self) -> float:
        return round(sum(a for _, _, a in self.charges), 2)

    @property
    def total_payments(self) -> float:
        return round(sum(a for _, _, a in self.payments), 2)

    @property
    def balance(self) -> float:
        return round(self.total_charges - self.total_payments, 2)

    def statement(self) -> str:
        lines = [f"Fee Statement for Student #{self.student_id}", "-" * 40]
        lines.append("CHARGES:")
        for d, desc, amt in self.charges:
            lines.append(f"  {d.isoformat()}  {desc:<25} GHS {amt:,.2f}")
        lines.append("")
        lines.append("PAYMENTS:")
        for d, method, amt in self.payments:
            lines.append(f"  {d.isoformat()}  {method:<25} GHS {amt:,.2f}")
        lines.append("-" * 40)
        lines.append(f"Total Charges:  GHS {self.total_charges:,.2f}")
        lines.append(f"Total Payments: GHS {self.total_payments:,.2f}")
        lines.append(f"BALANCE:        GHS {self.balance:,.2f}")
        return "\n".join(lines)


# -----------------------------
# School Management System (Facade)
# -----------------------------

class SchoolManagementSystem:
    """An in-memory school management system.

    Features:
    - Student registration and profile lookup
    - Course creation and enrollment management
    - Attendance tracking per enrollment
    - Fee management (charges & payments) per student
    """

    def __init__(self) -> None:
        self._students: Dict[int, Student] = {}
        self._courses: Dict[str, Course] = {}
        self._enrollments: Dict[int, Enrollment] = {}
        self._student_enrollments: Dict[int, Set[int]] = {}
        self._fees: Dict[int, FeeAccount] = {}

        self._student_seq = 1000
        self._enrollment_seq = 1

    # ---------- Student ----------
    def register_student(
        self,
        full_name: str,
        age: int,
        grade: str,
        guardian_name: Optional[str] = None,
        contact_phone: Optional[str] = None,
        email: Optional[str] = None,
    ) -> Student:
        self._student_seq += 1
        s = Student(
            student_id=self._student_seq,
            full_name=full_name,
            age=age,
            grade=grade,
            guardian_name=guardian_name,
            contact_phone=contact_phone,
            email=email,
        )
        self._students[s.student_id] = s
        self._fees.setdefault(s.student_id, FeeAccount(student_id=s.student_id))
        self._student_enrollments.setdefault(s.student_id, set())
        return s

    def get_student(self, student_id: int) -> Student:
        if student_id not in self._students:
            raise KeyError(f"Student #{student_id} not found")
        return self._students[student_id]

    # ---------- Course ----------
    def add_course(self, code: str, title: str, capacity: int) -> Course:
        code = code.upper()
        if code in self._courses:
            raise ValueError(f"Course {code} already exists")
        c = Course(code=code, title=title, capacity=capacity)
        self._courses[code] = c
        return c

    def get_course(self, code: str) -> Course:
        code = code.upper()
        if code not in self._courses:
            raise KeyError(f"Course {code} not found")
        return self._courses[code]

    # ---------- Enrollment ----------
    def enroll_student(self, student_id: int, course_code: str) -> Enrollment:
        course = self.get_course(course_code)
        student = self.get_student(student_id)
        if not course.has_space():
            raise ValueError(f"Course {course.code} is full")
        # avoid duplicate enrollment
        existing_ids = self._student_enrollments.get(student_id, set())
        for eid in existing_ids:
            if self._enrollments[eid].course_code == course.code:
                raise ValueError(f"{student.full_name} already enrolled in {course.code}")
        self._enrollment_seq += 1
        enroll = Enrollment(
            enrollment_id=self._enrollment_seq,
            student_id=student.student_id,
            course_code=course.code,
        )
        self._enrollments[enroll.enrollment_id] = enroll
        self._student_enrollments[student.student_id].add(enroll.enrollment_id)
        course.enrolled_students.add(student.student_id)
        return enroll

    def get_student_enrollments(self, student_id: int) -> List[Enrollment]:
        self.get_student(student_id)  # validates existence
        return [self._enrollments[eid] for eid in sorted(self._student_enrollments.get(student_id, set()))]

    # ---------- Attendance ----------
    def mark_attendance(self, course_code: str, for_date: date, marks: Dict[int, str]) -> None:
        """Mark attendance for multiple students in a course on a given date.

        marks: {student_id: status}
        status in {"P","A","L","E"}
        """
        course = self.get_course(course_code)
        # Iterate all enrollments in this course and apply marks for matching student_ids
        for enroll in self._enrollments.values():
            if enroll.course_code != course.code:
                continue
            if enroll.student_id in marks:
                enroll.mark_attendance(for_date, marks[enroll.student_id])

    def attendance_report_by_course(
        self, course_code: str, start: Optional[date] = None, end: Optional[date] = None
    ) -> Dict[int, Dict[str, int]]:
        course = self.get_course(course_code)
        report: Dict[int, Dict[str, int]] = {}
        for enroll in self._enrollments.values():
            if enroll.course_code == course.code:
                report[enroll.student_id] = enroll.attendance_summary(start, end)
        return report

    # ---------- Fees ----------
    def add_fee_charge(self, student_id: int, amount: float, description: str, when: Optional[date] = None) -> None:
        self.get_student(student_id)
        self._fees[student_id].add_charge(amount, description, when)

    def record_fee_payment(self, student_id: int, amount: float, method: str, when: Optional[date] = None) -> None:
        self.get_student(student_id)
        self._fees[student_id].record_payment(amount, method, when)

    def fee_summary(self, student_id: int) -> Dict[str, float]:
        self.get_student(student_id)
        acct = self._fees[student_id]
        return {
            "total_charges": acct.total_charges,
            "total_payments": acct.total_payments,
            "balance": acct.balance,
        }

    def fee_statement(self, student_id: int) -> str:
        self.get_student(student_id)
        return self._fees[student_id].statement()

    # ---------- Utility ----------
    @staticmethod
    def parse_date(d: str) -> date:
        # Accepts formats: YYYY-MM-DD, DD/MM/YYYY, DD-MM-YYYY
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
            try:
                return datetime.strptime(d, fmt).date()
            except ValueError:
                continue
        raise ValueError("Unsupported date format. Use YYYY-MM-DD or DD/MM/YYYY.")


# -----------------------------
# Example usage & quick demo
# -----------------------------

if __name__ == "__main__":
    sms = SchoolManagementSystem()

    # 1) Register Students
    ama = sms.register_student(
        full_name="Ama Mensah", age=12, grade="JHS 1", guardian_name="Kofi Mensah", contact_phone="024-000-0000"
    )
    yaw = sms.register_student(
        full_name="Yaw Asante", age=13, grade="JHS 2", guardian_name="Akosua Asante", contact_phone="020-111-2222"
    )

    # 2) Create Courses
    math = sms.add_course("MTH101", "Mathematics", capacity=40)
    eng = sms.add_course("ENG101", "English", capacity=35)

    # 3) Enroll Students
    e1 = sms.enroll_student(ama.student_id, math.code)
    e2 = sms.enroll_student(ama.student_id, eng.code)
    e3 = sms.enroll_student(yaw.student_id, math.code)

    # 4) Mark Attendance for a given date
    d = SchoolManagementSystem.parse_date("2025-08-25")
    sms.mark_attendance(
        course_code="MTH101",
        for_date=d,
        marks={
            ama.student_id: "P",  # Ama present
            yaw.student_id: "L",  # Yaw late
        },
    )

    # 5) Fee Management
    # Add term fees and uniforms, then record a payment
    sms.add_fee_charge(ama.student_id, 750.0, "Term 1 Tuition")
    sms.add_fee_charge(ama.student_id, 120.0, "Uniform")
    sms.record_fee_payment(ama.student_id, 500.0, "Cash Deposit")

    # 6) Reports
    print("\n--- Student Profiles ---")
    print(ama.profile())
    print(yaw.profile())

    print("\n--- Attendance Report (MTH101) ---")
    report = sms.attendance_report_by_course("MTH101")
    for sid, counts in report.items():
        print(f"Student #{sid}: {counts}")

    print("\n--- Fee Statement (Ama) ---")
    print(sms.fee_statement(ama.student_id))

    print("\n--- Fee Summary (Yaw, no charges yet) ---")
    print(sms.fee_summary(yaw.student_id))
