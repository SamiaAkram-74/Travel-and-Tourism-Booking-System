"""Module 2 — Tours: browse, filter, view itinerary, edit catalogue price."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from database.database import get_db
from utils.helpers import admin_required

bp = Blueprint("destinations", __name__, url_prefix="/destinations")

@bp.get("/")
def listing():
    q = request.args.get("q", "").strip()[:100]
    budget = request.args.get("budget", "")
    sort = request.args.get("sort", "recommended")
    sql = "SELECT * FROM tours WHERE (title LIKE ? OR location LIKE ?)"
    params = [f"%{q}%", f"%{q}%"]
    if budget in ("10000", "20000", "30000", "50000"):
        sql += " AND price <= ?"
        params.append(int(budget))
    sql += " ORDER BY " + {"price_low":"price ASC", "price_high":"price DESC"}.get(sort,"id ASC")
    tours = get_db().execute(sql,params).fetchall()
    return render_template("destinations/destinations.html",tours=tours,q=q,budget=budget,sort=sort)

@bp.get("/<int:item_id>")
def detail(item_id):
    tour = get_db().execute("SELECT * FROM tours WHERE id=?", (item_id,)).fetchone()
    if not tour:
        abort(404)
    return render_template("destinations/tour_details.html",tour=tour)

@bp.route("/manage/<int:item_id>", methods=["GET","POST"])
@admin_required
def manage(item_id):
    db=get_db()
    item=db.execute("SELECT * FROM tours WHERE id=?",(item_id,)).fetchone()
    if not item:abort(404)
    if request.method=="POST":
        try:
            price=int(request.form.get("price",""))
            if not 1<=price<=10000000:raise ValueError
            db.execute("UPDATE tours SET price=? WHERE id=?",(price,item_id))
            db.commit()
            flash("Tour price updated.","success")
            return redirect(url_for("bookings.admin_dashboard"))
        except ValueError:
            flash("Enter a valid positive PKR price.","error")
    return render_template("admin/rate.html",item=item,service="Tour",alternate=None)
