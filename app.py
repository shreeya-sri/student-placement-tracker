from flask import Flask, jsonify, render_template, request
import psycopg2
app = Flask(__name__)

def get_db_connection():
    conn = psycopg2.connect(
        host="localhost",
        database="student_placement_tracker",
        user="postgres",
        password="Bala@2007",
        port="5432"
    )
    return conn

@app.route("/")
def home():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM STUDENT LIMIT 1;")
    row = cursor.fetchone()
    student = {
        "user_id": row[0],
        "name": row[1],
        "email": row[2],
        "dob": row[3].isoformat(),
        "college": row[4],
        "branch": row[5],
        "year": row[6],
        "cgpa": float(row[7])
    }
    cursor.execute(
        "SELECT project_id, name, description, technologies, status, github_link "
        "FROM PROJECT WHERE student_id = %s;",
        (student["user_id"],)
    )
    project_rows = cursor.fetchall()
    projects = []
    for project in project_rows:
        projects.append({
            "project_id": project[0],
            "name": project[1],
            "description": project[2],
            "technologies": project[3],
            "status": project[4],
            "github_link": project[5]
        })
    cursor.close()
    conn.close()
    return render_template(
        "index.html",
        student=student,
        projects=projects
    )

@app.route("/test-db")
def test_db():
    try:
        conn = get_db_connection()
        conn.close()
        return "Database connection successful!"
    except Exception as e:
        return f"Database connection failed: {e}"

@app.route("/students")
def students():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM STUDENT;")
    rows = cursor.fetchall()
    students = []
    for row in rows:
        student = {
            "user_id": row[0],
            "name": row[1],
            "email": row[2],
            "dob": row[3].isoformat(),
            "college": row[4],
            "branch": row[5],
            "year": row[6],
            "cgpa": float(row[7])
        }
        students.append(student)
    cursor.close()
    conn.close()
    return jsonify(students)

@app.route("/profile/<int:user_id>")
def profile(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM STUDENT WHERE student_id = %s;",
        (user_id,)
    )
    row = cursor.fetchone()
    print("ROW:", row)
    cursor.close()
    conn.close()
    if row is None:
        return "Student not found", 404
    student = {
        "user_id": row[0],
        "name": row[1],
        "email": row[2],
        "dob": row[3].isoformat(),
        "college": row[4],
        "branch": row[5],
        "year": row[6],
        "cgpa": float(row[7])
    }
    return render_template(
        "profile.html",
        student=student
    )

@app.route("/project/<int:project_id>")
def project(project_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT project_id, name, description, technologies, status, github_link "
        "FROM PROJECT WHERE project_id = %s;",
        (project_id,)
    )

    row = cursor.fetchone()

    cursor.close()
    conn.close()

    if row is None:
        return "Project not found", 404

    project = {
        "project_id": row[0],
        "name": row[1],
        "description": row[2],
        "technologies": row[3],
        "status": row[4],
        "github_link": row[5]
    }

    return render_template(
        "project.html",
        project=project
    )

@app.route("/add-project", methods=["GET", "POST"])
def add_project():

    if request.method == "POST":

        name = request.form["name"]
        description = request.form["description"]
        technologies = request.form["technologies"]
        status = request.form["status"]
        github_link = request.form["github_link"]

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO PROJECT
            (student_id, name, description, technologies, status, github_link)
            VALUES (%s, %s, %s, %s, %s, %s);
            """,
            (
                1,
                name,
                description,
                technologies,
                status,
                github_link
            )
        )

        conn.commit()

        cursor.close()
        conn.close()

        return "Project added successfully!"

    return render_template("add_project.html")

if __name__ == "__main__":
    app.run(debug=True)