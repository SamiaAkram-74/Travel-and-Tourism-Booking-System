"""Module 4 — Flights: route and airline filtering, Economy and Business fares."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from database.database import get_db
from utils.helpers import admin_required

bp = Blueprint("transportation", __name__, url_prefix="/transportation")

@bp.get("/flights")
def listing():
    origin = request.args.get("origin","").strip()[:80]
    destination = request.args.get("destination","").strip()[:80]
    airline = request.args.get("airline","").strip()[:80]
    sort = request.args.get("sort","recommended")
    order = {"price_low":"price ASC","price_high":"price DESC"}.get(sort,"id ASC")
    db = get_db()
    flights = db.execute("SELECT * FROM flights WHERE origin LIKE ? AND destination LIKE ? AND title LIKE ? ORDER BY "+order,
                         (f"%{origin}%",f"%{destination}%",f"%{airline}%")).fetchall()
    cities = [row[0] for row in db.execute("SELECT origin FROM flights UNION SELECT destination FROM flights ORDER BY 1")]
    airlines = [row[0] for row in db.execute("SELECT DISTINCT title FROM flights ORDER BY title")]
    return render_template("transportation/flights.html",flights=flights,cities=cities,airlines=airlines,airline=airline,origin=origin,destination=destination,sort=sort)

@bp.get("/flights/<int:item_id>")
def detail(item_id):
    flight = get_db().execute("SELECT * FROM flights WHERE id=?", (item_id,)).fetchone()
    if not flight:abort(404)
    return render_template("transportation/flight_details.html",flight=flight)

@bp.route("/manage/<int:item_id>",methods=["GET","POST"])
@admin_required
def manage(item_id):
    db=get_db()
    item=db.execute("SELECT * FROM flights WHERE id=?",(item_id,)).fetchone()
    if not item:abort(404)
    if request.method=="POST":
        try:
            price=int(request.form.get("price",""))
            business=int(request.form.get("alternate",""))
            if not 1<=price<=business<=10000000:raise ValueError
            db.execute("UPDATE flights SET price=?,business_price=? WHERE id=?",(price,business,item_id))
            db.commit()
            flash("Flight fares updated.","success")
            return redirect(url_for("bookings.admin_dashboard"))
        except ValueError:flash("Enter positive fares with Business at least Economy.","error")
    return render_template("admin/rate.html",item=item,service="Flight",alternate={"label":"Business fare","value":item["business_price"]})
