from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    make_response,
    flash,
    abort,
)
import bcrypt, jwt, datetime
from database import get_db
from functools import wraps

auth_bp = Blueprint("auth", __name__)
SECRET_KEY = "super-secret-key"


def create_jwt(user, role):
    payload = {
        "user": user,
        "role": role,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=30),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


def decode_jwt(token):
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        return None


def require_role(role):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            token = request.cookies.get("access_token")
            decoded = decode_jwt(token) if token else None
            if not decoded:
                flash("You must be logged in.")
                return redirect(url_for("auth.login"))
            if decoded["role"] != role:
                flash("Unauthorized access.")
                return abort(403)
            return fn(decoded, *args, **kwargs)

        return wrapper

    return decorator


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"].encode()
        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username=?", (username,)
        ).fetchone()
        if user and bcrypt.checkpw(password, user["password"].encode()):
            token = create_jwt(user["username"], user["role"])
            resp = make_response(redirect(url_for("dashboard")))
            resp.set_cookie("access_token", token, httponly=True, samesite="Lax")
            return resp
        flash("Invalid credentials")
    return render_template("login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = bcrypt.hashpw(
            request.form["password"].encode(), bcrypt.gensalt()
        ).decode()
        role = request.form["role"]
        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (username,password,role) VALUES (?,?,?)",
                (username, password, role),
            )
            db.commit()
            flash("Registration successful")
            return redirect(url_for("auth.login"))
        except:
            flash("Username already exists")
    return render_template("register.html")


@auth_bp.route("/logout")
def logout():
    resp = make_response(redirect(url_for("auth.login")))
    resp.delete_cookie("access_token")
    return resp