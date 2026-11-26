import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Iterator, List, Optional


# ==========================================
# DOMAIN MODELS (EXERCISES 1, 2 & 3)
# ==========================================
class Client:
    def __init__(
        self,
        dni: str,
        first_name: str,
        surname: str,
        address: str,
        postcode: str,
        city: str,
        phone: str,
    ):
        self.dni = dni.strip().upper()
        self.first_name = first_name.strip()
        self.surname = surname.strip()
        self.address = address.strip()
        self.postcode = postcode.strip()
        self.city = city.strip()
        self.phone = phone.strip()

    def __str__(self) -> str:
        return (
            f"ID (DNI): {self.dni} | {self.first_name} {self.surname} | "
            f"Address: {self.address}, {self.postcode} ({self.city}) | "
            f"Phone: {self.phone}"
        )


class MaintenanceRecord:
    def __init__(
        self,
        client_dni: str,
        date: str,
        description: str,
        amount: float,
        technician: str,
        paid: bool = False,
        invoice_id: Optional[int] = None,
        id: Optional[int] = None,
    ):
        self.id = id
        self.client_dni = client_dni.strip().upper()
        self.date = date.strip()
        self.description = description.strip()
        self.amount = float(amount)
        self.technician = technician.strip()
        self.paid = bool(paid)
        self.invoice_id = invoice_id

    def __str__(self) -> str:
        status = f"PAID (Invoice #{self.invoice_id})" if self.paid else "UNPAID"
        return (
            f"Record #{self.id} | Client: {self.client_dni} | Date: {self.date} | "
            f"Technician: {self.technician} | Amount: €{self.amount:.2f} | "
            f"Status: {status} | Desc: {self.description}"
        )


class Invoice:
    def __init__(
        self,
        creation_date: str,
        client_dni: str,
        total: float,
        records: Optional[List[MaintenanceRecord]] = None,
        id: Optional[int] = None,
    ):
        self.id = id
        self.creation_date = creation_date.strip()
        self.client_dni = client_dni.strip().upper()
        self.total = float(total)
        self.records = records if records is not None else []

    def __str__(self) -> str:
        return (
            f"Invoice #{self.id} | Date: {self.creation_date} | "
            f"Client: {self.client_dni} | Total Paid: €{self.total:.2f}"
        )


class Teacher:
    def __init__(
        self,
        first_name: str,
        surname: str,
        address: str,
        phone: str,
        salary: float,
        id: Optional[int] = None,
    ):
        self.id = id
        self.first_name = first_name.strip()
        self.surname = surname.strip()
        self.address = address.strip()
        self.phone = phone.strip()
        self.salary = float(salary)

    def __str__(self) -> str:
        return (
            f"Teacher #{self.id} | {self.first_name} {self.surname} | "
            f"Address: {self.address} | Phone: {self.phone} | Salary: €{self.salary:.2f}"
        )


class Subject:
    def __init__(
        self,
        course_id: int,
        name: str,
        hours: int,
        teacher_id: Optional[int] = None,
        id: Optional[int] = None,
    ):
        self.id = id
        self.course_id = int(course_id)
        self.name = name.strip()
        self.hours = int(hours)
        self.teacher_id = teacher_id

    def __str__(self) -> str:
        teacher_info = f"Teacher #{self.teacher_id}" if self.teacher_id else "Unassigned"
        return f"Subject #{self.id} | {self.name} ({self.hours}h) | Teacher: {teacher_info}"


class Course:
    def __init__(
        self,
        name: str,
        price: float,
        max_students: int,
        start_date: str,
        end_date: str,
        duration_hours: int = 0,
        subjects: Optional[List[Subject]] = None,
        enrolled_clients: Optional[List[Client]] = None,
        id: Optional[int] = None,
    ):
        self.id = id
        self.name = name.strip()
        self.duration_hours = int(duration_hours)
        self.price = float(price)
        self.max_students = int(max_students)
        self.start_date = start_date.strip()
        self.end_date = end_date.strip()
        self.subjects = subjects if subjects is not None else []
        self.enrolled_clients = enrolled_clients if enrolled_clients is not None else []

    def __str__(self) -> str:
        return (
            f"Course #{self.id} | {self.name} | Duration: {self.duration_hours}h | "
            f"Price: €{self.price:.2f} | Capacity: {len(self.enrolled_clients)}/{self.max_students} | "
            f"Dates: {self.start_date} to {self.end_date}"
        )


class Auditor:
    def __init__(
        self,
        first_name: str,
        surname: str,
        company_cif: str,
        company_name: str,
        company_address: str,
        company_phone: str,
        id: Optional[int] = None,
    ):
        self.id = id
        self.first_name = first_name.strip()
        self.surname = surname.strip()
        self.company_cif = company_cif.strip().upper()
        self.company_name = company_name.strip()
        self.company_address = company_address.strip()
        self.company_phone = company_phone.strip()

    def __str__(self) -> str:
        return (
            f"Auditor #{self.id} | {self.first_name} {self.surname} | "
            f"Company: {self.company_name} (CIF: {self.company_cif}) | "
            f"Address: {self.company_address} | Phone: {self.company_phone}"
        )


class Material:
    def __init__(
        self,
        name: str,
        purchase_price: float,
        id: Optional[int] = None,
    ):
        self.id = id
        self.name = name.strip()
        self.purchase_price = float(purchase_price)

    def __str__(self) -> str:
        return f"Material #{self.id} | {self.name} | Purchase Price: €{self.purchase_price:.2f}"


class Audit:
    def __init__(
        self,
        creation_date: str,
        auditor_id: int,
        auditor_pay: float = 0.0,
        end_date: Optional[str] = None,
        records: Optional[List[MaintenanceRecord]] = None,
        materials: Optional[List[Material]] = None,
        id: Optional[int] = None,
    ):
        self.id = id
        self.creation_date = creation_date.strip()
        self.auditor_id = int(auditor_id)
        self.auditor_pay = float(auditor_pay)
        self.end_date = end_date.strip() if end_date else None
        self.records = records if records is not None else []
        self.materials = materials if materials is not None else []

    @property
    def is_finished(self) -> bool:
        return self.end_date is not None

    def __str__(self) -> str:
        status = f"FINISHED (End Date: {self.end_date})" if self.is_finished else "IN PROGRESS"
        return (
            f"Audit #{self.id} | Created: {self.creation_date} | Auditor #{self.auditor_id} | "
            f"Auditor Pay (20%): €{self.auditor_pay:.2f} | Status: {status}"
        )


