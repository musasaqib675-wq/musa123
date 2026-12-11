import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("studenthub.db")

def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def init_db():
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            department TEXT,
            semester TEXT,
            phone TEXT
        );
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Present','Absent','Late')),
            UNIQUE(student_id, date),
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS grades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course TEXT NOT NULL,
            score REAL NOT NULL CHECK(score >= 0 AND score <= 100),
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        );
    """)
    # Add 20 fictional demo students with randomized profile, attendance, and grades.
    # Demo data is inserted only when the database is empty.
    student_count = db.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    if student_count == 0:
        import random
        from datetime import date, timedelta

        names = [
            "Ali Ahmed", "Ayesha Khan", "Usman Malik", "Fatima Noor", "Hamza Tariq",
            "Zainab Iqbal", "Hassan Raza", "Maham Ali", "Bilal Hussain", "Hira Shah",
            "Ahmed Saeed", "Maryam Aslam", "Daniyal Akram", "Iqra Javed", "Saad Qureshi",
            "Laiba Nadeem", "Omar Farooq", "Anaya Sheikh", "Rehan Abbas", "Noor Fatima",
        ]
        departments = ["Software Engineering", "Computer Science", "Information Technology", "Data Science"]
        semesters = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th"]
        students = []
        for i, name in enumerate(names, start=1):
            email_name = name.lower().replace(" ", ".")
            email = f"{email_name}{random.randint(10, 999)}@example.com"
            phone = f"03{random.choice(['00','01','02','03','05','06','07','08','09'])}-{random.randint(1000000, 9999999)}"
            students.append((name, email, random.choice(departments), random.choice(semesters), phone))

        db.executemany(
            "INSERT INTO students(name,email,department,semester,phone) VALUES(?,?,?,?,?)",
            students,
        )

        student_ids = [row[0] for row in db.execute("SELECT id FROM students ORDER BY id DESC LIMIT 20").fetchall()]
        today = date.today()
        attendance_rows = []
        for student_id in student_ids:
            for days_ago in range(7):
                attendance_date = (today - timedelta(days=days_ago)).isoformat()
                attendance_rows.append((student_id, attendance_date, random.choices(
                    ["Present", "Absent", "Late"], weights=[75, 15, 10], k=1
                )[0]))
        db.executemany(
            "INSERT OR IGNORE INTO attendance(student_id,date,status) VALUES(?,?,?)",
            attendance_rows,
        )

        courses = ["Programming Fundamentals", "Database Systems", "Data Structures", "Software Engineering", "Web Development"]
        grade_rows = []
        for student_id in student_ids:
            for course in random.sample(courses, k=random.randint(3, 5)):
                grade_rows.append((student_id, course, round(random.uniform(45, 99), 1)))
        db.executemany(
            "INSERT INTO grades(student_id,course,score) VALUES(?,?,?)",
            grade_rows,
        )

    db.commit()
    db.close()
