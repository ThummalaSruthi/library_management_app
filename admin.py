from flask import Blueprint, render_template, request, redirect, url_for, flash
from auth import require_role
from database import get_db

admin_bp = Blueprint("admin", __name__)

@admin_bp.route("/dashboard")
@require_role("admin")
def admin_dashboard(decoded):
    return render_template("admin/dashboard.html", user=decoded["user"], role=decoded["role"])

@admin_bp.route("/books")
@require_role("admin")
def admin_books(decoded):
    db = get_db()
    books = db.execute("SELECT * FROM books").fetchall()
    return render_template("admin/books.html", books=books, user=decoded["user"], role=decoded["role"])

@admin_bp.route("/books/add", methods=["GET","POST"])
@require_role("admin")
def add_book(decoded):
    if request.method == "POST":
        title = request.form["title"]
        author = request.form["author"]
        db = get_db()
        db.execute("INSERT INTO books (title,author,available) VALUES (?,?,1)", (title, author))
        db.commit()
        flash("Book added successfully")
        return redirect(url_for("admin.admin_books"))
    return render_template("admin/add_book.html", user=decoded["user"], role=decoded["role"])

@admin_bp.route("/books/delete/<int:book_id>")
@require_role("admin")
def delete_book(decoded, book_id):
    db = get_db()
    db.execute("DELETE FROM books WHERE id=?", (book_id,))
    db.commit()
    flash("Book deleted successfully")
    return redirect(url_for("admin.admin_books"))
