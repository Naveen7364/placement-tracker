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
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        dsa = request.form["dsa"]
        mock = request.form["mock"]

        conn = sqlite3.connect("placement.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO students (name, email, dsa_count, mock_score) VALUES (?, ?, ?, ?)",
            (name, email, dsa, mock)
        )

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("register.html")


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

        dsa = int(dsa)
        mock = int(mock)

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

    return render_template("dashboard.html", students=processed_students)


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

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        dsa = request.form["dsa"]
        mock = request.form["mock"]

        cursor.execute("""
            UPDATE students
            SET name = ?, email = ?, dsa_count = ?, mock_score = ?
            WHERE id = ?
        """, (name, email, dsa, mock, id))

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    cursor.execute("SELECT * FROM students WHERE id = ?", (id,))
    student = cursor.fetchone()
    conn.close()

    return render_template("edit.html", student=student)


# -----------------------------
# Run App
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)