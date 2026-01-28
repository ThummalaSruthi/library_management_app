from flask import Blueprint, render_template, redirect, flash, url_for
from auth import require_role
from database import get_db
from datetime import datetime

member_bp = Blueprint("member", __name__)

@member_bp.route("/dashboard")
@require_role("member")
def member_dashboard(decoded):
    return render_template("member/dashboard.html", user=decoded["user"], role=decoded["role"])

@member_bp.route("/books")
@require_role("member")
def member_books(decoded):
    db = get_db()
    books = db.execute("SELECT * FROM books WHERE available=1").fetchall()
    return render_template("member/books.html", books=books, user=decoded["user"], role=decoded["role"])

@member_bp.route("/borrow/<int:book_id>")
@require_role("member")
def borrow_book(decoded, book_id):
    db = get_db()
    book = db.execute("SELECT * FROM books WHERE id=?", (book_id,)).fetchone()
    if book and book["available"]:
        db.execute("INSERT INTO borrowed_books (user_id, book_id, borrowed_at) VALUES (?,?,?)",
                   (decoded["user"], book_id, datetime.now()))
        db.execute("UPDATE books SET available=0 WHERE id=?", (book_id,))
        db.commit()
        flash("Book borrowed successfully")
    else:
        flash("Book not available")
    return redirect(url_for("member.member_books"))

@member_bp.route("/return/<int:book_id>")
@require_role("member")
def return_book(decoded, book_id):
    db = get_db()
    db.execute("UPDATE books SET available=1 WHERE id=?", (book_id,))
    db.execute("DELETE FROM borrowed_books WHERE user_id=? AND book_id=?", (decoded["user"], book_id))
    db.commit()
    flash("Book returned successfully")
    return redirect(url_for("member.member_books"))
