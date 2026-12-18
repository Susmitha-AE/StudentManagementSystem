
import sqlite3
from database import connect_db


# 1. Add a student
def add_student():
    connection = connect_db()
    cursor = connection.cursor()

    name = input("Enter student name: ")
    roll_no = input("Enter roll number: ")
    department = input("Enter department: ")
    year = int(input("Enter year: "))
    email = input("Enter email: ")

    try:
        cursor.execute("""
        INSERT INTO students (name, roll_no, department, year, email)
        VALUES (?, ?, ?, ?, ?)
        """, (name, roll_no, department, year, email))

        connection.commit()
        print("Student added successfully!")

    except sqlite3.IntegrityError:
        print("Roll number already exists!")

    finally:
        connection.close()


# 2. View all students
def view_students():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    if len(students) == 0:
        print("No student records found.")
    else:
        print("\nSTUDENT RECORDS")
        for student in students:
            print(student)

    connection.close()


# 3. Update student department

# 3. Update student details
def update_student():
    connection = connect_db()
    cursor = connection.cursor()

    roll_no = input("Enter roll number to update: ")

    # Check whether student exists
    cursor.execute(
        "SELECT * FROM students WHERE roll_no = ?",
        (roll_no,)
    )

    student = cursor.fetchone()

    if student is None:
        print("Student not found!")

    else:
        print("\nEnter new details:")

        name = input("Enter new name: ")
        department = input("Enter new department: ")
        year = int(input("Enter new year: "))
        email = input("Enter new email: ")

        cursor.execute("""
        UPDATE students
        SET name = ?, department = ?, year = ?, email = ?
        WHERE roll_no = ?
        """, (name, department, year, email, roll_no))

        connection.commit()
        print("Student details updated successfully!")

    connection.close()


# 4. Delete a student
def delete_student():
    connection = connect_db()
    cursor = connection.cursor()

    roll_no = input("Enter roll number to delete: ")

    cursor.execute("""
    DELETE FROM students
    WHERE roll_no = ?
    """, (roll_no,))

    connection.commit()

    if cursor.rowcount > 0:
        print("Student deleted successfully!")
    else:
        print("Student not found!")

    connection.close()
