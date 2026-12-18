"""Module 3 — Hotels: city/star/budget filters, details, Standard and Deluxe rates."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from database.database import get_db
from utils.helpers import admin_required

bp = Blueprint("hotels", __name__, url_prefix="/hotels")

@bp.get("/")
def listing():
    q = request.args.get("q","").strip()[:100]
    stars = request.args.get("stars","")
    budget = request.args.get("budget","")
    sort = request.args.get("sort","recommended")
    sql = "SELECT * FROM hotels WHERE (title LIKE ? OR location LIKE ?)"
    params = [f"%{q}%",f"%{q}%"]
    if stars in ("3","4","5"):
        sql += " AND stars >= ?"
        params.append(int(stars))
    if budget in ("5000","7500","10000","15000"):
        sql += " AND price <= ?"
        params.append(int(budget))
    sql += " ORDER BY " + {"price_low":"price ASC","price_high":"price DESC"}.get(sort,"id ASC")
    hotels = get_db().execute(sql,params).fetchall()
    return render_template("hotels/hotels.html",hotels=hotels,q=q,stars=stars,budget=budget,sort=sort)

@bp.get("/<int:item_id>")
def detail(item_id):
    hotel=get_db().execute("SELECT * FROM hotels WHERE id=?", (item_id,)).fetchone()
    if not hotel:abort(404)
    return render_template("hotels/hotel_details.html",hotel=hotel)

@bp.route("/manage/<int:item_id>",methods=["GET","POST"])
@admin_required
def manage(item_id):
    db=get_db()
    item=db.execute("SELECT * FROM hotels WHERE id=?",(item_id,)).fetchone()
    if not item:abort(404)
    if request.method=="POST":
        try:
            price=int(request.form.get("price",""))
            deluxe=int(request.form.get("alternate",""))
            if not 1<=price<=deluxe<=10000000:raise ValueError
            db.execute("UPDATE hotels SET price=?,deluxe_price=? WHERE id=?",(price,deluxe,item_id))
            db.commit()
            flash("Hotel rates updated.","success")
            return redirect(url_for("bookings.admin_dashboard"))
        except ValueError:flash("Enter positive rates with Deluxe at least the Standard rate.","error")
    return render_template("admin/rate.html",item=item,service="Hotel",alternate={"label":"Deluxe rate","value":item["deluxe_price"]})
