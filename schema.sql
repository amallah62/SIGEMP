PRAGMA foreign_keys = ON;

-- ==========================
-- EXERCISE 1 TABLES
-- ==========================
CREATE TABLE IF NOT EXISTS clients (
    dni TEXT PRIMARY KEY,
    first_name TEXT NOT NULL,
    surname TEXT NOT NULL,
    address TEXT NOT NULL,
    postcode TEXT NOT NULL,
    city TEXT NOT NULL,
    phone TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    creation_date TEXT NOT NULL,
    client_dni TEXT NOT NULL,
    total REAL NOT NULL,
    FOREIGN KEY (client_dni) REFERENCES clients(dni)
);

CREATE TABLE IF NOT EXISTS maintenance_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_dni TEXT NOT NULL,
    date TEXT NOT NULL,
    description TEXT NOT NULL,
    amount REAL NOT NULL CHECK (amount >= 0),
    technician TEXT NOT NULL,
    paid INTEGER NOT NULL DEFAULT 0 CHECK (paid IN (0, 1)),
    invoice_id INTEGER NULL,
    FOREIGN KEY (client_dni) REFERENCES clients(dni),
    FOREIGN KEY (invoice_id) REFERENCES invoices(id)
);

-- ==========================
-- EXERCISE 2 TABLES
-- ==========================
CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    duration_hours INTEGER NOT NULL DEFAULT 0 CHECK (duration_hours >= 0),
    price REAL NOT NULL CHECK (price >= 0),
    max_students INTEGER NOT NULL CHECK (max_students > 0),
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS teachers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    surname TEXT NOT NULL,
    address TEXT NOT NULL,
    phone TEXT NOT NULL,
    salary REAL NOT NULL CHECK (salary >= 0)
);

CREATE TABLE IF NOT EXISTS subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    hours INTEGER NOT NULL CHECK (hours > 0),
    teacher_id INTEGER NULL,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    FOREIGN KEY (teacher_id) REFERENCES teachers(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS enrollments (
    course_id INTEGER NOT NULL,
    client_dni TEXT NOT NULL,
    PRIMARY KEY (course_id, client_dni),
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    FOREIGN KEY (client_dni) REFERENCES clients(dni) ON DELETE CASCADE
);

-- ==========================
-- EXERCISE 3 TABLES
-- ==========================
CREATE TABLE IF NOT EXISTS auditors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    surname TEXT NOT NULL,
    company_cif TEXT NOT NULL,
    company_name TEXT NOT NULL,
    company_address TEXT NOT NULL,
    company_phone TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS materials (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    purchase_price REAL NOT NULL CHECK (purchase_price >= 0)
);

CREATE TABLE IF NOT EXISTS audits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    creation_date TEXT NOT NULL,
    auditor_id INTEGER NOT NULL,
    auditor_pay REAL NOT NULL DEFAULT 0 CHECK (auditor_pay >= 0),
    end_date TEXT NULL,
    FOREIGN KEY (auditor_id) REFERENCES auditors(id)
);

CREATE TABLE IF NOT EXISTS audit_records (
    audit_id INTEGER NOT NULL,
    record_id INTEGER NOT NULL,
    PRIMARY KEY (audit_id, record_id),
    FOREIGN KEY (audit_id) REFERENCES audits(id) ON DELETE CASCADE,
    FOREIGN KEY (record_id) REFERENCES maintenance_records(id)
);

CREATE TABLE IF NOT EXISTS audit_materials (
    audit_id INTEGER NOT NULL,
    material_id INTEGER NOT NULL,
    PRIMARY KEY (audit_id, material_id),
    FOREIGN KEY (audit_id) REFERENCES audits(id) ON DELETE CASCADE,
    FOREIGN KEY (material_id) REFERENCES materials(id)
);