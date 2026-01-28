from flask import Flask, request, redirect, url_for, flash
from auth import auth_bp, decode_jwt
from admin import admin_bp
from member import member_bp
from database import init_db

app = Flask(__name__)
app.config["SECRET_KEY"] = "super-secret-key"

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp, url_prefix="/admin")
app.register_blueprint(member_bp, url_prefix="/member")


# dashboard redirect based on role
@app.route("/dashboard")
def dashboard():
    token = request.cookies.get("access_token")
    decoded = decode_jwt(token) if token else None
    if not decoded:
        flash("You must be logged in.")
        return redirect(url_for("auth.login"))
    if decoded["role"] == "admin":
        return redirect(url_for("admin.admin_dashboard"))
    elif decoded["role"] == "member":
        return redirect(url_for("member.member_dashboard"))
    else:
        flash("Unauthorized role.")
        return redirect(url_for("auth.login"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
