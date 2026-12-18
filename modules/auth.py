"""Member 1: registration, sign-in, profile, and authentication."""
import sqlite3
from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from database.database import get_db
from utils.helpers import login_required, safe_next
from utils.validators import validate_account

bp = Blueprint("auth", __name__, url_prefix="/auth")

@bp.before_app_request
def load_user():
    user_id = session.get("user_id")
    g.user = get_db().execute("SELECT id, name, email, created_at, role FROM users WHERE id=?", (user_id,)).fetchone() if user_id else None

@bp.route("/register", methods=["GET","POST"])
def register():
    if g.user:
        return redirect(url_for("auth.profile"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        error = validate_account(name, email, password)
        if password != request.form.get("confirm_password"):
            error = "Passwords do not match."
        if not error:
            db = get_db()
            try:
                db.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",
                           (name,email,generate_password_hash(password)))
                db.commit()
                flash("Account created. Sign in to start booking.", "success")
                return redirect(url_for("auth.login"))
            except sqlite3.IntegrityError:
                db.rollback()
                error = "That email has already been registered."
        flash(error, "error")
    return render_template("auth/register.html")

@bp.route("/login", methods=["GET","POST"])
def login():
    if g.user:
        return redirect(url_for("auth.profile"))
    next_url = safe_next(request.values.get("next"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = get_db().execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and len(password) <= 128 and check_password_hash(user["password_hash"],password):
            session.clear()
            session["user_id"] = user["id"]
            flash("Welcome back, " + user["name"] + "!", "success")
            return redirect(next_url or (url_for("bookings.admin_dashboard") if user["role"]=="admin" else url_for("index")))
        flash("Incorrect email or password.", "error")
    return render_template("auth/login.html", next_url=next_url)

@bp.post("/logout")
def logout():
    session.clear()
    flash("You have signed out.", "success")
    return redirect(url_for("index"))

@bp.route("/profile", methods=["GET","POST"])
@login_required
def profile():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        error = validate_account(name,email)
        if not error:
            db = get_db()
            try:
                db.execute("UPDATE users SET name=?,email=? WHERE id=?", (name,email,g.user["id"]))
                db.commit()
                flash("Profile updated.", "success")
                return redirect(url_for("auth.profile"))
            except sqlite3.IntegrityError:
                db.rollback()
                error = "That email is already in use."
        flash(error,"error")
    return render_template("auth/profile.html")


@bp.post("/change-password")
@login_required
def change_password():
    db=get_db()
    old=request.form.get("current_password","")
    new=request.form.get("new_password","")
    user=db.execute("SELECT password_hash FROM users WHERE id=?",(g.user["id"],)).fetchone()
    if len(old)>128 or not check_password_hash(user["password_hash"],old):
        flash("Current password is incorrect.","error")
    elif not 8<=len(new)<=128 or new!=request.form.get("confirm_new_password"):
        flash("Enter a matching new password with 8–128 characters.","error")
    else:
        db.execute("UPDATE users SET password_hash=? WHERE id=?",(generate_password_hash(new),g.user["id"]))
        db.commit();flash("Password updated.","success")
    return redirect(url_for("auth.profile"))
