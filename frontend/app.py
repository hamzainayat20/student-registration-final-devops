import os
import json
from functools import wraps
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from flask import Flask, flash, redirect, render_template, request, session, url_for


app = Flask(__name__)

secret_key = os.environ.get("FLASK_SECRET_KEY")
if not secret_key:
    raise RuntimeError("FLASK_SECRET_KEY is not set.")

app.config.update(
    SECRET_KEY=secret_key,
    BACKEND_URL=os.environ.get("BACKEND_URL", "http://127.0.0.1:5001").rstrip("/"),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)

DEPARTMENTS = ["Computer Science", "Software Engineering", "IT"]


class BackendUnavailable(Exception):
    pass


def backend_request(method, path, payload=None):
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    api_request = Request(
        f"{app.config['BACKEND_URL']}{path}",
        data=body,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urlopen(api_request, timeout=5) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        try:
            response_body = json.loads(error.read().decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            response_body = {}
        return error.code, response_body
    except (URLError, TimeoutError) as error:
        raise BackendUnavailable from error


def login_required(view_function):
    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if "username" not in session:
            flash("Please log in to continue.", "error")
            return redirect(url_for("login"))
        return view_function(*args, **kwargs)

    return wrapped_view


@app.route("/")
def index():
    return redirect(url_for("dashboard" if "username" in session else "login"))


@app.get("/health")
def health():
    try:
        status, _data = backend_request("GET", "/health")
        if status != 200:
            raise BackendUnavailable
    except BackendUnavailable:
        app.logger.exception("Backend health check failed")
        return {"status": "unhealthy"}, 503
    return {"status": "healthy"}, 200


@app.route("/login", methods=["GET", "POST"])
def login():
    errors = {}
    username = ""

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username:
            errors["username"] = "Username is required."
        if not password:
            errors["password"] = "Password is required."

        expected_username = os.environ.get("DEMO_USERNAME", "admin")
        expected_password = os.environ.get("DEMO_PASSWORD", "Admin123!")
        if not errors and (
            username != expected_username or password != expected_password
        ):
            errors["credentials"] = "Incorrect username or password."

        if not errors:
            session.clear()
            session["username"] = username
            return redirect(url_for("dashboard"))

    return render_template("login.html", errors=errors, username=username)


@app.get("/dashboard")
@login_required
def dashboard():
    students = []
    api_error = None
    try:
        status, data = backend_request("GET", "/api/students")
        if status != 200:
            raise BackendUnavailable
        students = data.get("students", [])
    except (BackendUnavailable, ValueError):
        app.logger.exception("Could not load students from backend")
        api_error = "The backend API is temporarily unavailable."
    return render_template("dashboard.html", students=students, api_error=api_error)


@app.route("/register", methods=["GET", "POST"])
@login_required
def register():
    form_data = {
        "full_name": "",
        "email": "",
        "age": "",
        "student_id": "",
        "department": "",
    }
    errors = {}
    success_message = None

    if request.method == "POST":
        form_data = {
            "full_name": request.form.get("full_name", "").strip(),
            "email": request.form.get("email", "").strip(),
            "age": request.form.get("age", "").strip(),
            "student_id": request.form.get("student_id", "").strip(),
            "department": request.form.get("department", "").strip(),
        }
        payload = {**form_data, "password": request.form.get("password", "")}

        try:
            status, data = backend_request("POST", "/api/students", payload=payload)
            if status == 201:
                success_message = data["message"]
                form_data = {key: "" for key in form_data}
            else:
                errors = data.get("errors", {"form": "Registration failed."})
        except (BackendUnavailable, ValueError):
            app.logger.exception("Could not register student through backend")
            errors["form"] = "The backend API is temporarily unavailable."

    return render_template(
        "registration.html",
        departments=DEPARTMENTS,
        errors=errors,
        form_data=form_data,
        success_message=success_message,
    )


@app.post("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)
