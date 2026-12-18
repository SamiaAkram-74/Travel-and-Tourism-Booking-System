"""Module 5 — Shared booking flow, pricing, availability and admin overview."""
from datetime import date, timedelta
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for, jsonify
from database.database import get_db
from utils.helpers import SERVICE_TABLES, SERVICE_COLUMNS, DETAIL_ENDPOINTS, login_required, admin_required, reference
from utils.validators import validate_booking

bp = Blueprint("bookings", __name__, url_prefix="/bookings")
PROMO_CODE = "TRAVEL10"
PROMO_PERCENT = 10

def get_item(service_type, item_id):
    table = SERVICE_TABLES.get(service_type)
    if not table:abort(404)
    item = get_db().execute(f"SELECT * FROM {table} WHERE id=?", (item_id,)).fetchone()
    if not item:abort(404)
    return item

def options(service_type,item):
    """Return the two simple rate choices; they share total inventory."""
    if service_type=="hotel":
        return {"Standard":item["price"],"Deluxe":item["deluxe_price"]}
    if service_type=="flight":
        return {"Economy":item["price"],"Business":item["business_price"]}
    return {"Guided tour":item["price"]}

def available(db, service_type, item, start, end):
    """For each requested date, subtract confirmed bookings from capacity."""
    column = SERVICE_COLUMNS[service_type]
    remaining = item["capacity"]
    while start < end:
        day = start.isoformat()
        reserved = db.execute(f"""SELECT COALESCE(SUM(quantity),0) FROM bookings
            WHERE {column}=? AND status='Confirmed' AND start_date<=? AND end_date>?""",
            (item["id"],day,day)).fetchone()[0]
        remaining = min(remaining,item["capacity"]-reserved)
        start += timedelta(days=1)
    return max(0,remaining)

@bp.get("/availability/<service_type>/<int:item_id>")
def availability(service_type,item_id):
    item=get_item(service_type,item_id)
    # Use the same date validation as checkout.
    fields={"start_date":request.args.get("start_date",""),
            "end_date":request.args.get("end_date",""),"quantity":1}
    result,error=validate_booking(fields,service_type)
    if error:return jsonify(error=error),400
    start,end,_,_=result
    return jsonify(remaining=available(get_db(),service_type,item,start,end))

@bp.get("/")
@login_required
def listing():
    status=request.args.get("status","")
    sql="SELECT * FROM bookings WHERE user_id=?"
    params=[g.user["id"]]
    if status in ("Confirmed","Cancelled"):
        sql+=" AND status=?"
        params.append(status)
    rows=get_db().execute(sql+" ORDER BY id DESC",params).fetchall()
    return render_template("bookings/bookings.html",bookings=rows,filter_status=status)

@bp.route("/checkout/<service_type>/<int:item_id>", methods=["GET","POST"])
@login_required
def checkout(service_type,item_id):
    item=get_item(service_type,item_id)
    back_url=url_for(DETAIL_ENDPOINTS[service_type],item_id=item_id)
    choices=options(service_type,item)
    if request.method=="POST":
        result,error=validate_booking(request.form,service_type)
        if not error:
            start,end,qty,days=result
            db=get_db()
            # Prevent two simultaneous checkouts from overselling inventory.
            db.execute("BEGIN IMMEDIATE")
            try:
                item=get_item(service_type,item_id)
                choices=options(service_type,item)
                option=request.form.get("option",next(iter(choices)))
                code=request.form.get("coupon","").strip().upper()
                if option not in choices:raise ValueError("Choose a valid booking option.")
                if code and code!=PROMO_CODE:raise ValueError("Invalid promo code.")
                remaining=available(db,service_type,item,start,end)
                if qty>remaining:raise ValueError(f"Only {remaining} available for the selected date(s). Try another date or quantity.")
                price=choices[option]
                subtotal=price*qty*(days if service_type=="hotel" else 1)
                discount=subtotal*PROMO_PERCENT//100 if code else 0
                total=subtotal-discount
                refs=[item_id if service_type==kind else None for kind in ("tour","hotel","flight")]
                title=item["title"] if service_type!="flight" else f'{item["title"]} {item["flight_code"]}: {item["origin"]} to {item["destination"]}'
                bid=db.execute("""INSERT INTO bookings(reference,user_id,service_type,tour_id,hotel_id,flight_id,
                     item_title,start_date,end_date,quantity,unit_price,total_price,booking_option,subtotal,discount,promo_code)
                     VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (reference(),g.user["id"],service_type,*refs,title,start.isoformat(),end.isoformat(),
                     qty,price,total,option,subtotal,discount,code)).lastrowid
                db.commit()
                return redirect(url_for("bookings.confirmation",booking_id=bid))
            except ValueError as exc:
                db.rollback();error=str(exc)
            except Exception:
                db.rollback();raise
        flash(error,"error")
    return render_template("bookings/checkout.html",item=item,service_type=service_type,back_url=back_url,choices=choices,promo_code=PROMO_CODE,promo_percent=PROMO_PERCENT)

@bp.get("/confirmation/<int:booking_id>")
@login_required
def confirmation(booking_id):
    booking=get_db().execute("SELECT * FROM bookings WHERE id=? AND user_id=?",(booking_id,g.user["id"])).fetchone()
    if not booking:abort(404)
    return render_template("bookings/confirmation.html",booking=booking)

@bp.post("/cancel/<int:booking_id>")
@login_required
def cancel(booking_id):
    db=get_db()
    booking=db.execute("SELECT * FROM bookings WHERE id=? AND user_id=?",(booking_id,g.user["id"])).fetchone()
    if not booking:abort(404)
    if booking["status"]=="Confirmed" and booking["start_date"]>=date.today().isoformat():
        db.execute("UPDATE bookings SET status='Cancelled' WHERE id=?",(booking_id,))
        db.commit()
        flash("Booking cancelled. Reserved availability has been released.","success")
    else:
        flash("This booking cannot be cancelled.","info")
    return redirect(url_for("bookings.listing"))

@bp.get("/admin")
@admin_required
def admin_dashboard():
    """Simple staff overview; catalog price editing stays in its own module."""
    db=get_db()
    stats=db.execute("""SELECT COUNT(*) AS total,
        COALESCE(SUM(status='Confirmed'),0) AS confirmed,
        COALESCE(SUM(CASE WHEN status='Confirmed' THEN total_price ELSE 0 END),0) AS revenue
        FROM bookings""").fetchone()
    customers=db.execute("SELECT COUNT(*) FROM users WHERE role='customer'").fetchone()[0]
    rows=db.execute("""SELECT b.*,u.name FROM bookings b JOIN users u ON b.user_id=u.id
        ORDER BY b.id DESC""").fetchall()
    tours=db.execute("SELECT * FROM tours ORDER BY id").fetchall()
    hotels=db.execute("SELECT * FROM hotels ORDER BY id").fetchall()
    flights=db.execute("SELECT * FROM flights ORDER BY id").fetchall()
    return render_template("admin/dashboard.html",stats=stats,customers=customers,rows=rows,tours=tours,hotels=hotels,flights=flights)

@bp.post("/admin/cancel/<int:booking_id>")
@admin_required
def admin_cancel(booking_id):
    db=get_db()
    db.execute("UPDATE bookings SET status='Cancelled' WHERE id=? AND status='Confirmed'",(booking_id,))
    db.commit()
    flash("Reservation status updated.","success")
    return redirect(url_for("bookings.admin_dashboard"))
