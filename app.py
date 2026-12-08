from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os
import re

from database import (
    initialize_database,
    create_employee,
    find_employee_by_email,
    DuplicateEmployeeError,
    DatabaseError,
)

app = Flask(__name__)

# Change this secret key before deploying to production
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "change-this-demo-secret-before-deployment"
)


def _get_initials(full_name):
    """Derive 1-2 uppercase avatar initials from an employee's full name."""
    parts = [part for part in (full_name or "").strip().split() if part]
    if len(parts) >= 2:
        return (parts[0][0] + parts[-1][0]).upper()
    if len(parts) == 1:
        return parts[0][:2].upper()
    return "EM"


# -----------------------------------------
# LOGIN REQUIRED DECORATOR
# -----------------------------------------

def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "employee_id" not in session:
            flash("Please login to continue.", "warning")
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


# -----------------------------------------
# HOME PAGE
# -----------------------------------------

@app.route("/")
def home():
    if "employee_id" in session:
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


# -----------------------------------------
# EMPLOYEE REGISTRATION
# -----------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        employee_code = request.form.get("employee_id", "").strip()
        department = request.form.get("department", "").strip()
        password = request.form.get("password", "")

        if not all([full_name, email, employee_code, department, password]):
            flash("Please fill in all fields.", "danger")
            return render_template("register.html")

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Enter a valid email address.", "danger")
            return render_template("register.html")

        if len(password) < 8:
            flash("Password must have at least 8 characters.", "danger")
            return render_template("register.html")

        hashed_password = generate_password_hash(password)

        try:
            create_employee(
                full_name,
                email,
                employee_code,
                department,
                hashed_password,
            )
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("login"))
        except DuplicateEmployeeError:
            flash("Email or Employee ID may already exist.", "danger")
        except DatabaseError as error:
            print("Registration error:", error)
            flash("A database error occurred. Please try again.", "danger")

    return render_template("register.html")


# -----------------------------------------
# EMPLOYEE LOGIN
# -----------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if "employee_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter both email and password.", "danger")
            return render_template("login.html")

        try:
            employee = find_employee_by_email(email)
        except DatabaseError as error:
            print("Login error:", error)
            flash("Unable to connect to the database.", "danger")
            return render_template("login.html")

        if employee and check_password_hash(employee["password"], password):
            session.clear()
            session["employee_id"] = employee["id"]
            session["employee_name"] = employee["full_name"]
            session["employee_code"] = employee["employee_id"]
            session["department"] = employee["department"]

            flash("Welcome to your employee portal!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


# -----------------------------------------
# EMPLOYEE DASHBOARD
# -----------------------------------------

@app.route("/dashboard")
@login_required
def dashboard():
    employee_name = session.get("employee_name")
    return render_template(
        "index.html",
        employee_name=employee_name,
        employee_initials=_get_initials(employee_name),
        employee_code=session.get("employee_code"),
        department=session.get("department"),
    )


# -----------------------------------------
# LOGOUT
# -----------------------------------------

@app.route("/logout")
def logout():
    session.clear()
    flash("You have logged out successfully.", "success")
    return redirect(url_for("login"))


# -----------------------------------------
# RUN APPLICATION
# -----------------------------------------

if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)
