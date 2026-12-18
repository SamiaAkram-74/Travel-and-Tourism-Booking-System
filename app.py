"""Flask entry point and shared application wiring."""
import hmac
import secrets
from flask import Flask, abort, request, session, render_template
from config import Config
from database.database import init_app, init_db
from modules import auth, destinations, hotels, transportation, bookings
from utils.helpers import money, today

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    init_app(app)
    for module in (auth, destinations, hotels, transportation, bookings):
        app.register_blueprint(module.bp)

    def csrf_token():
        if "_csrf" not in session:
            session["_csrf"] = secrets.token_urlsafe(32)
        return session["_csrf"]

    @app.before_request
    def protect_post():
        if request.method == "POST":
            expected = session.get("_csrf", "")
            received = request.form.get("_csrf", "")
            if not expected or not hmac.compare_digest(expected, received):
                abort(400, "Invalid form token. Refresh the page and try again.")

    app.jinja_env.globals.update(csrf_token=csrf_token, today=today)
    app.jinja_env.filters["money"] = money

    @app.get("/")
    def index():
        from database.database import get_db
        tours = get_db().execute("SELECT * FROM tours ORDER BY id LIMIT 6").fetchall()
        db=get_db()
        hotels=db.execute("SELECT * FROM hotels ORDER BY id LIMIT 3").fetchall()
        cities=[r[0] for r in db.execute("SELECT origin FROM flights UNION SELECT destination FROM flights ORDER BY 1")]
        return render_template("index.html",tours=tours,hotels=hotels,cities=cities)

    @app.errorhandler(400)
    @app.errorhandler(403)
    @app.errorhandler(404)
    @app.errorhandler(413)
    def error_page(error):
        return render_template("error.html", error=error), error.code

    with app.app_context():
        init_db()
    return app

if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)
