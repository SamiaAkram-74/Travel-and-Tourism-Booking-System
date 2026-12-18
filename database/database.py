"""SQLite connection and initialization; one connection per Flask request."""
import sqlite3
from pathlib import Path
from flask import current_app, g   # Our application uses g to temporarily hold the database connection.
from werkzeug.security import generate_password_hash

#  Connects Python to the SQLite database and reuses the existing connection.
def get_db():
    if "db" not in g:
        db = sqlite3.connect(current_app.config["DATABASE"], timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        g.db = db
    return g.db

# Closes the database connection when it is no longer needed.
def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

# Creates database tables, inserts sample data, and creates the default admin account.
def init_db():
    db_path = Path(current_app.config["DATABASE"])
    db_path.parent.mkdir(parents=True, exist_ok=True)
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    db = get_db()
    db.executescript(schema)
    # Seed only the local demo administrator; customer accounts are created by registration.
    if not db.execute("SELECT 1 FROM users WHERE role='admin'").fetchone():
        db.execute("INSERT INTO users(name,email,password_hash,role) VALUES(?,?,?,?)",
                   ("Demo Administrator","admin@explorevista.local",generate_password_hash("VistaAdmin2026!"),"admin"))
        db.commit()

# Connects database management with Flask and registers automatic connection cleanup.
def init_app(app):
    app.teardown_appcontext(close_db)
    @app.cli.command("init-db")
    def init_command():
        """Create missing tables and sample data without deleting bookings."""
        init_db()
        print("Database initialized.")