# ==========================================
# SYSTEM CONTROLLER
# ==========================================
class SIGEMPSystem:
    def __init__(self, db_path: Optional[str] = None, schema_path: Optional[str] = None):
        base_dir = Path(__file__).resolve().parent
        self.db_path = str(base_dir / "sigemp.db") if db_path is None else db_path
        self.schema_path = (base_dir / "schema.sql") if schema_path is None else Path(schema_path)
        self._init_db()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self) -> None:
        if not self.schema_path.exists():
            raise FileNotFoundError(f"Schema file not found: {self.schema_path}")
        sql_script = self.schema_path.read_text(encoding="utf-8")
        with self._connect() as conn:
            conn.executescript(sql_script)

    @staticmethod
    def validate_date(date_str: str) -> str:
        clean_date = date_str.strip()
        try:
            datetime.strptime(clean_date, "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError("Date must be in YYYY-MM-DD format.") from exc
        return clean_date

    # ==========================================
    # EXERCISE 1: CLIENTS, RECORDS & INVOICES
    # ==========================================
    def register_client(self, client: Client) -> Client:
        fields = [
            client.dni,
            client.first_name,
            client.surname,
            client.address,
            client.postcode,
            client.city,
            client.phone,
        ]
        if any(not field for field in fields):
            raise ValueError("All client fields are required.")

        with self._connect() as conn:
            try:
                conn.execute(
                    """
                    INSERT INTO clients (dni, first_name, surname, address, postcode, city, phone)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        client.dni,
                        client.first_name,
                        client.surname,
                        client.address,
                        client.postcode,
                        client.city,
                        client.phone,
                    ),
                )
            except sqlite3.IntegrityError as exc:
                raise ValueError(f"A client with ID (DNI) {client.dni} is already registered.") from exc
        return client

    def get_client(self, dni: str) -> Optional[Client]:
        clean_dni = dni.strip().upper()
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM clients WHERE dni = ?", (clean_dni,)).fetchone()
            if not row:
                return None
            return Client(
                dni=row["dni"],
                first_name=row["first_name"],
                surname=row["surname"],
                address=row["address"],
                postcode=row["postcode"],
                city=row["city"],
                phone=row["phone"],
            )

    def list_clients(self) -> List[Client]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM clients ORDER BY surname, first_name").fetchall()
            return [
                Client(
                    dni=r["dni"],
                    first_name=r["first_name"],
                    surname=r["surname"],
                    address=r["address"],
                    postcode=r["postcode"],
                    city=r["city"],
                    phone=r["phone"],
                )
                for r in rows
            ]

    def register_maintenance_record(
        self,
        client_dni: str,
        date: str,
        description: str,
        amount: float,
        technician: str,
    ) -> MaintenanceRecord:
        valid_date = self.validate_date(date)
        clean_dni = client_dni.strip().upper()

        if self.get_client(clean_dni) is None:
            raise ValueError(f"No client found with ID (DNI) {clean_dni}.")
        if amount < 0:
            raise ValueError("Maintenance amount cannot be negative.")
        if not description.strip() or not technician.strip():
            raise ValueError("Description and technician name are required.")

        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO maintenance_records (client_dni, date, description, amount, technician, paid, invoice_id)
                VALUES (?, ?, ?, ?, ?, 0, NULL)
                """,
                (clean_dni, valid_date, description.strip(), float(amount), technician.strip()),
            )
            record_id = cursor.lastrowid

        return MaintenanceRecord(
            id=record_id,
            client_dni=clean_dni,
            date=valid_date,
            description=description.strip(),
            amount=float(amount),
            technician=technician.strip(),
            paid=False,
            invoice_id=None,
        )

    def get_record(self, record_id: int) -> Optional[MaintenanceRecord]:
        with self._connect() as conn:
            r = conn.execute("SELECT * FROM maintenance_records WHERE id = ?", (record_id,)).fetchone()
            if not r:
                return None
            return MaintenanceRecord(
                id=r["id"],
                client_dni=r["client_dni"],
                date=r["date"],
                description=r["description"],
                amount=r["amount"],
                technician=r["technician"],
                paid=bool(r["paid"]),
                invoice_id=r["invoice_id"],
            )

    def list_records(self) -> List[MaintenanceRecord]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM maintenance_records ORDER BY date, id").fetchall()
            return [
                MaintenanceRecord(
                    id=r["id"],
                    client_dni=r["client_dni"],
                    date=r["date"],
                    description=r["description"],
                    amount=r["amount"],
                    technician=r["technician"],
                    paid=bool(r["paid"]),
                    invoice_id=r["invoice_id"],
                )
                for r in rows
            ]

    def create_invoice(self, creation_date: str, client_dni: str) -> Invoice:
        valid_date = self.validate_date(creation_date)
        clean_dni = client_dni.strip().upper()

        if self.get_client(clean_dni) is None:
            raise ValueError(f"No client found with ID (DNI) {clean_dni}.")

        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM maintenance_records
                WHERE client_dni = ? AND paid = 0
                ORDER BY date, id
                """,
                (clean_dni,),
            ).fetchall()

            if not rows:
                raise ValueError(f"Client {clean_dni} has no unpaid maintenance records.")

            total = round(sum(float(r["amount"]) for r in rows), 2)

            cursor = conn.execute(
                """
                INSERT INTO invoices (creation_date, client_dni, total)
                VALUES (?, ?, ?)
                """,
                (valid_date, clean_dni, total),
            )
            invoice_id = cursor.lastrowid

            record_ids = [r["id"] for r in rows]
            placeholders = ",".join("?" for _ in record_ids)
            conn.execute(
                f"""
                UPDATE maintenance_records
                SET paid = 1, invoice_id = ?
                WHERE id IN ({placeholders})
                """,
                [invoice_id, *record_ids],
            )

            invoiced_records = [
                MaintenanceRecord(
                    id=r["id"],
                    client_dni=r["client_dni"],
                    date=r["date"],
                    description=r["description"],
                    amount=r["amount"],
                    technician=r["technician"],
                    paid=True,
                    invoice_id=invoice_id,
                )
                for r in rows
            ]

        return Invoice(
            id=invoice_id,
            creation_date=valid_date,
            client_dni=clean_dni,
            total=total,
            records=invoiced_records,
        )

    def list_invoices(self) -> List[Invoice]:
        with self._connect() as conn:
            invoice_rows = conn.execute(
                "SELECT * FROM invoices ORDER BY creation_date, id"
            ).fetchall()

            result: List[Invoice] = []
            for inv_row in invoice_rows:
                record_rows = conn.execute(
                    "SELECT * FROM maintenance_records WHERE invoice_id = ? ORDER BY id",
                    (inv_row["id"],),
                ).fetchall()

                records = [
                    MaintenanceRecord(
                        id=r["id"],
                        client_dni=r["client_dni"],
                        date=r["date"],
                        description=r["description"],
                        amount=r["amount"],
                        technician=r["technician"],
                        paid=bool(r["paid"]),
                        invoice_id=r["invoice_id"],
                    )
                    for r in record_rows
                ]

                result.append(
                    Invoice(
                        id=inv_row["id"],
                        creation_date=inv_row["creation_date"],
                        client_dni=inv_row["client_dni"],
                        total=inv_row["total"],
                        records=records,
                    )
                )
            return result

    # ==========================================
    # EXERCISE 2: COURSES, SUBJECTS & TEACHERS
    # ==========================================
    def _recalculate_course_duration(self, conn: sqlite3.Connection, course_id: int) -> int:
        row = conn.execute(
            "SELECT COALESCE(SUM(hours), 0) AS total_hours FROM subjects WHERE course_id = ?",
            (course_id,),
        ).fetchone()
        total_hours = int(row["total_hours"])
        conn.execute(
            "UPDATE courses SET duration_hours = ? WHERE id = ?",
            (total_hours, course_id),
        )
        return total_hours

    def create_course(
        self,
        name: str,
        price: float,
        max_students: int,
        start_date: str,
        end_date: str,
    ) -> Course:
        if not name.strip():
            raise ValueError("Course name is required.")
        if price < 0:
            raise ValueError("Course price cannot be negative.")
        if max_students <= 0:
            raise ValueError("Maximum number of students must be greater than 0.")

        valid_start = self.validate_date(start_date)
        valid_end = self.validate_date(end_date)
        if valid_end < valid_start:
            raise ValueError("End date cannot be earlier than start date.")

        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO courses (name, duration_hours, price, max_students, start_date, end_date)
                VALUES (?, 0, ?, ?, ?, ?)
                """,
                (name.strip(), float(price), int(max_students), valid_start, valid_end),
            )
            course_id = cursor.lastrowid

        return Course(
            id=course_id,
            name=name.strip(),
            duration_hours=0,
            price=float(price),
            max_students=int(max_students),
            start_date=valid_start,
            end_date=valid_end,
            subjects=[],
            enrolled_clients=[],
        )

    def get_course(self, course_id: int) -> Optional[Course]:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM courses WHERE id = ?", (course_id,)).fetchone()
            if not row:
                return None

            subj_rows = conn.execute(
                "SELECT * FROM subjects WHERE course_id = ? ORDER BY id", (course_id,)
            ).fetchall()
            subjects = [
                Subject(
                    id=s["id"],
                    course_id=s["course_id"],
                    name=s["name"],
                    hours=s["hours"],
                    teacher_id=s["teacher_id"],
                )
                for s in subj_rows
            ]

            client_rows = conn.execute(
                """
                SELECT c.* FROM clients c
                JOIN enrollments e ON c.dni = e.client_dni
                WHERE e.course_id = ?
                ORDER BY c.surname, c.first_name
                """,
                (course_id,),
            ).fetchall()
            enrolled_clients = [
                Client(
                    dni=c["dni"],
                    first_name=c["first_name"],
                    surname=c["surname"],
                    address=c["address"],
                    postcode=c["postcode"],
                    city=c["city"],
                    phone=c["phone"],
                )
                for c in client_rows
            ]

            return Course(
                id=row["id"],
                name=row["name"],
                duration_hours=row["duration_hours"],
                price=row["price"],
                max_students=row["max_students"],
                start_date=row["start_date"],
                end_date=row["end_date"],
                subjects=subjects,
                enrolled_clients=enrolled_clients,
            )

    def update_course(
        self,
        course_id: int,
        name: str,
        price: float,
        max_students: int,
        start_date: str,
        end_date: str,
    ) -> Course:
        existing = self.get_course(course_id)
        if existing is None:
            raise ValueError(f"Course #{course_id} does not exist.")
        if not name.strip():
            raise ValueError("Course name is required.")
        if price < 0:
            raise ValueError("Course price cannot be negative.")
        if max_students <= 0:
            raise ValueError("Maximum number of students must be greater than 0.")
        if max_students < len(existing.enrolled_clients):
            raise ValueError(
                f"Cannot reduce capacity below currently enrolled students ({len(existing.enrolled_clients)})."
            )

        valid_start = self.validate_date(start_date)
        valid_end = self.validate_date(end_date)
        if valid_end < valid_start:
            raise ValueError("End date cannot be earlier than start date.")

        with self._connect() as conn:
            conn.execute(
                """
                UPDATE courses
                SET name = ?, price = ?, max_students = ?, start_date = ?, end_date = ?
                WHERE id = ?
                """,
                (name.strip(), float(price), int(max_students), valid_start, valid_end, course_id),
            )
        updated = self.get_course(course_id)
        assert updated is not None
        return updated

    def delete_course(self, course_id: int) -> None:
        if self.get_course(course_id) is None:
            raise ValueError(f"Course #{course_id} does not exist.")
        with self._connect() as conn:
            conn.execute("DELETE FROM courses WHERE id = ?", (course_id,))

    def list_courses(self) -> List[Course]:
        with self._connect() as conn:
            rows = conn.execute("SELECT id FROM courses ORDER BY start_date, id").fetchall()
        courses: List[Course] = []
        for r in rows:
            course = self.get_course(r["id"])
            if course:
                courses.append(course)
        return courses

    def add_subject_to_course(self, course_id: int, name: str, hours: int) -> Subject:
        if self.get_course(course_id) is None:
            raise ValueError(f"Course #{course_id} does not exist.")
        if not name.strip():
            raise ValueError("Subject name is required.")
        if hours <= 0:
            raise ValueError("Subject hours must be greater than 0.")

        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO subjects (course_id, name, hours, teacher_id)
                VALUES (?, ?, ?, NULL)
                """,
                (course_id, name.strip(), int(hours)),
            )
            subject_id = cursor.lastrowid
            self._recalculate_course_duration(conn, course_id)

        return Subject(
            id=subject_id,
            course_id=course_id,
            name=name.strip(),
            hours=int(hours),
            teacher_id=None,
        )

    def update_subject(self, subject_id: int, name: str, hours: int) -> Subject:
        if not name.strip():
            raise ValueError("Subject name is required.")
        if hours <= 0:
            raise ValueError("Subject hours must be greater than 0.")

        with self._connect() as conn:
            row = conn.execute("SELECT * FROM subjects WHERE id = ?", (subject_id,)).fetchone()
            if not row:
                raise ValueError(f"Subject #{subject_id} does not exist.")
            course_id = row["course_id"]
            conn.execute(
                "UPDATE subjects SET name = ?, hours = ? WHERE id = ?",
                (name.strip(), int(hours), subject_id),
            )
            self._recalculate_course_duration(conn, course_id)
            return Subject(
                id=subject_id,
                course_id=course_id,
                name=name.strip(),
                hours=int(hours),
                teacher_id=row["teacher_id"],
            )

    def delete_subject(self, subject_id: int) -> None:
        with self._connect() as conn:
            row = conn.execute("SELECT course_id FROM subjects WHERE id = ?", (subject_id,)).fetchone()
            if not row:
                raise ValueError(f"Subject #{subject_id} does not exist.")
            course_id = row["course_id"]
            conn.execute("DELETE FROM subjects WHERE id = ?", (subject_id,))
            self._recalculate_course_duration(conn, course_id)

    def create_teacher(
        self,
        first_name: str,
        surname: str,
        address: str,
        phone: str,
        salary: float,
    ) -> Teacher:
        if not all([first_name.strip(), surname.strip(), address.strip(), phone.strip()]):
            raise ValueError("All teacher fields are required.")
        if salary < 0:
            raise ValueError("Teacher salary cannot be negative.")

        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO teachers (first_name, surname, address, phone, salary)
                VALUES (?, ?, ?, ?, ?)
                """,
                (first_name.strip(), surname.strip(), address.strip(), phone.strip(), float(salary)),
            )
            teacher_id = cursor.lastrowid

        return Teacher(
            id=teacher_id,
            first_name=first_name.strip(),
            surname=surname.strip(),
            address=address.strip(),
            phone=phone.strip(),
            salary=float(salary),
        )

    def get_teacher(self, teacher_id: int) -> Optional[Teacher]:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM teachers WHERE id = ?", (teacher_id,)).fetchone()
            if not row:
                return None
            return Teacher(
                id=row["id"],
                first_name=row["first_name"],
                surname=row["surname"],
                address=row["address"],
                phone=row["phone"],
                salary=row["salary"],
            )

    def update_teacher(
        self,
        teacher_id: int,
        first_name: str,
        surname: str,
        address: str,
        phone: str,
        salary: float,
    ) -> Teacher:
        if self.get_teacher(teacher_id) is None:
            raise ValueError(f"Teacher #{teacher_id} does not exist.")
        if not all([first_name.strip(), surname.strip(), address.strip(), phone.strip()]):
            raise ValueError("All teacher fields are required.")
        if salary < 0:
            raise ValueError("Teacher salary cannot be negative.")

        with self._connect() as conn:
            conn.execute(
                """
                UPDATE teachers
                SET first_name = ?, surname = ?, address = ?, phone = ?, salary = ?
                WHERE id = ?
                """,
                (first_name.strip(), surname.strip(), address.strip(), phone.strip(), float(salary), teacher_id),
            )

        return Teacher(
            id=teacher_id,
            first_name=first_name.strip(),
            surname=surname.strip(),
            address=address.strip(),
            phone=phone.strip(),
            salary=float(salary),
        )

    def delete_teacher(self, teacher_id: int) -> None:
        if self.get_teacher(teacher_id) is None:
            raise ValueError(f"Teacher #{teacher_id} does not exist.")
        with self._connect() as conn:
            conn.execute("DELETE FROM teachers WHERE id = ?", (teacher_id,))

    def list_teachers(self) -> List[Teacher]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM teachers ORDER BY surname, first_name").fetchall()
            return [
                Teacher(
                    id=r["id"],
                    first_name=r["first_name"],
                    surname=r["surname"],
                    address=r["address"],
                    phone=r["phone"],
                    salary=r["salary"],
                )
                for r in rows
            ]

    def assign_teacher_to_subject(self, subject_id: int, teacher_id: int) -> Subject:
        if self.get_teacher(teacher_id) is None:
            raise ValueError(f"Teacher #{teacher_id} does not exist.")
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM subjects WHERE id = ?", (subject_id,)).fetchone()
            if not row:
                raise ValueError(f"Subject #{subject_id} does not exist.")
            conn.execute(
                "UPDATE subjects SET teacher_id = ? WHERE id = ?",
                (teacher_id, subject_id),
            )
            return Subject(
                id=row["id"],
                course_id=row["course_id"],
                name=row["name"],
                hours=row["hours"],
                teacher_id=teacher_id,
            )

    def enroll_client_in_course(self, course_id: int, client_dni: str) -> None:
        clean_dni = client_dni.strip().upper()
        if self.get_client(clean_dni) is None:
            raise ValueError(f"No client found with ID (DNI) {clean_dni}.")

        course = self.get_course(course_id)
        if course is None:
            raise ValueError(f"Course #{course_id} does not exist.")

        if any(c.dni == clean_dni for c in course.enrolled_clients):
            raise ValueError(f"Client {clean_dni} is already enrolled in course #{course_id}.")

        if len(course.enrolled_clients) >= course.max_students:
            raise ValueError(
                f"Course #{course_id} has reached its maximum capacity ({course.max_students} students)."
            )

        with self._connect() as conn:
            conn.execute(
                "INSERT INTO enrollments (course_id, client_dni) VALUES (?, ?)",
                (course_id, clean_dni),
            )

    def get_course_enrollments(self, course_id: int) -> List[Client]:
        course = self.get_course(course_id)
        if course is None:
            raise ValueError(f"Course #{course_id} does not exist.")
        return course.enrolled_clients

    # ==========================================
    # EXERCISE 3: AUDITORS, MATERIALS & AUDITS
    # ==========================================
    def _recalculate_auditor_pay(self, conn: sqlite3.Connection, audit_id: int) -> float:
        row = conn.execute(
            """
            SELECT COALESCE(SUM(mr.amount), 0.0) AS total_amount
            FROM maintenance_records mr
            JOIN audit_records ar ON mr.id = ar.record_id
            WHERE ar.audit_id = ?
            """,
            (audit_id,),
        ).fetchone()
        auditor_pay = round(float(row["total_amount"]) * 0.20, 2)
        conn.execute(
            "UPDATE audits SET auditor_pay = ? WHERE id = ?",
            (auditor_pay, audit_id),
        )
        return auditor_pay

    # --- 3.1 Create & List Auditors ---
    def create_auditor(
        self,
        first_name: str,
        surname: str,
        company_cif: str,
        company_name: str,
        company_address: str,
        company_phone: str,
    ) -> Auditor:
        fields = [
            first_name.strip(),
            surname.strip(),
            company_cif.strip(),
            company_name.strip(),
            company_address.strip(),
            company_phone.strip(),
        ]
        if any(not f for f in fields):
            raise ValueError("All auditor and auditing company fields are required.")

        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO auditors (first_name, surname, company_cif, company_name, company_address, company_phone)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    first_name.strip(),
                    surname.strip(),
                    company_cif.strip().upper(),
                    company_name.strip(),
                    company_address.strip(),
                    company_phone.strip(),
                ),
            )
            auditor_id = cursor.lastrowid

        return Auditor(
            id=auditor_id,
            first_name=first_name.strip(),
            surname=surname.strip(),
            company_cif=company_cif.strip().upper(),
            company_name=company_name.strip(),
            company_address=company_address.strip(),
            company_phone=company_phone.strip(),
        )

    def get_auditor(self, auditor_id: int) -> Optional[Auditor]:
        with self._connect() as conn:
            r = conn.execute("SELECT * FROM auditors WHERE id = ?", (auditor_id,)).fetchone()
            if not r:
                return None
            return Auditor(
                id=r["id"],
                first_name=r["first_name"],
                surname=r["surname"],
                company_cif=r["company_cif"],
                company_name=r["company_name"],
                company_address=r["company_address"],
                company_phone=r["company_phone"],
            )

    def list_auditors(self) -> List[Auditor]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM auditors ORDER BY surname, first_name").fetchall()
            return [
                Auditor(
                    id=r["id"],
                    first_name=r["first_name"],
                    surname=r["surname"],
                    company_cif=r["company_cif"],
                    company_name=r["company_name"],
                    company_address=r["company_address"],
                    company_phone=r["company_phone"],
                )
                for r in rows
            ]

    # --- 3.2 Manage Materials ---
    def create_material(self, name: str, purchase_price: float) -> Material:
        if not name.strip():
            raise ValueError("Material name is required.")
        if purchase_price < 0:
            raise ValueError("Purchase price cannot be negative.")

        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO materials (name, purchase_price) VALUES (?, ?)",
                (name.strip(), float(purchase_price)),
            )
            material_id = cursor.lastrowid

        return Material(id=material_id, name=name.strip(), purchase_price=float(purchase_price))

    def get_material(self, material_id: int) -> Optional[Material]:
        with self._connect() as conn:
            r = conn.execute("SELECT * FROM materials WHERE id = ?", (material_id,)).fetchone()
            if not r:
                return None
            return Material(id=r["id"], name=r["name"], purchase_price=r["purchase_price"])

    def update_material(self, material_id: int, name: str, purchase_price: float) -> Material:
        if self.get_material(material_id) is None:
            raise ValueError(f"Material #{material_id} does not exist.")
        if not name.strip():
            raise ValueError("Material name is required.")
        if purchase_price < 0:
            raise ValueError("Purchase price cannot be negative.")

        with self._connect() as conn:
            conn.execute(
                "UPDATE materials SET name = ?, purchase_price = ? WHERE id = ?",
                (name.strip(), float(purchase_price), material_id),
            )
        return Material(id=material_id, name=name.strip(), purchase_price=float(purchase_price))

    def delete_material(self, material_id: int) -> None:
        if self.get_material(material_id) is None:
            raise ValueError(f"Material #{material_id} does not exist.")
        with self._connect() as conn:
            try:
                conn.execute("DELETE FROM materials WHERE id = ?", (material_id,))
            except sqlite3.IntegrityError as exc:
                raise ValueError(
                    f"Material #{material_id} cannot be deleted because it is assigned to an audit."
                ) from exc

    def list_materials(self) -> List[Material]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM materials ORDER BY name, id").fetchall()
            return [Material(id=r["id"], name=r["name"], purchase_price=r["purchase_price"]) for r in rows]

    # --- 3.3 & 3.4 Create, Assign, List, and Finish Audits ---
    def create_audit(self, creation_date: str, auditor_id: int) -> Audit:
        valid_date = self.validate_date(creation_date)
        if self.get_auditor(auditor_id) is None:
            raise ValueError(f"Auditor #{auditor_id} does not exist.")

        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO audits (creation_date, auditor_id, auditor_pay, end_date)
                VALUES (?, ?, 0.0, NULL)
                """,
                (valid_date, auditor_id),
            )
            audit_id = cursor.lastrowid

        return Audit(
            id=audit_id,
            creation_date=valid_date,
            auditor_id=auditor_id,
            auditor_pay=0.0,
            end_date=None,
            records=[],
            materials=[],
        )

    def get_audit(self, audit_id: int) -> Optional[Audit]:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM audits WHERE id = ?", (audit_id,)).fetchone()
            if not row:
                return None

            rec_rows = conn.execute(
                """
                SELECT mr.* FROM maintenance_records mr
                JOIN audit_records ar ON mr.id = ar.record_id
                WHERE ar.audit_id = ?
                ORDER BY mr.id
                """,
                (audit_id,),
            ).fetchall()
            records = [
                MaintenanceRecord(
                    id=r["id"],
                    client_dni=r["client_dni"],
                    date=r["date"],
                    description=r["description"],
                    amount=r["amount"],
                    technician=r["technician"],
                    paid=bool(r["paid"]),
                    invoice_id=r["invoice_id"],
                )
                for r in rec_rows
            ]

            mat_rows = conn.execute(
                """
                SELECT m.* FROM materials m
                JOIN audit_materials am ON m.id = am.material_id
                WHERE am.audit_id = ?
                ORDER BY m.id
                """,
                (audit_id,),
            ).fetchall()
            materials = [
                Material(id=m["id"], name=m["name"], purchase_price=m["purchase_price"])
                for m in mat_rows
            ]

            return Audit(
                id=row["id"],
                creation_date=row["creation_date"],
                auditor_id=row["auditor_id"],
                auditor_pay=row["auditor_pay"],
                end_date=row["end_date"],
                records=records,
                materials=materials,
            )

    def assign_record_to_audit(self, audit_id: int, record_id: int) -> Audit:
        audit = self.get_audit(audit_id)
        if audit is None:
            raise ValueError(f"Audit #{audit_id} does not exist.")
        if audit.is_finished:
            raise ValueError(f"Audit #{audit_id} is already finished; no more records can be assigned.")
        if self.get_record(record_id) is None:
            raise ValueError(f"Maintenance record #{record_id} does not exist.")
        if any(r.id == record_id for r in audit.records):
            raise ValueError(f"Maintenance record #{record_id} is already assigned to Audit #{audit_id}.")

        with self._connect() as conn:
            conn.execute(
                "INSERT INTO audit_records (audit_id, record_id) VALUES (?, ?)",
                (audit_id, record_id),
            )
            self._recalculate_auditor_pay(conn, audit_id)

        updated = self.get_audit(audit_id)
        assert updated is not None
        return updated

    def assign_material_to_audit(self, audit_id: int, material_id: int) -> Audit:
        audit = self.get_audit(audit_id)
        if audit is None:
            raise ValueError(f"Audit #{audit_id} does not exist.")
        if self.get_material(material_id) is None:
            raise ValueError(f"Material #{material_id} does not exist.")
        if any(m.id == material_id for m in audit.materials):
            raise ValueError(f"Material #{material_id} is already assigned to Audit #{audit_id}.")

        with self._connect() as conn:
            conn.execute(
                "INSERT INTO audit_materials (audit_id, material_id) VALUES (?, ?)",
                (audit_id, material_id),
            )

        updated = self.get_audit(audit_id)
        assert updated is not None
        return updated

    def finish_audit(self, audit_id: int, end_date: str) -> Audit:
        valid_end_date = self.validate_date(end_date)
        audit = self.get_audit(audit_id)
        if audit is None:
            raise ValueError(f"Audit #{audit_id} does not exist.")
        if audit.is_finished:
            raise ValueError(f"Audit #{audit_id} is already finished.")
        if valid_end_date <= audit.creation_date:
            raise ValueError("Closing date must be strictly later than the audit creation date.")

        with self._connect() as conn:
            conn.execute(
                "UPDATE audits SET end_date = ? WHERE id = ?",
                (valid_end_date, audit_id),
            )

        updated = self.get_audit(audit_id)
        assert updated is not None
        return updated

    def list_audits(self) -> List[Audit]:
        with self._connect() as conn:
            rows = conn.execute("SELECT id FROM audits ORDER BY creation_date, id").fetchall()
        audits: List[Audit] = []
        for r in rows:
            audit = self.get_audit(r["id"])
            if audit:
                audits.append(audit)
        return audits

    def list_finished_audits(self) -> List[Audit]:
        return [a for a in self.list_audits() if a.is_finished]


# ==========================================
# CONSOLE INTERFACE
# ==========================================
def run_menu() -> None:
    system = SIGEMPSystem()

    while True:
        print("\n==============================================")
        print("   SIGEMP - Pecera S.L. (Exercises 1, 2 & 3)  ")
        print("==============================================")
        print("--- Exercise 1: Maintenance & Invoicing ---")
        print("1.  Register a new client")
        print("2.  List all clients")
        print("3.  Register a new maintenance record")
        print("4.  List all maintenance records")
        print("5.  Create invoice from unpaid records")
        print("6.  List all invoices")
        print("--- Exercise 2: Courses & Training ---")
        print("7.  Manage courses and subjects")
        print("8.  Manage teachers and subject assignments")
        print("9.  Enroll clients in courses & view enrollments")
        print("--- Exercise 3: External Audits ---")
        print("10. Manage auditors (create & list)")
        print("11. Manage audit materials (CRUD)")
        print("12. Manage audits (create, assign, finish & list)")
        print("0.  Exit")
        print("----------------------------------------------")

        option = input("Select an option: ").strip()

        try:
            if option == "1":
                print("\n--- Register New Client ---")
                dni = input("ID Number (DNI): ")
                first_name = input("First Name: ")
                surname = input("Surname: ")
                address = input("Address: ")
                postcode = input("Postcode: ")
                city = input("City: ")
                phone = input("Phone Number: ")

                client = Client(dni, first_name, surname, address, postcode, city, phone)
                system.register_client(client)
                print("Client registered successfully.")

            elif option == "2":
                print("\n--- Client List ---")
                clients = system.list_clients()
                if not clients:
                    print("No clients registered in the system.")
                else:
                    for c in clients:
                        print(f" - {c}")

            elif option == "3":
                print("\n--- New Maintenance Record ---")
                client_dni = input("Client ID (DNI): ")
                date = input("Maintenance Date (YYYY-MM-DD): ")
                description = input("Repair Description: ")
                try:
                    amount = float(input("Amount (€): "))
                except ValueError as exc:
                    raise ValueError("Amount must be a valid number.") from exc
                technician = input("Technician Name: ")

                record = system.register_maintenance_record(
                    client_dni=client_dni,
                    date=date,
                    description=description,
                    amount=amount,
                    technician=technician,
                )
                print(f"Maintenance record #{record.id} created (status: UNPAID).")

            elif option == "4":
                print("\n--- Maintenance Records List ---")
                records = system.list_records()
                if not records:
                    print("No maintenance records found.")
                else:
                    for r in records:
                        print(f" - {r}")

            elif option == "5":
                print("\n--- Create Invoice ---")
                client_dni = input("Client ID (DNI): ")
                creation_date = input("Invoice Creation Date (YYYY-MM-DD): ")

                invoice = system.create_invoice(creation_date, client_dni)
                print(f"Invoice #{invoice.id} generated successfully.")
                print(f"Automatically calculated total: €{invoice.total:.2f}")
                print(f"Settled records: {len(invoice.records)}")

            elif option == "6":
                print("\n--- Invoice List ---")
                invoices = system.list_invoices()
                if not invoices:
                    print("No invoices issued in the system.")
                else:
                    for inv in invoices:
                        print(f" - {inv}")
                        for rec in inv.records:
                            print(f"     * Record #{rec.id} ({rec.date}): {rec.description} -> €{rec.amount:.2f}")

            elif option == "7":
                _menu_courses(system)

            elif option == "8":
                _menu_teachers(system)

            elif option == "9":
                _menu_enrollments(system)

            elif option == "10":
                _menu_auditors(system)

            elif option == "11":
                _menu_materials(system)

            elif option == "12":
                _menu_audits(system)

            elif option == "0":
                print("Exiting SIGEMP. Goodbye!")
                break

            else:
                print("Invalid option. Please try again.")

        except ValueError as e:
            print(f"Error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")


def _menu_courses(system: SIGEMPSystem) -> None:
    print("\n--- Manage Courses & Subjects ---")
    print("1. Create course")
    print("2. Modify course")
    print("3. Delete course")
    print("4. List all courses (with subjects)")
    print("5. Add subject to course")
    print("6. Modify subject")
    print("7. Delete subject")
    sub = input("Select an option: ").strip()

    if sub == "1":
        name = input("Course Name: ")
        price = float(input("Price (€): "))
        max_students = int(input("Maximum Students: "))
        start_date = input("Start Date (YYYY-MM-DD): ")
        end_date = input("End Date (YYYY-MM-DD): ")
        course = system.create_course(name, price, max_students, start_date, end_date)
        print(f"Course #{course.id} created (duration: 0h until subjects are added).")

    elif sub == "2":
        course_id = int(input("Course ID to modify: "))
        name = input("New Course Name: ")
        price = float(input("New Price (€): "))
        max_students = int(input("New Maximum Students: "))
        start_date = input("New Start Date (YYYY-MM-DD): ")
        end_date = input("New End Date (YYYY-MM-DD): ")
        course = system.update_course(course_id, name, price, max_students, start_date, end_date)
        print(f"Course #{course.id} updated.")

    elif sub == "3":
        course_id = int(input("Course ID to delete: "))
        system.delete_course(course_id)
        print(f"Course #{course_id} deleted.")

    elif sub == "4":
        courses = system.list_courses()
        if not courses:
            print("No courses registered.")
        else:
            for c in courses:
                print(f" - {c}")
                for s in c.subjects:
                    print(f"     * {s}")

    elif sub == "5":
        course_id = int(input("Course ID: "))
        name = input("Subject Name: ")
        hours = int(input("Subject Hours: "))
        subj = system.add_subject_to_course(course_id, name, hours)
        updated = system.get_course(course_id)
        print(f"Subject #{subj.id} added. Course duration is now {updated.duration_hours}h.")

    elif sub == "6":
        subject_id = int(input("Subject ID to modify: "))
        name = input("New Subject Name: ")
        hours = int(input("New Subject Hours: "))
        subj = system.update_subject(subject_id, name, hours)
        print(f"Subject #{subj.id} updated.")

    elif sub == "7":
        subject_id = int(input("Subject ID to delete: "))
        system.delete_subject(subject_id)
        print(f"Subject #{subject_id} deleted.")

    else:
        print("Invalid option.")


def _menu_teachers(system: SIGEMPSystem) -> None:
    print("\n--- Manage Teachers ---")
    print("1. Create teacher")
    print("2. Modify teacher")
    print("3. Delete teacher")
    print("4. List all teachers")
    print("5. Assign teacher to a subject")
    sub = input("Select an option: ").strip()

    if sub == "1":
        first_name = input("First Name: ")
        surname = input("Surname: ")
        address = input("Address: ")
        phone = input("Phone: ")
        salary = float(input("Salary (€): "))
        teacher = system.create_teacher(first_name, surname, address, phone, salary)
        print(f"Teacher #{teacher.id} registered.")

    elif sub == "2":
        teacher_id = int(input("Teacher ID to modify: "))
        first_name = input("New First Name: ")
        surname = input("New Surname: ")
        address = input("New Address: ")
        phone = input("New Phone: ")
        salary = float(input("New Salary (€): "))
        teacher = system.update_teacher(teacher_id, first_name, surname, address, phone, salary)
        print(f"Teacher #{teacher.id} updated.")

    elif sub == "3":
        teacher_id = int(input("Teacher ID to delete: "))
        system.delete_teacher(teacher_id)
        print(f"Teacher #{teacher_id} deleted.")

    elif sub == "4":
        teachers = system.list_teachers()
        if not teachers:
            print("No teachers registered.")
        else:
            for t in teachers:
                print(f" - {t}")

    elif sub == "5":
        subject_id = int(input("Subject ID: "))
        teacher_id = int(input("Teacher ID: "))
        subj = system.assign_teacher_to_subject(subject_id, teacher_id)
        print(f"Teacher #{teacher_id} assigned to Subject #{subj.id} ({subj.name}).")

    else:
        print("Invalid option.")


def _menu_enrollments(system: SIGEMPSystem) -> None:
    print("\n--- Course Enrollments ---")
    print("1. Enroll a client in a course")
    print("2. View clients enrolled in each course")
    sub = input("Select an option: ").strip()

    if sub == "1":
        course_id = int(input("Course ID: "))
        client_dni = input("Client ID (DNI): ")
        system.enroll_client_in_course(course_id, client_dni)
        print(f"Client {client_dni.strip().upper()} enrolled in Course #{course_id}.")

    elif sub == "2":
        courses = system.list_courses()
        if not courses:
            print("No courses available.")
        else:
            for c in courses:
                print(f" - {c}")
                if not c.enrolled_clients:
                    print("     * No students enrolled yet.")
                else:
                    for stu in c.enrolled_clients:
                        print(f"     * {stu.dni}: {stu.first_name} {stu.surname} ({stu.phone})")

    else:
        print("Invalid option.")


def _menu_auditors(system: SIGEMPSystem) -> None:
    print("\n--- Manage Auditors ---")
    print("1. Create auditor")
    print("2. List all auditors")
    sub = input("Select an option: ").strip()

    if sub == "1":
        first_name = input("Auditor First Name: ")
        surname = input("Auditor Surname: ")
        company_cif = input("Audit Company CIF: ")
        company_name = input("Audit Company Name: ")
        company_address = input("Audit Company Address: ")
        company_phone = input("Audit Company Phone: ")
        auditor = system.create_auditor(
            first_name, surname, company_cif, company_name, company_address, company_phone
        )
        print(f"Auditor #{auditor.id} registered successfully.")

    elif sub == "2":
        auditors = system.list_auditors()
        if not auditors:
            print("No auditors registered.")
        else:
            for a in auditors:
                print(f" - {a}")

    else:
        print("Invalid option.")


def _menu_materials(system: SIGEMPSystem) -> None:
    print("\n--- Manage Audit Materials ---")
    print("1. Create material")
    print("2. Edit material")
    print("3. Delete material")
    print("4. List all materials")
    sub = input("Select an option: ").strip()

    if sub == "1":
        name = input("Material Name: ")
        purchase_price = float(input("Purchase Price (€): "))
        material = system.create_material(name, purchase_price)
        print(f"Material #{material.id} created.")

    elif sub == "2":
        material_id = int(input("Material ID to edit: "))
        name = input("New Material Name: ")
        purchase_price = float(input("New Purchase Price (€): "))
        material = system.update_material(material_id, name, purchase_price)
        print(f"Material #{material.id} updated.")

    elif sub == "3":
        material_id = int(input("Material ID to delete: "))
        system.delete_material(material_id)
        print(f"Material #{material_id} deleted.")

    elif sub == "4":
        materials = system.list_materials()
        if not materials:
            print("No materials in repository.")
        else:
            for m in materials:
                print(f" - {m}")

    else:
        print("Invalid option.")


def _menu_audits(system: SIGEMPSystem) -> None:
    print("\n--- Manage Audits ---")
    print("1. Create audit")
    print("2. Assign maintenance record to audit")
    print("3. Assign material to audit")
    print("4. Finish audit")
    print("5. List all audits (with auditor pay)")
    print("6. List finished audits (with end date)")
    sub = input("Select an option: ").strip()

    if sub == "1":
        creation_date = input("Creation Date (YYYY-MM-DD): ")
        auditor_id = int(input("Auditor ID: "))
        audit = system.create_audit(creation_date, auditor_id)
        print(f"Audit #{audit.id} created.")

    elif sub == "2":
        audit_id = int(input("Audit ID: "))
        record_id = int(input("Maintenance Record ID: "))
        audit = system.assign_record_to_audit(audit_id, record_id)
        print(
            f"Record #{record_id} assigned to Audit #{audit.id}. "
            f"Updated auditor pay: €{audit.auditor_pay:.2f}"
        )

    elif sub == "3":
        audit_id = int(input("Audit ID: "))
        material_id = int(input("Material ID: "))
        audit = system.assign_material_to_audit(audit_id, material_id)
        print(f"Material #{material_id} assigned to Audit #{audit.id}.")

    elif sub == "4":
        audit_id = int(input("Audit ID to finish: "))
        end_date = input("End Date (YYYY-MM-DD): ")
        audit = system.finish_audit(audit_id, end_date)
        print(f"Audit #{audit.id} finished on {audit.end_date}.")

    elif sub == "5":
        audits = system.list_audits()
        if not audits:
            print("No audits found.")
        else:
            for a in audits:
                print(f" - {a}")
                for r in a.records:
                    print(f"     * Record #{r.id}: {r.description} (€{r.amount:.2f})")
                for m in a.materials:
                    print(f"     * Material #{m.id}: {m.name} (€{m.purchase_price:.2f})")

    elif sub == "6":
        finished = system.list_finished_audits()
        if not finished:
            print("No finished audits found.")
        else:
            for a in finished:
                print(f" - {a}")

    else:
        print("Invalid option.")


if __name__ == "__main__":
    run_menu()