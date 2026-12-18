import sqlite3
from flask import Flask, jsonify, request, render_template
from database import create_table, connect_db
from validation import validate_student
app = Flask(__name__)
create_table()
@app.route("/")
def home():
    return render_template("index.html")
@app.route("/api/students", methods=["GET"])
def get_students():
    connection = connect_db()
    cursor = connection.cursor()
    search = request.args.get("search", "")
    cursor.execute(
        "SELECT * FROM students WHERE name LIKE ? OR roll_no LIKE ? ORDER BY id DESC",
        (f"%{search}%", f"%{search}%")
    )

    students = cursor.fetchall()
    connection.close()

    student_list = []

    for student in students:
        student_list.append({
            "id": student[0],
            "name": student[1],
            "roll_no": student[2],
            "department": student[3],
            "year": student[4],
            "email": student[5]
        })

    return jsonify(student_list)


@app.route("/api/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
    student = cursor.fetchone()
    connection.close()

    if student is None:
        return jsonify({"message": "Student not found"}), 404

    return jsonify({
        "id": student[0],
        "name": student[1],
        "roll_no": student[2],
        "department": student[3],
        "year": student[4],
        "email": student[5]
    })


@app.route("/api/students", methods=["POST"])
def add_student():
    data = request.get_json(silent=True)

    error = validate_student(
        data,
        ["name", "roll_no", "department", "year", "email"]
    )

    if error:
        return jsonify({"message": error}), 400

    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
        INSERT INTO students (name, roll_no, department, year, email)
        VALUES (?, ?, ?, ?, ?)
        """, (
            data["name"].strip(),
            data["roll_no"].strip(),
            data["department"].strip(),
            data["year"],
            data["email"].strip()
        ))

        connection.commit()
        return jsonify({"message": "Student added successfully"}), 201

    except sqlite3.IntegrityError:
        return jsonify({"message": "Roll number already exists"}), 409

    finally:
        connection.close()


@app.route("/api/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    data = request.get_json(silent=True)

    error = validate_student(
        data,
        ["name", "department", "year", "email"]
    )

    if error:
        return jsonify({"message": error}), 400

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT id FROM students WHERE id = ?", (student_id,))

    if cursor.fetchone() is None:
        connection.close()
        return jsonify({"message": "Student not found"}), 404

    cursor.execute("""
    UPDATE students
    SET name = ?, department = ?, year = ?, email = ?
    WHERE id = ?
    """, (
        data["name"].strip(),
        data["department"].strip(),
        data["year"],
        data["email"].strip(),
        student_id
    ))

    connection.commit()
    connection.close()

    return jsonify({"message": "Student updated successfully"})


@app.route("/api/students/<int:student_id>", methods=["PATCH"])
def patch_student(student_id):
    data = request.get_json(silent=True)

    allowed_fields = ["name", "department", "year", "email"]

    if not isinstance(data, dict) or not data:
        return jsonify({"message": "No data provided"}), 400

    if any(field not in allowed_fields for field in data):
        return jsonify({"message": "Invalid field"}), 400

    error = validate_student(data, [])

    if error:
        return jsonify({"message": error}), 400

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT id FROM students WHERE id = ?", (student_id,))

    if cursor.fetchone() is None:
        connection.close()
        return jsonify({"message": "Student not found"}), 404

    fields = list(data.keys())
    values = list(data.values())

    query = ", ".join([field + " = ?" for field in fields])

    cursor.execute(
        f"UPDATE students SET {query} WHERE id = ?",
        values + [student_id]
    )

    connection.commit()
    connection.close()

    return jsonify({"message": "Student updated successfully"})


@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
    connection.commit()

    if cursor.rowcount == 0:
        connection.close()
        return jsonify({"message": "Student not found"}), 404

    connection.close()
    return jsonify({"message": "Student deleted successfully"})


if __name__ == "__main__":
    app.run(debug=True)
