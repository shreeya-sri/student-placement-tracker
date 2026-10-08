from flask import Flask, jsonify, render_template, request, redirect
import psycopg2
from dotenv import load_dotenv
import os
load_dotenv()
app = Flask(__name__)

def get_db_connection():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT")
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
        """
        SELECT *
        FROM STUDENT
        WHERE student_id = %s;
        """,
        (user_id,)
    )

    row = cursor.fetchone()

    if row is None:
        cursor.close()
        conn.close()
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

    cursor.execute(
        """
        SELECT SKILL.name, USER_SKILL.proficiency
        FROM USER_SKILL
        JOIN SKILL
        ON USER_SKILL.skill_id = SKILL.skill_id
        WHERE USER_SKILL.student_id = %s;
        """,
        (user_id,)
    )

    skill_rows = cursor.fetchall()

    skills = []

    for skill in skill_rows:
        skills.append({
            "name": skill[0],
            "proficiency": skill[1]
        })

    cursor.close()
    conn.close()

    return render_template(
        "profile.html",
        student=student,
        skills=skills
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

        return redirect("/")

    return render_template("add_project.html")

@app.route("/edit-project/<int:project_id>", methods=["GET", "POST"])
def edit_project(project_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == "POST":

        name = request.form["name"]
        description = request.form["description"]
        technologies = request.form["technologies"]
        status = request.form["status"]
        github_link = request.form["github_link"]

        cursor.execute(
            """
            UPDATE PROJECT
            SET name = %s,
                description = %s,
                technologies = %s,
                status = %s,
                github_link = %s
            WHERE project_id = %s;
            """,
            (
                name,
                description,
                technologies,
                status,
                github_link,
                project_id
            )
        )

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(f"/project/{project_id}")

    cursor.execute(
        """
        SELECT project_id, name, description, technologies, status, github_link
        FROM PROJECT
        WHERE project_id = %s;
        """,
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
        "edit_project.html",
        project=project
    )

@app.route("/delete-project/<int:project_id>", methods=["POST"])
def delete_project(project_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM PROJECT WHERE project_id = %s;",
        (project_id,)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/")


@app.route("/edit-profile/<int:user_id>", methods=["GET", "POST"])
def edit_profile(user_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        dob = request.form["dob"]
        college = request.form["college"]
        branch = request.form["branch"]
        year = request.form["year"]
        cgpa = request.form["cgpa"]

        cursor.execute(
            """
            UPDATE STUDENT
            SET name = %s,
                email = %s,
                dob = %s,
                college = %s,
                branch = %s,
                year = %s,
                cgpa = %s
            WHERE student_id = %s;
            """,
            (
                name,
                email,
                dob,
                college,
                branch,
                year,
                cgpa,
                user_id
            )
        )

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(f"/profile/{user_id}")

    cursor.execute(
        """
        SELECT *
        FROM STUDENT
        WHERE student_id = %s;
        """,
        (user_id,)
    )

    row = cursor.fetchone()

    cursor.close()
    conn.close()

    if row is None:
        return "Student not found", 404

    student = {
        "user_id": row[0],
        "name": row[1],
        "email": row[2],
        "dob": row[3],
        "college": row[4],
        "branch": row[5],
        "year": row[6],
        "cgpa": row[7]
    }

    return render_template(
        "edit_profile.html",
        student=student
    )

@app.route("/add-skill/<int:user_id>", methods=["GET", "POST"])
def add_skill(user_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == "POST":

        skill_name = request.form["skill_name"]
        proficiency = request.form["proficiency"]

        cursor.execute(
            """
            SELECT skill_id
            FROM SKILL
            WHERE name = %s;
            """,
            (skill_name,)
        )

        skill = cursor.fetchone()

        if skill:
            skill_id = skill[0]

        else:
            cursor.execute(
                """
                INSERT INTO SKILL (name)
                VALUES (%s)
                RETURNING skill_id;
                """,
                (skill_name,)
            )

            skill_id = cursor.fetchone()[0]

        cursor.execute(
            """
            SELECT *
            FROM USER_SKILL
            WHERE student_id = %s
            AND skill_id = %s;
            """,
            (user_id, skill_id)
        )

        existing_skill = cursor.fetchone()

        if existing_skill:

            cursor.execute(
                """
                UPDATE USER_SKILL
                SET proficiency = %s
                WHERE student_id = %s
                AND skill_id = %s;
                """,
                (proficiency, user_id, skill_id)
            )

        else:

            cursor.execute(
                """
                INSERT INTO USER_SKILL
                (student_id, skill_id, proficiency)
                VALUES (%s, %s, %s);
                """,
                (user_id, skill_id, proficiency)
            )

        conn.commit()

        cursor.close()
        conn.close()

        return redirect(f"/profile/{user_id}")

    cursor.close()
    conn.close()

    return render_template(
        "add_skill.html",
        user_id=user_id
    )

@app.route("/dsa")
def dsa():

    user_id = 1

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            DSA_PROBLEM.problem_id,
            DSA_PROBLEM.problem_name,
            DSA_PROBLEM.platform,
            DSA_PROBLEM.topic,
            DSA_PROBLEM.difficulty,
            DSA_PROBLEM.link,
            COALESCE(USER_PROBLEM.status, 'Not Attempted')
        FROM DSA_PROBLEM
        LEFT JOIN USER_PROBLEM
        ON DSA_PROBLEM.problem_id = USER_PROBLEM.problem_id
        AND USER_PROBLEM.student_id = %s;
        """,
        (user_id,)
    )

    problem_rows = cursor.fetchall()

    # Get total number of DSA problems
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM DSA_PROBLEM;
        """
    )

    total_problems = cursor.fetchone()[0]

    # Get number of solved problems
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM USER_PROBLEM
        WHERE student_id = %s
        AND status = 'Solved';
        """,
        (user_id,)
    )

    solved_problems = cursor.fetchone()[0]

    # Calculate progress percentage
    if total_problems > 0:
        progress = round((solved_problems / total_problems) * 100)
    else:
        progress = 0

    cursor.close()
    conn.close()

    problems = []

    for problem in problem_rows:
        problems.append({
            "problem_id": problem[0],
            "name": problem[1],
            "platform": problem[2],
            "topic": problem[3],
            "difficulty": problem[4],
            "link": problem[5],
            "status": problem[6]
        })

    return render_template(
        "dsa.html",
        problems=problems,
        total_problems=total_problems,
        solved_problems=solved_problems,
        progress=progress
    )

@app.route("/add-dsa", methods=["GET", "POST"])
def add_dsa():

    if request.method == "POST":

        problem_name = request.form["problem_name"]
        platform = request.form["platform"]
        topic = request.form["topic"]
        difficulty = request.form["difficulty"]
        link = request.form["link"]

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO DSA_PROBLEM
            (problem_name, platform, topic, difficulty, link)
            VALUES (%s, %s, %s, %s, %s);
            """,
            (
                problem_name,
                platform,
                topic,
                difficulty,
                link
            )
        )

        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/dsa")

    return render_template("add_dsa.html")
@app.route("/solve-dsa/<int:problem_id>", methods=["POST"])
def solve_dsa(problem_id):

    user_id = 1

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM USER_PROBLEM
        WHERE student_id = %s
        AND problem_id = %s;
        """,
        (user_id, problem_id)
    )

    existing_problem = cursor.fetchone()

    if existing_problem:
        cursor.execute(
            """
            UPDATE USER_PROBLEM
            SET status = %s,
                date_solved = CURRENT_DATE
            WHERE student_id = %s
            AND problem_id = %s;
            """,
            ("Solved", user_id, problem_id)
        )

    else:
        cursor.execute(
            """
            INSERT INTO USER_PROBLEM
            (student_id, problem_id, status, date_solved)
            VALUES (%s, %s, %s, CURRENT_DATE);
            """,
            (user_id, problem_id, "Solved")
        )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/dsa")

if __name__ == "__main__":
    app.run(debug=True)