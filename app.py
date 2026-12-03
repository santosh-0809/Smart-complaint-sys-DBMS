import os
import uuid

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash
)

from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

from database import get_db_connection


# Load environment variables
load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-key")


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("home.html")


# --------------------------------------------------
# STUDENT SIGNUP
# --------------------------------------------------

@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("Please fill in all fields.", "error")
            return redirect(url_for("signup"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("signup"))

        connection = get_db_connection()

        if not connection:
            flash("Database connection failed.", "error")
            return redirect(url_for("signup"))

        cursor = connection.cursor()

        try:

            hashed_password = generate_password_hash(password)

            query = """
                INSERT INTO users (name, email, password, role)
                VALUES (%s, %s, %s, 'student')
            """

            cursor.execute(query, (name, email, hashed_password))

            connection.commit()

            flash("Account created successfully! Please login.", "success")
            return redirect(url_for("login"))

        except Exception as error:

            connection.rollback()

            if getattr(error, "errno", None) == 1062:
                flash("This email is already registered.", "error")
            else:
                print("Signup Error:", error)
                flash("Something went wrong. Please try again.", "error")

        finally:
            cursor.close()
            connection.close()

    return render_template("signup.html")


# --------------------------------------------------
# STUDENT LOGIN
# --------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()

        if not connection:
            flash("Database connection failed.", "error")
            return redirect(url_for("login"))

        cursor = connection.cursor(dictionary=True)

        try:

            query = """
                SELECT * FROM users
                WHERE email = %s AND role = 'student'
            """

            cursor.execute(query, (email,))
            user = cursor.fetchone()

            if user and check_password_hash(user["password"], password):

                session.clear()

                session["user_id"] = user["id"]
                session["name"] = user["name"]
                session["role"] = user["role"]

                return redirect(url_for("dashboard"))

            flash("Invalid email or password.", "error")

        except Exception as error:
            print("Login Error:", error)
            flash("Something went wrong. Please try again.", "error")

        finally:
            cursor.close()
            connection.close()

    return render_template("login.html")


# --------------------------------------------------
# ADMIN SIGNUP
# --------------------------------------------------

@app.route("/admin-signup", methods=["GET", "POST"])
def admin_signup():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("Please fill in all fields.", "error")
            return redirect(url_for("admin_signup"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("admin_signup"))

        connection = get_db_connection()

        if not connection:
            flash("Database connection failed.", "error")
            return redirect(url_for("admin_signup"))

        cursor = connection.cursor(dictionary=True)

        try:

            # Allow registration only if no admin exists.
            cursor.execute(
                "SELECT id FROM users WHERE role = 'admin' LIMIT 1"
            )

            existing_admin = cursor.fetchone()

            if existing_admin:
                flash("An admin account already exists. Registration is closed.", "error")
                return redirect(url_for("admin_signup"))

            hashed_password = generate_password_hash(password)

            cursor.execute(
                """
                INSERT INTO users (name, email, password, role)
                VALUES (%s, %s, %s, 'admin')
                """,
                (name, email, hashed_password)
            )

            connection.commit()

            flash("Admin account created successfully! Please login.", "success")
            return redirect(url_for("admin_login"))

        except Exception as error:

            connection.rollback()

            if getattr(error, "errno", None) == 1062:
                flash("This email is already registered.", "error")
            else:
                print("Admin Signup Error:", error)
                flash("Something went wrong. Please try again.", "error")

        finally:
            cursor.close()
            connection.close()

    return render_template("admin-signup.html")


# --------------------------------------------------
# ADMIN LOGIN
# --------------------------------------------------

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()

        if not connection:
            flash("Database connection failed.", "error")
            return redirect(url_for("admin_login"))

        cursor = connection.cursor(dictionary=True)

        try:

            cursor.execute(
                """
                SELECT * FROM users
                WHERE email = %s AND role = 'admin'
                """,
                (email,)
            )

            admin = cursor.fetchone()

            if admin and check_password_hash(admin["password"], password):

                session.clear()

                session["user_id"] = admin["id"]
                session["name"] = admin["name"]
                session["role"] = admin["role"]

                return redirect(url_for("admin"))

            flash("Invalid admin email or password.", "error")

        except Exception as error:
            print("Admin Login Error:", error)
            flash("Something went wrong. Please try again.", "error")

        finally:
            cursor.close()
            connection.close()

    return render_template("admin-login.html")


# --------------------------------------------------
# STUDENT DASHBOARD
# --------------------------------------------------

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session or session.get("role") != "student":
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        return "Database connection failed.", 500

    cursor = connection.cursor(dictionary=True)

    try:

        student_id = session["user_id"]

        cursor.execute(
            """
            SELECT
                COUNT(*) AS total,
                SUM(status = 'Pending') AS pending,
                SUM(status = 'In Progress') AS progress,
                SUM(status = 'Resolved') AS resolved
            FROM complaints
            WHERE student_id = %s
            """,
            (student_id,)
        )

        stats = cursor.fetchone()

        cursor.execute(
            """
            SELECT *
            FROM complaints
            WHERE student_id = %s
            ORDER BY created_at DESC
            """,
            (student_id,)
        )

        complaints = cursor.fetchall()

        return render_template(
            "dashboard.html",
            complaints=complaints,
            total_complaints=stats["total"] or 0,
            pending_complaints=stats["pending"] or 0,
            progress_complaints=stats["progress"] or 0,
            resolved_complaints=stats["resolved"] or 0
        )

    finally:
        cursor.close()
        connection.close()


# --------------------------------------------------
# SUBMIT COMPLAINT
# --------------------------------------------------

@app.route("/complaint", methods=["GET", "POST"])
def complaint():

    if "user_id" not in session or session.get("role") != "student":
        return redirect(url_for("login"))

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        department = request.form.get("department", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()

        if not all([title, department, category, description]):
            flash("Please fill in all complaint details.", "error")
            return redirect(url_for("complaint"))

        connection = get_db_connection()

        if not connection:
            flash("Database connection failed.", "error")
            return redirect(url_for("complaint"))

        cursor = connection.cursor()

        try:

            ticket_id = "SRIET-" + uuid.uuid4().hex[:8].upper()

            cursor.execute(
                """
                INSERT INTO complaints
                (ticket_id, student_id, title, department,
                 category, description, status)
                VALUES (%s, %s, %s, %s, %s, %s, 'Pending')
                """,
                (
                    ticket_id,
                    session["user_id"],
                    title,
                    department,
                    category,
                    description
                )
            )

            connection.commit()

            flash(
                f"Complaint submitted successfully! Ticket ID: {ticket_id}",
                "success"
            )

            return redirect(url_for("dashboard"))

        except Exception as error:

            connection.rollback()
            print("Complaint Submission Error:", error)

            flash("Unable to submit complaint. Please try again.", "error")

        finally:
            cursor.close()
            connection.close()

    return render_template("complaint.html")


# --------------------------------------------------
# ADMIN DASHBOARD
# --------------------------------------------------

@app.route("/admin")
def admin():

    if "user_id" not in session or session.get("role") != "admin":
        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    if not connection:
        return "Database connection failed.", 500

    cursor = connection.cursor(dictionary=True)

    try:

        selected_department = request.args.get("department", "All")

        cursor.execute(
            """
            SELECT
                COUNT(*) AS total,
                SUM(status = 'Pending') AS pending,
                SUM(status = 'In Progress') AS progress,
                SUM(status = 'Resolved') AS resolved
            FROM complaints
            """
        )

        stats = cursor.fetchone()

        query = """
            SELECT
                complaints.*,
                users.name AS student_name,
                users.email AS student_email
            FROM complaints
            JOIN users ON complaints.student_id = users.id
        """

        if selected_department != "All":
            query += " WHERE complaints.department = %s"

        query += " ORDER BY complaints.created_at DESC"

        if selected_department != "All":
            cursor.execute(query, (selected_department,))
        else:
            cursor.execute(query)

        complaints = cursor.fetchall()

        return render_template(
            "admin.html",
            complaints=complaints,
            selected_department=selected_department,
            total_complaints=stats["total"] or 0,
            pending_complaints=stats["pending"] or 0,
            progress_complaints=stats["progress"] or 0,
            resolved_complaints=stats["resolved"] or 0
        )

    finally:
        cursor.close()
        connection.close()


# --------------------------------------------------
# UPDATE COMPLAINT STATUS
# --------------------------------------------------

@app.route("/admin/update-status/<int:complaint_id>", methods=["POST"])
def admin_update_status(complaint_id):

    if "user_id" not in session or session.get("role") != "admin":
        return redirect(url_for("admin_login"))

    new_status = request.form.get("status")

    allowed_statuses = [
        "Pending",
        "In Progress",
        "Resolved",
        "Rejected"
    ]

    if new_status not in allowed_statuses:
        flash("Invalid complaint status.", "error")
        return redirect(url_for("admin"))

    connection = get_db_connection()

    if not connection:
        flash("Database connection failed.", "error")
        return redirect(url_for("admin"))

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT status FROM complaints
            WHERE id = %s
            FOR UPDATE
            """,
            (complaint_id,)
        )

        complaint_record = cursor.fetchone()

        if not complaint_record:
            flash("Complaint not found.", "error")
            return redirect(url_for("admin"))

        old_status = complaint_record["status"]

        if old_status != new_status:

            cursor.execute(
                """
                UPDATE complaints
                SET status = %s
                WHERE id = %s
                """,
                (new_status, complaint_id)
            )

            cursor.execute(
                """
                INSERT INTO status_history
                (complaint_id, changed_by, old_status, new_status)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    complaint_id,
                    session["user_id"],
                    old_status,
                    new_status
                )
            )

            connection.commit()

            flash("Complaint status updated successfully.", "success")

        else:
            connection.commit()
            flash("The complaint already has this status.", "info")

    except Exception as error:

        connection.rollback()
        print("Status Update Error:", error)

        flash("Unable to update complaint status.", "error")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("admin"))


# --------------------------------------------------
# LOGOUT
# --------------------------------------------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)