from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# -----------------------------
# Initialize Database
# -----------------------------
def init_db():
    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            dsa_count INTEGER,
            mock_score INTEGER
        )
    """)

    conn.commit()
    conn.close()

init_db()

# -----------------------------
# Helpers
# -----------------------------

def validate_student_data(form):
    name = form.get("name", "").strip()
    email = form.get("email", "").strip()
    dsa_text = form.get("dsa", "").strip()
    mock_text = form.get("mock", "").strip()

    if not name:
        return None, "Student name is required."

    if not email or "@" not in email:
        return None, "A valid email address is required."

    if not dsa_text:
        return None, "DSA problems solved is required."

    if not mock_text:
        return None, "Mock interview score is required."

    try:
        dsa = int(float(dsa_text))
    except ValueError:
        return None, "DSA problems solved must be a whole number."

    try:
        mock = int(float(mock_text))
    except ValueError:
        return None, "Mock interview score must be a whole number."

    if dsa < 0 or dsa > 300:
        return None, "DSA problems solved must be between 0 and 300."

    if mock < 0 or mock > 100:
        return None, "Mock interview score must be between 0 and 100."

    return {
        "name": name,
        "email": email,
        "dsa": dsa,
        "mock": mock,
    }, None


# -----------------------------
# Home Route
# -----------------------------
@app.route("/")
def home():
    return render_template("index.html")


# -----------------------------
# Register Route
# -----------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    form_data = {"name": "", "email": "", "dsa": "", "mock": ""}

    if request.method == "POST":
        form_data = {
            "name": request.form.get("name", "").strip(),
            "email": request.form.get("email", "").strip(),
            "dsa": request.form.get("dsa", "").strip(),
            "mock": request.form.get("mock", "").strip(),
        }

        validated, error = validate_student_data(request.form)

        if validated:
            conn = sqlite3.connect("placement.db")
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO students (name, email, dsa_count, mock_score) VALUES (?, ?, ?, ?)",
                (validated["name"], validated["email"], validated["dsa"], validated["mock"])
            )

            conn.commit()
            conn.close()

            return redirect("/dashboard")

    return render_template("register.html", error=error, form_data=form_data)


# -----------------------------
# Dashboard Route
# -----------------------------
@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()
    conn.close()

    processed_students = []

    for student in students:
        student_id, name, email, dsa, mock = student

        dsa = int(dsa or 0)
        mock = int(mock or 0)

        readiness = (dsa / 300) * 60 + (mock / 100) * 40

        if readiness >= 75:
            status = "Ready"
        elif readiness >= 50:
            status = "Almost Ready"
        else:
            status = "Needs Improvement"

        processed_students.append(
            (student_id, name, email, dsa, mock, round(readiness, 2), status)
        )

    total_students = len(processed_students)
    ready_count = sum(1 for student in processed_students if student[6] == "Ready")
    needs_improvement_count = sum(1 for student in processed_students if student[6] == "Needs Improvement")

    return render_template(
        "dashboard.html",
        students=processed_students,
        total_students=total_students,
        ready_count=ready_count,
        needs_improvement_count=needs_improvement_count,
    )


# -----------------------------
# Delete Route
# -----------------------------
@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students WHERE id = ?", (id,))
    
    conn.commit()
    conn.close()

    return redirect("/dashboard")


# -----------------------------
# Edit Route
# -----------------------------
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students WHERE id = ?", (id,))
    student = cursor.fetchone()

    if student is None:
        conn.close()
        return redirect("/dashboard")

    error = None
    form_data = {
        "name": student[1],
        "email": student[2],
        "dsa": str(student[3]),
        "mock": str(student[4]),
    }

    if request.method == "POST":
        form_data = {
            "name": request.form.get("name", "").strip(),
            "email": request.form.get("email", "").strip(),
            "dsa": request.form.get("dsa", "").strip(),
            "mock": request.form.get("mock", "").strip(),
        }

        validated, error = validate_student_data(request.form)

        if validated:
            cursor.execute("""
                UPDATE students
                SET name = ?, email = ?, dsa_count = ?, mock_score = ?
                WHERE id = ?
            """, (validated["name"], validated["email"], validated["dsa"], validated["mock"], id))

            conn.commit()
            conn.close()

            return redirect("/dashboard")

    conn.close()
    return render_template("edit.html", student=student, error=error, form_data=form_data)


# -----------------------------
# Run App
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)