"""Shared helpers for authentication, bookings and template display."""
from functools import wraps
from flask import g, redirect, url_for, flash, request, abort
from datetime import date
import secrets

SERVICE_TABLES = {"tour": "tours", "hotel": "hotels", "flight": "flights"}
SERVICE_COLUMNS = {"tour": "tour_id", "hotel": "hotel_id", "flight": "flight_id"}
DETAIL_ENDPOINTS = {"tour": "destinations.detail", "hotel": "hotels.detail",
                    "flight": "transportation.detail"}

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Please sign in to continue.", "info")
            return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
        return view(*args, **kwargs)
    return wrapped

def safe_next(value):
    # Only local absolute paths; no external redirects or backslashes.
    return value if value and value.startswith("/") and not value.startswith("//") and "\\" not in value and not any(ord(c) < 32 for c in value) else None

def money(value):
    return f"PKR {int(value):,}"

def today():
    return date.today().isoformat()

def reference():
    return "TV-" + secrets.token_hex(6).upper()


def admin_required(view):
    """Keep the simple administrator pages private."""
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if g.user["role"]!="admin":
            abort(403)
        return view(*args, **kwargs)
    return wrapped
