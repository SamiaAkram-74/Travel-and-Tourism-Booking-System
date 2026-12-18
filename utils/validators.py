"""Server-side validation. Browsers and JavaScript are not trusted."""
import re
from datetime import date, timedelta

# Validates the user's name, email format and password length.
def validate_account(name, email, password=None):
    if not 2 <= len(name) <= 80:
        return "Name must contain 2–80 characters."
    if len(email) > 254 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        return "Enter a valid email address."
    if password is not None and not 8 <= len(password) <= 128:
        return "Password must contain 8–128 characters."
    return None

# Validates booking dates, duration and quantity before confirmation.
def validate_booking(form, service_type):
    try:
        start = date.fromisoformat(form.get("start_date", ""))
        if start < date.today() or start > date.today() + timedelta(days=730):
            return None, "Select a date from today to two years ahead."
        end = date.fromisoformat(form.get("end_date", "")) if service_type == "hotel" else start + timedelta(days=1)
        days = (end - start).days
        if not 1 <= days <= 30:
            return None, "Check-out must be after check-in, for 1–30 nights."
        qty = int(form.get("quantity", ""))
        if not 1 <= qty <= 10:
            return None, "Select a quantity between 1 and 10."
        return (start, end, qty, days), None
    except (ValueError, TypeError, OverflowError):
        return None, "Enter valid dates and quantity."
