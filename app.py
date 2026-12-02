import sqlite3
import streamlit as st
import pandas as pd

# ---------------- DATABASE ----------------

def connect_db():
    return sqlite3.connect("students.db")

def create_table():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            roll_no TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            course TEXT NOT NULL,
            semester TEXT NOT NULL,
            email TEXT
        )
    """)
    conn.commit()
    conn.close()

def add_student(roll_no, name, course, semester, email):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO students VALUES (?, ?, ?, ?, ?)",
        (roll_no, name, course, semester, email)
    )
    conn.commit()
    conn.close()

def get_students():
    conn = connect_db()
    df = pd.read_sql_query("SELECT * FROM students ORDER BY roll_no", conn)
    conn.close()
    return df

def update_student(old_roll_no, name, course, semester, email):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE students
        SET name = ?, course = ?, semester = ?, email = ?
        WHERE roll_no = ?
    """, (name, course, semester, email, old_roll_no))
    conn.commit()
    conn.close()

def delete_student(roll_no):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE roll_no = ?", (roll_no,))
    conn.commit()
    conn.close()

# Create database table when the app starts
create_table()

# ---------------- PAGE DESIGN ----------------

st.set_page_config(
    page_title="Student Management System",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Student Management System")
st.write("Manage student records easily using Python.")

st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Select a page",
    ["Dashboard", "Add Student", "View Students", "Update Student", "Delete Student"]
)

students = get_students()

# ---------------- DASHBOARD ----------------

if page == "Dashboard":
    st.header("Dashboard")
    total_students = len(students)

    col1, col2 = st.columns(2)
    col1.metric("Total Students", total_students)

    if total_students > 0:
        total_courses = students["course"].nunique()
    else:
        total_courses = 0

    col2.metric("Different Courses", total_courses)

    st.subheader("Recent Student Records")
    if students.empty:
        st.info("No student records yet. Use Add Student to create one.")
    else:
        st.dataframe(students.tail(5), use_container_width=True, hide_index=True)

# ---------------- ADD STUDENT ----------------

elif page == "Add Student":
    st.header("Add New Student")

    with st.form("add_student_form"):
        roll_no = st.text_input("Roll Number")
        name = st.text_input("Student Name")
        course = st.selectbox("Course", ["BCA", "BBA", "B.Com", "BA", "B.Sc", "Other"])
        semester = st.selectbox(
            "Semester",
            ["1st", "2nd", "3rd", "4th", "5th", "6th", "Other"]
        )
        email = st.text_input("Email Address")

        submitted = st.form_submit_button("Add Student")

        if submitted:
            if not roll_no.strip() or not name.strip():
                st.error("Please enter both Roll Number and Student Name.")
            else:
                try:
                    add_student(
                        roll_no.strip(),
                        name.strip(),
                        course,
                        semester,
                        email.strip()
                    )
                    st.success("Student added successfully!")
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error("This roll number already exists. Please use another one.")

# ---------------- VIEW STUDENTS ----------------

elif page == "View Students":
    st.header("All Student Records")

    search = st.text_input("Search by roll number, name or course")

    if search:
        filtered = students[
            students.astype(str).apply(
                lambda column: column.str.contains(search, case=False, na=False)
            ).any(axis=1)
        ]
    else:
        filtered = students

    st.write("Number of records:", len(filtered))

    if filtered.empty:
        st.info("No matching student records found.")
    else:
        st.dataframe(filtered, use_container_width=True, hide_index=True)

# ---------------- UPDATE STUDENT ----------------

elif page == "Update Student":
    st.header("Update Student Details")

    if students.empty:
        st.info("There are no student records to update.")
    else:
        selected_roll = st.selectbox("Select Roll Number", students["roll_no"].tolist())
        student = students[students["roll_no"] == selected_roll].iloc[0]

        with st.form("update_student_form"):
            name = st.text_input("Student Name", value=student["name"])
            course_options = ["BCA", "BBA", "B.Com", "BA", "B.Sc", "Other"]
            semester_options = ["1st", "2nd", "3rd", "4th", "5th", "6th", "Other"]

            course_index = course_options.index(student["course"]) if student["course"] in course_options else 0
            semester_index = semester_options.index(student["semester"]) if student["semester"] in semester_options else 0

            course = st.selectbox("Course", course_options, index=course_index)
            semester = st.selectbox("Semester", semester_options, index=semester_index)
            email = st.text_input("Email Address", value=student["email"] or "")

            submitted = st.form_submit_button("Save Changes")

            if submitted:
                if not name.strip():
                    st.error("Student name cannot be empty.")
                else:
                    update_student(selected_roll, name.strip(), course, semester, email.strip())
                    st.success("Student details updated successfully!")
                    st.rerun()

# ---------------- DELETE STUDENT ----------------

elif page == "Delete Student":
    st.header("Delete Student Record")

    if students.empty:
        st.info("There are no student records to delete.")
    else:
        selected_roll = st.selectbox("Select Roll Number to Delete", students["roll_no"].tolist())
        student = students[students["roll_no"] == selected_roll].iloc[0]

        st.write("**Student Name:**", student["name"])
        st.write("**Course:**", student["course"])
        st.warning("Deleting a record cannot be undone.")

        if st.button("Delete Student", type="primary"):
            delete_student(selected_roll)
            st.success("Student record deleted successfully!")
            st.rerun()

st.sidebar.markdown("---")
st.sidebar.caption("Created with Python, Streamlit and SQLite")
