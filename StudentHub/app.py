from flask import Flask, render_template, request, redirect, url_for, flash
from database import init_db, get_db
from datetime import date

app = Flask(__name__)
app.secret_key = "studenthub-local-development-key"

@app.context_processor
def inject_globals():
    return {"today": date.today().isoformat()}

@app.route("/")
def dashboard():
    db = get_db()
    total = db.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    present = db.execute("SELECT COUNT(*) FROM attendance WHERE status='Present' AND date=?", (date.today().isoformat(),)).fetchone()[0]
    absent = db.execute("SELECT COUNT(*) FROM attendance WHERE status='Absent' AND date=?", (date.today().isoformat(),)).fetchone()[0]
    avg = db.execute("SELECT ROUND(AVG(score),1) FROM grades").fetchone()[0] or 0
    recent = db.execute("SELECT * FROM students ORDER BY id DESC LIMIT 5").fetchall()
    return render_template("dashboard.html", total=total, present=present, absent=absent, avg=avg, recent=recent)

@app.route("/students")
def students():
    q = request.args.get("q", "").strip()
    db = get_db()
    rows = db.execute("""SELECT * FROM students
        WHERE name LIKE ? OR email LIKE ? OR department LIKE ?
        ORDER BY name""", (f"%{q}%", f"%{q}%", f"%{q}%")).fetchall()
    return render_template("students.html", students=rows, q=q)

@app.route("/students/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        department = request.form.get("department", "").strip()
        semester = request.form.get("semester", "").strip()
        phone = request.form.get("phone", "").strip()
        if not name or not email:
            flash("Name and email are required.", "error")
            return render_template("student_form.html", student=request.form, heading="Add Student")
        db = get_db()
        try:
            db.execute("INSERT INTO students(name,email,department,semester,phone) VALUES(?,?,?,?,?)",
                       (name,email,department,semester,phone))
            db.commit()
            flash("Student added successfully.", "success")
            return redirect(url_for("students"))
        except Exception:
            flash("That email may already be registered. Please check and try again.", "error")
    return render_template("student_form.html", student={}, heading="Add Student")

@app.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
def edit_student(student_id):
    db = get_db()
    student = db.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
    if student is None:
        flash("Student not found.", "error")
        return redirect(url_for("students"))
    if request.method == "POST":
        data = [request.form.get(k, "").strip() for k in ("name","email","department","semester","phone")]
        if not data[0] or not data[1]:
            flash("Name and email are required.", "error")
        else:
            try:
                db.execute("UPDATE students SET name=?,email=?,department=?,semester=?,phone=? WHERE id=?",
                           (*data, student_id))
                db.commit()
                flash("Student updated successfully.", "success")
                return redirect(url_for("students"))
            except Exception:
                flash("Could not update student. Check that the email is unique.", "error")
        student = dict(id=student_id, name=data[0], email=data[1], department=data[2], semester=data[3], phone=data[4])
    return render_template("student_form.html", student=student, heading="Edit Student")

@app.route("/students/<int:student_id>/delete", methods=["POST"])
def delete_student(student_id):
    db = get_db()
    db.execute("DELETE FROM students WHERE id=?", (student_id,))
    db.commit()
    flash("Student deleted.", "success")
    return redirect(url_for("students"))

@app.route("/attendance", methods=["GET", "POST"])
def attendance():
    db = get_db()
    selected_date = request.values.get("date", date.today().isoformat())
    if request.method == "POST":
        for student in db.execute("SELECT id FROM students").fetchall():
            status = request.form.get(f"status_{student['id']}", "Absent")
            db.execute("""INSERT INTO attendance(student_id,date,status) VALUES(?,?,?)
                ON CONFLICT(student_id,date) DO UPDATE SET status=excluded.status""",
                (student["id"], selected_date, status))
        db.commit()
        flash("Attendance saved.", "success")
        return redirect(url_for("attendance", date=selected_date))
    rows = db.execute("""SELECT s.id,s.name,s.department,a.status FROM students s
        LEFT JOIN attendance a ON a.student_id=s.id AND a.date=? ORDER BY s.name""",
        (selected_date,)).fetchall()
    return render_template("attendance.html", rows=rows, selected_date=selected_date)

@app.route("/grades", methods=["GET", "POST"])
def grades():
    db = get_db()
    if request.method == "POST":
        try:
            sid = int(request.form["student_id"])
            course = request.form["course"].strip()
            score = float(request.form["score"])
            if not course or not 0 <= score <= 100:
                raise ValueError
            db.execute("INSERT INTO grades(student_id,course,score) VALUES(?,?,?)", (sid,course,score))
            db.commit()
            flash("Grade added.", "success")
        except (ValueError, KeyError):
            flash("Enter a valid student, course, and score from 0 to 100.", "error")
        return redirect(url_for("grades"))
    students = db.execute("SELECT id,name FROM students ORDER BY name").fetchall()
    records = db.execute("""SELECT g.*,s.name FROM grades g JOIN students s ON s.id=g.student_id
        ORDER BY g.id DESC""").fetchall()
    return render_template("grades.html", students=students, records=records)

@app.route("/grades/<int:grade_id>/delete", methods=["POST"])
def delete_grade(grade_id):
    db = get_db()
    db.execute("DELETE FROM grades WHERE id=?", (grade_id,))
    db.commit()
    flash("Grade record deleted.", "success")
    return redirect(url_for("grades"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
