import os
import tempfile
import unittest

from app import Client, SIGEMPSystem


class TestSIGEMP(unittest.TestCase):
    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        self.system = SIGEMPSystem(db_path=self.db_path)

        self.client1 = Client(
            dni="12345678A",
            first_name="Laura",
            surname="Gómez Pérez",
            address="Calle Mayor 10",
            postcode="28013",
            city="Madrid",
            phone="600111222",
        )
        self.client2 = Client(
            dni="87654321B",
            first_name="Carlos",
            surname="Ruiz Díaz",
            address="Av. Libertad 45",
            postcode="41001",
            city="Sevilla",
            phone="600333444",
        )
        self.client3 = Client(
            dni="11223344C",
            first_name="Elena",
            surname="Navarro",
            address="Calle Sol 3",
            postcode="46001",
            city="Valencia",
            phone="600777888",
        )

    def tearDown(self):
        os.close(self.db_fd)
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    # --- EXERCISE 1 TESTS ---
    def test_register_and_list_clients(self):
        self.system.register_client(self.client1)
        self.system.register_client(self.client2)

        clients = self.system.list_clients()
        self.assertEqual(len(clients), 2)
        dnis = [c.dni for c in clients]
        self.assertIn("12345678A", dnis)
        self.assertIn("87654321B", dnis)

    def test_register_duplicate_client_fails(self):
        self.system.register_client(self.client1)
        with self.assertRaises(ValueError):
            self.system.register_client(self.client1)

    def test_register_client_empty_field_fails(self):
        base_fields = {
            "dni": "11223344C",
            "first_name": "Ana",
            "surname": "Martín",
            "address": "Calle Sol 5",
            "postcode": "28001",
            "city": "Madrid",
            "phone": "600555666",
        }
        for field in base_fields:
            incomplete_data = base_fields.copy()
            incomplete_data[field] = "   "
            invalid_client = Client(**incomplete_data)
            with self.assertRaises(ValueError, msg=f"Should fail if '{field}' is empty"):
                self.system.register_client(invalid_client)

    def test_register_maintenance_record_starts_unpaid(self):
        self.system.register_client(self.client1)
        record = self.system.register_maintenance_record(
            client_dni="12345678A",
            date="2026-11-20",
            description="Power supply replacement",
            amount=75.50,
            technician="Miguel Ángel",
        )

        self.assertIsNotNone(record.id)
        self.assertFalse(record.paid)
        self.assertIsNone(record.invoice_id)

        records = self.system.list_records()
        self.assertEqual(len(records), 1)
        self.assertFalse(records[0].paid)

    def test_maintenance_record_validations(self):
        with self.assertRaises(ValueError):
            self.system.register_maintenance_record(
                client_dni="00000000Z",
                date="2026-11-20",
                description="Internal cleaning",
                amount=30.0,
                technician="Ana",
            )

        self.system.register_client(self.client1)

        with self.assertRaises(ValueError) as ctx_date:
            self.system.register_maintenance_record(
                client_dni="12345678A",
                date="20/11/2026",
                description="Internal cleaning",
                amount=30.0,
                technician="Ana",
            )
        self.assertEqual(str(ctx_date.exception), "Date must be in YYYY-MM-DD format.")

        with self.assertRaises(ValueError):
            self.system.register_maintenance_record(
                client_dni="12345678A",
                date="2026-11-20",
                description="Motherboard repair",
                amount=-15.0,
                technician="Ana",
            )

    def test_create_invoice_nonexistent_client_fails(self):
        with self.assertRaises(ValueError):
            self.system.create_invoice("2026-11-24", "99999999X")

    def test_create_invoice_calculates_total_and_marks_paid(self):
        self.system.register_client(self.client1)
        self.system.register_client(self.client2)

        self.system.register_maintenance_record("12345678A", "2026-11-10", "OS Format", 45.00, "Pedro")
        self.system.register_maintenance_record("12345678A", "2026-11-15", "RAM Upgrade", 60.25, "Lucía")
        self.system.register_maintenance_record("87654321B", "2026-11-16", "Thermal paste replacement", 25.00, "Pedro")

        invoice = self.system.create_invoice("2026-11-24", "12345678A")

        self.assertEqual(invoice.total, 105.25)
        self.assertEqual(len(invoice.records), 2)

        records = self.system.list_records()
        records_c1 = [r for r in records if r.client_dni == "12345678A"]
        records_c2 = [r for r in records if r.client_dni == "87654321B"]

        self.assertTrue(all(r.paid for r in records_c1))
        self.assertTrue(all(r.invoice_id == invoice.id for r in records_c1))
        self.assertFalse(records_c2[0].paid)

        with self.assertRaises(ValueError):
            self.system.create_invoice("2026-11-25", "12345678A")

        invoices = self.system.list_invoices()
        self.assertEqual(len(invoices), 1)
        self.assertEqual(invoices[0].total, 105.25)

    def test_two_clients_each_with_own_invoice(self):
        self.system.register_client(self.client1)
        self.system.register_client(self.client2)

        self.system.register_maintenance_record("12345678A", "2026-11-10", "SSD Installation", 80.00, "Pedro")
        self.system.register_maintenance_record("12345678A", "2026-11-12", "Network setup", 20.00, "Pedro")
        self.system.register_maintenance_record("87654321B", "2026-11-14", "Screen replacement", 150.50, "Lucía")

        invoice1 = self.system.create_invoice("2026-11-20", "12345678A")
        invoice2 = self.system.create_invoice("2026-11-21", "87654321B")

        self.assertEqual(invoice1.total, 100.00)
        self.assertEqual(len(invoice1.records), 2)
        self.assertEqual(invoice2.total, 150.50)
        self.assertEqual(len(invoice2.records), 1)

        invoices = self.system.list_invoices()
        self.assertEqual(len(invoices), 2)

        records = self.system.list_records()
        self.assertTrue(all(r.paid for r in records))
        for r in records:
            if r.client_dni == "12345678A":
                self.assertEqual(r.invoice_id, invoice1.id)
            else:
                self.assertEqual(r.invoice_id, invoice2.id)

    # --- EXERCISE 2 TESTS ---
    def test_course_and_subject_duration_calculation(self):
        course = self.system.create_course(
            name="System Tuning",
            price=120.0,
            max_students=10,
            start_date="2026-12-01",
            end_date="2026-12-15",
        )
        self.assertEqual(course.duration_hours, 0)

        s1 = self.system.add_subject_to_course(course.id, "OS Installation", 8)
        s2 = self.system.add_subject_to_course(course.id, "Hardware Diagnostics", 12)
        self.assertIsNone(s1.teacher_id)

        fetched = self.system.get_course(course.id)
        self.assertEqual(fetched.duration_hours, 20)
        self.assertEqual(len(fetched.subjects), 2)

        self.system.update_subject(s2.id, "Hardware Diagnostics", 15)
        self.assertEqual(self.system.get_course(course.id).duration_hours, 23)

        self.system.delete_subject(s1.id)
        self.assertEqual(self.system.get_course(course.id).duration_hours, 15)

    def test_course_crud_and_validations(self):
        with self.assertRaises(ValueError):
            self.system.create_course("Bad Dates", 50.0, 5, "2026-12-20", "2026-12-10")

        course = self.system.create_course("Basic PC Care", 60.0, 5, "2026-12-01", "2026-12-05")
        updated = self.system.update_course(course.id, "Advanced PC Care", 90.0, 8, "2026-12-02", "2026-12-06")
        self.assertEqual(updated.name, "Advanced PC Care")
        self.assertEqual(updated.price, 90.0)

        self.system.delete_course(course.id)
        self.assertIsNone(self.system.get_course(course.id))

    def test_teacher_crud_and_subject_assignment(self):
        teacher = self.system.create_teacher("Marta", "Sánchez", "Calle Norte 12", "611222333", 1800.0)
        self.assertEqual(len(self.system.list_teachers()), 1)

        self.system.update_teacher(teacher.id, "Marta", "Sánchez López", "Calle Norte 14", "611222333", 1950.0)
        self.assertEqual(self.system.get_teacher(teacher.id).salary, 1950.0)

        course = self.system.create_course("Networking Basics", 80.0, 6, "2026-12-01", "2026-12-10")
        subject = self.system.add_subject_to_course(course.id, "Router Setup", 6)

        assigned = self.system.assign_teacher_to_subject(subject.id, teacher.id)
        self.assertEqual(assigned.teacher_id, teacher.id)

        self.system.delete_teacher(teacher.id)
        refreshed_course = self.system.get_course(course.id)
        self.assertIsNone(refreshed_course.subjects[0].teacher_id)

    def test_client_enrollment_and_capacity_limit(self):
        self.system.register_client(self.client1)
        self.system.register_client(self.client2)
        self.system.register_client(self.client3)

        course = self.system.create_course("PC Assembly", 100.0, 2, "2026-12-01", "2026-12-10")

        self.system.enroll_client_in_course(course.id, self.client1.dni)
        self.system.enroll_client_in_course(course.id, self.client2.dni)

        with self.assertRaises(ValueError):
            self.system.enroll_client_in_course(course.id, self.client1.dni)

        with self.assertRaises(ValueError):
            self.system.enroll_client_in_course(course.id, self.client3.dni)

        enrolled = self.system.get_course_enrollments(course.id)
        self.assertEqual(len(enrolled), 2)

    # --- EXERCISE 3 TESTS ---
    def test_create_and_list_auditors_with_validation(self):
        auditor = self.system.create_auditor(
            first_name="Javier",
            surname="Mendoza",
            company_cif="B12345678",
            company_name="TechAudit S.L.",
            company_address="Paseo Castellana 50",
            company_phone="910123456",
        )
        self.assertIsNotNone(auditor.id)
        auditors = self.system.list_auditors()
        self.assertEqual(len(auditors), 1)
        self.assertEqual(auditors[0].company_cif, "B12345678")

        # Empty required field must fail
        with self.assertRaises(ValueError):
            self.system.create_auditor("Javier", "", "B12345678", "TechAudit S.L.", "Paseo 50", "910123456")

    def test_manage_materials_crud_and_validations(self):
        # Negative price or empty name must fail
        with self.assertRaises(ValueError):
            self.system.create_material("Soldering Iron", -10.0)
        with self.assertRaises(ValueError):
            self.system.create_material("   ", 25.0)

        m1 = self.system.create_material("Soldering Iron", 35.50)
        m2 = self.system.create_material("Voltage Reader", 49.90)
        self.assertEqual(len(self.system.list_materials()), 2)

        updated = self.system.update_material(m1.id, "Digital Soldering Station", 55.00)
        self.assertEqual(updated.name, "Digital Soldering Station")
        self.assertEqual(updated.purchase_price, 55.00)

        with self.assertRaises(ValueError):
            self.system.update_material(m1.id, "Digital Soldering Station", -5.0)

        self.system.delete_material(m2.id)
        self.assertEqual(len(self.system.list_materials()), 1)

    def test_create_audit_assign_records_and_materials_and_pay_calculation(self):
        self.system.register_client(self.client1)
        r1 = self.system.register_maintenance_record("12345678A", "2026-11-10", "GPU Repair", 100.00, "Pedro")
        r2 = self.system.register_maintenance_record("12345678A", "2026-11-12", "PSU Swap", 50.00, "Lucía")

        auditor = self.system.create_auditor(
            "Sofía", "Alonso", "A87654321", "VerifyPC S.A.", "Gran Vía 20", "911222333"
        )
        mat = self.system.create_material("Multimeter", 40.00)

        # Non-existent auditor or invalid date must fail
        with self.assertRaises(ValueError):
            self.system.create_audit("2026-11-20", 999)
        with self.assertRaises(ValueError):
            self.system.create_audit("20-11-2026", auditor.id)

        audit = self.system.create_audit("2026-11-20", auditor.id)
        self.assertEqual(audit.auditor_pay, 0.0)

        # Assign non-existent record must fail
        with self.assertRaises(ValueError):
            self.system.assign_record_to_audit(audit.id, 999)

        # Assign records -> auditor pay is 20% of sum (100 + 50) = 30.0
        self.system.assign_record_to_audit(audit.id, r1.id)
        audit = self.system.assign_record_to_audit(audit.id, r2.id)
        self.assertEqual(audit.auditor_pay, 30.00)
        self.assertEqual(len(audit.records), 2)

        # Adding same record twice to same audit must fail
        with self.assertRaises(ValueError):
            self.system.assign_record_to_audit(audit.id, r1.id)

        # Assign optional material
        audit = self.system.assign_material_to_audit(audit.id, mat.id)
        self.assertEqual(len(audit.materials), 1)

        all_audits = self.system.list_audits()
        self.assertEqual(len(all_audits), 1)
        self.assertEqual(all_audits[0].auditor_pay, 30.00)

    def test_finish_audit_rules_and_listing(self):
        self.system.register_client(self.client1)
        r1 = self.system.register_maintenance_record("12345678A", "2026-11-10", "Disk Clone", 80.00, "Pedro")
        r2 = self.system.register_maintenance_record("12345678A", "2026-11-11", "BIOS Flash", 40.00, "Pedro")

        auditor = self.system.create_auditor(
            "David", "Reyes", "B99887766", "AuditPro", "Calle Alcalá 100", "915556677"
        )
        audit = self.system.create_audit("2026-11-20", auditor.id)
        self.system.assign_record_to_audit(audit.id, r1.id)

        # End date earlier or equal to creation date must fail
        with self.assertRaises(ValueError):
            self.system.finish_audit(audit.id, "2026-11-19")
        with self.assertRaises(ValueError):
            self.system.finish_audit(audit.id, "2026-11-20")
        with self.assertRaises(ValueError):
            self.system.finish_audit(audit.id, "2026/11/25")

        # Valid finish
        finished_audit = self.system.finish_audit(audit.id, "2026-11-25")
        self.assertTrue(finished_audit.is_finished)
        self.assertEqual(finished_audit.end_date, "2026-11-25")

        # Finishing an already finished audit must fail
        with self.assertRaises(ValueError):
            self.system.finish_audit(audit.id, "2026-11-26")

        # Assigning more records after finishing must fail
        with self.assertRaises(ValueError):
            self.system.assign_record_to_audit(audit.id, r2.id)

        finished_list = self.system.list_finished_audits()
        self.assertEqual(len(finished_list), 1)
        self.assertEqual(finished_list[0].end_date, "2026-11-25")


if __name__ == "__main__":
    unittest.main()