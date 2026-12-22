# NEXUS - Automotive & Car Rentals (Flask + MySQL)
# Run: python app.py  ->  http://127.0.0.1:5000
import os
import re
import time
from datetime import date, datetime, timedelta

import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

BASE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(BASE, "static")

app = Flask(__name__)
app.secret_key = os.environ.get("NEXUS_SECRET_KEY", "dev-secret-change-me")
app.config["MAX_CONTENT_LENGTH"] = 30 * 1024 * 1024  # uploads up to 30 MB

DB = dict(
    host=os.environ.get("NEXUS_DB_HOST", "localhost"),
    port=int(os.environ.get("NEXUS_DB_PORT") or "3306"),
    user=os.environ.get("NEXUS_DB_USER", "root"),
    password=os.environ.get("NEXUS_DB_PASSWORD", ""),
    database=os.environ.get("NEXUS_DB_NAME", "nexus_rental"),
)
if os.environ.get("NEXUS_DB_SSL", "").lower() in ("1", "true", "yes"):
    import certifi
    DB["ssl_ca"] = os.environ.get("NEXUS_DB_SSL_CA") or certifi.where()
    DB["ssl_verify_cert"] = True

BOOKING_STATUSES = ["Pending", "Confirmed", "Cancelled", "Completed"]
STATUS_COLORS = {"Pending": "#e8b13a", "Confirmed": "#2fbf71", "Cancelled": "#e1251b", "Completed": "#6b8cff"}
DELIVERY_AREAS = ["Satellite", "Bodakdev", "Vastrapur", "Navrangpura"]  # Ahmedabad only for now
CATEGORIES = ["Sports", "Luxury", "SUV", "MUV", "Off-road", "Sedan", "Hatchback", "Electric", "Hybrid"]
LICENCES = ["CC BY 4.0", "CC BY-NC 4.0", "CC BY-NC-SA 4.0", "CC0", "Own demo image"]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^[0-9]{10}$")
IMAGE_EXT = {"jpg", "jpeg", "png", "webp"}

# Configurator options (add-on prices in INR per day, sample values)
COLOURS = [("Black", 0, "#0b0b0d"), ("Silver", 1200, "#c9ccd1"), ("Navy blue", 1200, "#1f3a78"), ("Racing red", 1500, "#b4212a"), ("Gold", 2000, "#d4af37")]
WHEELS = [("Standard", 0), ("Sport", 2500), ("Forged", 6500), ("Classic", 3500)]
# Camera keyframes for scroll: (theta deg, phi deg, radius %)
CINE_KEYS = [(-35, 78, 100), (-95, 84, 96), (-150, 80, 100), (-200, 76, 104)]


@app.template_filter("inr")
def inr(value):
    return f"₹{float(value):,.0f}"


def query(sql, params=(), one=False, commit=False):
    conn = mysql.connector.connect(**DB)
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        if commit:
            conn.commit()
            return cur.lastrowid
        return cur.fetchone() if one else cur.fetchall()
    finally:
        cur.close()
        conn.close()


def allowed(role):
    if session.get("role") != role:
        flash("Please log in with the right account to continue.", "error")
        return False
    return True


def to_rate(value):
    try:
        rate = float(value)
        return rate if rate > 0 else None
    except (TypeError, ValueError):
        return None


def set_status(booking_id, status):
    query("UPDATE Booking SET Booking_Status=%s WHERE Booking_ID=%s", (status, booking_id), commit=True)
    if status == "Cancelled":
        # A paid booking that gets cancelled is marked as refunded (demo only)
        query("UPDATE Payment SET Payment_Status='Refunded' WHERE Booking_ID=%s AND Payment_Status='Paid'",
              (booking_id,), commit=True)


def save_upload(file_storage, folder, name_stub, exts, must_be_glb=False):
    """Save an uploaded file under static/<folder>. Returns the path relative to static/, or None."""
    if not file_storage or not file_storage.filename:
        return None
    ext = file_storage.filename.rsplit(".", 1)[-1].lower() if "." in file_storage.filename else ""
    if ext not in exts:
        raise ValueError(f"File type .{ext} is not allowed here.")
    data_head = file_storage.stream.read(4)
    file_storage.stream.seek(0)
    if must_be_glb and data_head != b"glTF":
        raise ValueError("The 3D file is not a valid GLB model.")
    dest_dir = os.path.join(STATIC, folder)
    os.makedirs(dest_dir, exist_ok=True)
    fname = secure_filename(f"{name_stub}.{ext}")
    file_storage.save(os.path.join(dest_dir, fname))
    return f"{folder}/{fname}"


def car_view(r):
    """A car row as the templates use it."""
    return r


def model_spec(r):
    """3D details for a car, or None if it has no 3D model."""
    if not r.get("Model_File"):
        return None
    return {
        "file": r["Model_File"], "brand": r["Brand"], "order": r.get("Hero_Order") or 99,
        "tone": [r.get("Tone_A") or "#222222", r.get("Tone_B") or "#000000", r.get("Tone_Ink") or "#ffffff"],
        "engine": r.get("Engine") or "-", "engine_sub": r.get("Engine_Sub") or "",
        "power": r.get("Power") or "-", "speed": r.get("Top_Speed") or "-",
        "accel": r.get("Accel") or "-", "transmission": r.get("Transmission") or "-",
        "credit": {"title": r["Car_Name"] + " (" + r["Brand"] + ")", "author": r.get("Credit_Author") or "-",
                   "licence": r.get("Credit_Licence") or "-", "url": r.get("Credit_URL") or "#"},
    }


def image_url(r):
    """Static URL of the car's photo / snapshot, or None."""
    if r.get("Image_URL"):
        return url_for("static", filename=r["Image_URL"])
    return None


def gallery_for(car):
    """Photo URLs for the booking page gallery: all uploaded photos, or the card photo as a fallback."""
    rows = query("SELECT Image_URL FROM Car_Image WHERE Car_ID=%s ORDER BY Sort_Order, Image_ID", (car["Car_ID"],))
    urls = [url_for("static", filename=r["Image_URL"]) for r in rows]
    if not urls and car.get("Image_URL"):
        urls = [url_for("static", filename=car["Image_URL"])]
    return urls


def book_context(car):
    busy = query("SELECT Start_Date, End_Date FROM Booking WHERE Car_ID=%s AND Booking_Status<>'Cancelled' "
                 "AND End_Date>=%s ORDER BY Start_Date", (car["Car_ID"], date.today()))
    similar = query("SELECT * FROM Car WHERE Is_Active=1 AND Car_ID<>%s "
                    "ORDER BY (Category=%s) DESC, Daily_Rate LIMIT 3", (car["Car_ID"], car["Category"]))
    busy_ranges = [[b["Start_Date"].isoformat(), b["End_Date"].isoformat()] for b in busy]
    return dict(car=car, gallery=gallery_for(car), busy=busy, spec=model_spec(car),
                today=date.today().isoformat(), busy_ranges=busy_ranges, similar=similar,
                delivery_areas=DELIVERY_AREAS)


def save_gallery(car_id, files):
    """Save every uploaded photo for the car into the Car_Image table."""
    n = 0
    for fs in files:
        if not fs or not fs.filename:
            continue
        n += 1
        stub = f"car-{car_id}-{int(time.time() * 1000)}-{n}"
        path = save_upload(fs, "img/cars/uploads", stub, IMAGE_EXT)
        query("INSERT INTO Car_Image (Car_ID, Image_URL, Sort_Order) VALUES (%s,%s,%s)", (car_id, path, n), commit=True)


@app.context_processor
def inject_palette():
    """Items for the Ctrl+K command palette, based on the logged-in role."""
    items = [
        {"label": "Home", "url": url_for("home"), "group": "Pages"},
        {"label": "Fleet", "url": url_for("fleet"), "group": "Pages"},
        {"label": "Services", "url": url_for("services"), "group": "Pages"},
        {"label": "About", "url": url_for("about"), "group": "Pages"},
        {"label": "Contact", "url": url_for("contact"), "group": "Pages"},
    ]
    role = session.get("role")
    if role == "customer":
        items.append({"label": "My bookings", "url": url_for("my_bookings"), "group": "Account"})
        items.append({"label": "Logout", "url": url_for("logout"), "group": "Account"})
    elif role == "admin":
        items += [
            {"label": "Dashboard", "url": url_for("admin"), "group": "Admin"},
            {"label": "Bookings", "url": url_for("admin_bookings"), "group": "Admin"},
            {"label": "Customers", "url": url_for("customers"), "group": "Admin"},
            {"label": "Cars", "url": url_for("admin_cars"), "group": "Admin"},
            {"label": "Logout", "url": url_for("logout"), "group": "Account"},
        ]
    else:
        items += [
            {"label": "Login", "url": url_for("login"), "group": "Account"},
            {"label": "Register", "url": url_for("register"), "group": "Account"},
        ]
    try:
        for c in query("SELECT Car_ID, Car_Name, Brand, Category FROM Car WHERE Is_Active=1 ORDER BY Car_Name"):
            items.append({"label": f"{c['Car_Name']} · {c['Brand']}", "url": url_for("model", car_id=c["Car_ID"]),
                          "group": "Cars", "hint": c["Category"]})
            if role == "customer":
                items.append({"label": f"Book {c['Car_Name']}", "url": url_for("book", car_id=c["Car_ID"]),
                              "group": "Cars", "hint": "Booking"})
    except Exception:
        pass  # database unreachable: the palette still shows the pages
    return {"palette": items}


# ---------- Public pages ----------

@app.route("/")
def home():
    rows = query("SELECT * FROM Car WHERE Is_Active=1 ORDER BY Daily_Rate")
    hero = query("SELECT * FROM Car WHERE Is_Active=1 AND Show_In_Hero=1 AND Model_File IS NOT NULL "
                 "ORDER BY Hero_Order, Car_ID")
    chapters = []
    for r in hero:
        spec = model_spec(r)
        chapters.append({"id": r["Car_ID"], "name": r["Car_Name"], "rate": float(r["Daily_Rate"]),
                         "spec": spec, "image": image_url(r)})
    # the ring uses the same hero cars; each shows its photo, or its 3D snapshot
    ring = []
    for c in chapters:
        sp = c["spec"]
        ring.append({
            "name": c["name"], "brand": sp["brand"], "rate": c["rate"], "tone": sp["tone"],
            "img": c["image"] or url_for("static", filename="img/cars/porsche-911-gt3-rs.webp"),
            "engine": sp["engine"], "engine_sub": sp["engine_sub"], "power": sp["power"],
            "speed": sp["speed"], "accel": sp["accel"],
            "cfg_url": url_for("model", car_id=c["id"]), "book_url": url_for("book", car_id=c["id"]),
        })
    brands = sorted({r["Brand"] for r in rows})
    model_ids = {r["Car_ID"] for r in rows if r.get("Model_File")}
    return render_template(
        "home.html",
        chapters=chapters, ring=ring, cine_keys=CINE_KEYS,
        fleet_size=len(rows), rail_cars=rows, model_ids=model_ids, brands=brands,
    )


@app.route("/fleet")
def fleet():
    cat = request.args.get("cat", "").strip()
    rows = query("SELECT * FROM Car WHERE Is_Active=1 ORDER BY Category, Daily_Rate")
    categories = query("SELECT DISTINCT Category FROM Car WHERE Is_Active=1 ORDER BY Category")
    model_ids = {r["Car_ID"] for r in rows if r.get("Model_File")}
    groups = None
    cars = rows
    if cat:
        cars = [r for r in rows if r["Category"] == cat]
    else:
        # collections: one group per category
        groups = []
        for r in rows:
            if not groups or groups[-1]["name"] != r["Category"]:
                groups.append({"name": r["Category"], "cars": []})
            groups[-1]["cars"].append(r)
    return render_template("fleet.html", cars=cars, groups=groups, categories=categories,
                           cat=cat, model_ids=model_ids)


@app.route("/services")
def services():
    return render_template("services.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if not name:
            flash("Please enter your name.", "error")
        else:
            flash(f"Thank you {name}. A concierge will contact you shortly. (Demo: request is not stored.)", "success")
            return redirect(url_for("contact"))
    cars = query("SELECT Car_Name FROM Car WHERE Is_Active=1 ORDER BY Car_Name")
    return render_template("contact.html", cars=cars)


# ---------- Accounts ----------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        if not name or not EMAIL_RE.match(email):
            flash("Please enter your name and a valid email.", "error")
        elif not PHONE_RE.match(phone):
            flash("Phone number must be 10 digits.", "error")
        elif len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
        elif query("SELECT 1 FROM Customer WHERE Email=%s", (email,), one=True):
            flash("This email is already registered.", "error")
        else:
            query("INSERT INTO Customer (Name, Email, Phone, Password_Hash) VALUES (%s,%s,%s,%s)",
                  (name, email, phone, generate_password_hash(password)), commit=True)
            flash("Account created. Please log in.", "success")
            return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form.get("user", "").strip()
        password = request.form.get("password", "")
        admin = query("SELECT * FROM Admin WHERE Username=%s", (user,), one=True)
        if admin and check_password_hash(admin["Password_Hash"], password):
            session.clear()
            session.update(role="admin", name=admin["Username"])
            return redirect(url_for("admin"))
        cust = query("SELECT * FROM Customer WHERE Email=%s", (user.lower(),), one=True)
        if cust and check_password_hash(cust["Password_Hash"], password):
            session.clear()
            session.update(role="customer", name=cust["Name"], customer_id=cust["Customer_ID"])
            return redirect(url_for("fleet"))
        flash("Wrong username/email or password.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("home"))


# ---------- Customer ----------

@app.route("/model/<int:car_id>")
def model(car_id):
    car = query("SELECT * FROM Car WHERE Car_ID=%s AND Is_Active=1", (car_id,), one=True)
    if not car:
        flash("This car is not available.", "error")
        return redirect(url_for("fleet"))
    spec = model_spec(car)
    opts = query("SELECT * FROM Car_Option WHERE Car_ID=%s ORDER BY Kind, Option_ID", (car_id,))
    colours = [(o["Name"], float(o["Add_Price"]), o["Hex"] or "#8c8c8c") for o in opts if o["Kind"] == "colour"]
    wheels = [(o["Name"], float(o["Add_Price"])) for o in opts if o["Kind"] == "wheel"]
    # no admin options yet: show a single "standard" choice, never made-up colours
    if not colours:
        colours = [("Standard", 0.0, "#8c8c8c")]
    if not wheels:
        wheels = [("Standard", 0.0)]
    return render_template("model.html", car=car, spec=spec, colours=colours, wheels=wheels,
                           cine_keys=CINE_KEYS, poster=image_url(car), today=date.today().isoformat())


@app.route("/credits")
def credits():
    rows = query("SELECT * FROM Car WHERE Model_File IS NOT NULL AND Credit_Author IS NOT NULL ORDER BY Car_Name")
    items = [model_spec(r) for r in rows]
    return render_template("credits.html", items=items)


@app.route("/book/<int:car_id>", methods=["GET", "POST"])
def book(car_id):
    if not allowed("customer"):
        return redirect(url_for("login"))
    car = query("SELECT * FROM Car WHERE Car_ID=%s AND Is_Active=1", (car_id,), one=True)
    if not car:
        flash("This car is not available.", "error")
        return redirect(url_for("fleet"))
    if request.method == "POST":
        try:
            start = datetime.strptime(request.form.get("start", ""), "%Y-%m-%d").date()
            end = datetime.strptime(request.form.get("end", ""), "%Y-%m-%d").date()
        except ValueError:
            flash("Please enter valid dates.", "error")
            return render_template("book.html", **book_context(car))
        delivery = request.form.get("delivery", "pickup")
        area = (request.form.get("area") or "").strip()
        if delivery == "delivery" and area not in DELIVERY_AREAS:
            flash("Delivery is available in these Ahmedabad areas only. Other cities: coming soon.", "error")
            return render_template("book.html", **book_context(car))
        if delivery != "delivery":
            delivery, area = "pickup", None
        if start < date.today():
            flash("Start date cannot be in the past.", "error")
        elif end < start:
            flash("End date cannot be before the start date.", "error")
        elif query("SELECT 1 FROM Booking WHERE Car_ID=%s AND Booking_Status<>'Cancelled' "
                   "AND Start_Date<=%s AND End_Date>=%s", (car_id, end, start), one=True):
            flash("This car is already booked for those dates.", "error")
        else:
            days = (end - start).days + 1  # start and end day both count
            total = days * float(car["Daily_Rate"])
            query("INSERT INTO Booking (Customer_ID, Car_ID, Start_Date, End_Date, Total_Amount, Delivery_Type, Delivery_Area) "
                  "VALUES (%s,%s,%s,%s,%s,%s,%s)", (session["customer_id"], car_id, start, end, total, delivery, area), commit=True)
            flash(f"Booking confirmed: {days} day(s), total ₹{total:,.0f}.", "success")
            return redirect(url_for("my_bookings"))
    return render_template("book.html", **book_context(car))


@app.route("/my-bookings")
def my_bookings():
    if not allowed("customer"):
        return redirect(url_for("login"))
    rows = query("""SELECT b.Booking_ID, b.Start_Date, b.End_Date, b.Total_Amount, b.Booking_Status,
                           car.Car_Name, p.Payment_Status, b.Delivery_Type, b.Delivery_Area
                    FROM Booking b
                    JOIN Car car ON car.Car_ID = b.Car_ID
                    LEFT JOIN Payment p ON p.Booking_ID = b.Booking_ID
                    WHERE b.Customer_ID = %s
                    ORDER BY b.Start_Date DESC""", (session["customer_id"],))
    return render_template("my_bookings.html", bookings=rows)


@app.route("/pay/<int:booking_id>", methods=["POST"])
def pay(booking_id):
    if not allowed("customer"):
        return redirect(url_for("login"))
    b = query("SELECT * FROM Booking WHERE Booking_ID=%s AND Customer_ID=%s",
              (booking_id, session["customer_id"]), one=True)
    if not b or b["Booking_Status"] == "Cancelled":
        flash("This booking cannot be paid.", "error")
    else:
        query("""INSERT INTO Payment (Booking_ID, Amount, Payment_Date, Payment_Status)
                 VALUES (%s,%s,%s,'Paid')
                 ON DUPLICATE KEY UPDATE Payment_Status='Paid', Payment_Date=VALUES(Payment_Date)""",
              (booking_id, b["Total_Amount"], date.today()), commit=True)
        flash("Payment successful (demo). No real money was charged.", "success")
    return redirect(url_for("my_bookings"))


@app.route("/cancel/<int:booking_id>", methods=["POST"])
def cancel(booking_id):
    if not allowed("customer"):
        return redirect(url_for("login"))
    b = query("SELECT Booking_Status FROM Booking WHERE Booking_ID=%s AND Customer_ID=%s",
              (booking_id, session["customer_id"]), one=True)
    if not b or b["Booking_Status"] not in ("Pending", "Confirmed"):
        flash("This booking cannot be cancelled.", "error")
    else:
        set_status(booking_id, "Cancelled")
        flash("Booking cancelled. The dates are free again.", "success")
    return redirect(url_for("my_bookings"))


# ---------- Admin ----------

@app.route("/admin")
def admin():
    if not allowed("admin"):
        return redirect(url_for("login"))
    today = date.today()
    window_end = today + timedelta(days=13)
    fleet_count = query("SELECT COUNT(*) AS n FROM Car WHERE Is_Active=1", one=True)["n"] or 1
    kpi = {
        "total": query("SELECT COUNT(*) AS n FROM Booking", one=True)["n"],
        "active": query("SELECT COUNT(*) AS n FROM Booking WHERE %s BETWEEN Start_Date AND End_Date "
                        "AND Booking_Status<>'Cancelled'", (today,), one=True)["n"],
        "revenue": query("SELECT COALESCE(SUM(Amount),0) AS s FROM Payment WHERE Payment_Status='Paid'", one=True)["s"],
        "customers": query("SELECT COUNT(*) AS n FROM Customer", one=True)["n"],
    }
    active_rows = query("SELECT Start_Date, End_Date FROM Booking WHERE Booking_Status<>'Cancelled' "
                        "AND End_Date>=%s AND Start_Date<=%s", (today, window_end))
    days = []
    for i in range(14):
        d = today + timedelta(days=i)
        count = sum(1 for r in active_rows if r["Start_Date"] <= d <= r["End_Date"])
        pct = min(100, round(count / fleet_count * 100))
        days.append({"label": d.strftime("%d %b"), "count": count, "pct": max(pct, 4)})
    status_rows = query("SELECT Booking_Status, COUNT(*) AS n FROM Booking GROUP BY Booking_Status")
    status_total = sum(r["n"] for r in status_rows) or 1
    stops, status_list, start = [], [], 0.0
    for r in status_rows:
        pct = r["n"] / status_total * 100
        color = STATUS_COLORS.get(r["Booking_Status"], "#777")
        stops.append(f"{color} {start:.1f}% {start + pct:.1f}%")
        status_list.append({"name": r["Booking_Status"], "n": r["n"], "pct": round(pct), "color": color})
        start += pct
    donut = "conic-gradient(" + ", ".join(stops) + ")" if stops else "conic-gradient(#e3ded3 0% 100%)"
    revenue = query("""SELECT car.Car_Name, COALESCE(SUM(p.Amount), 0) AS revenue
                       FROM Car car
                       LEFT JOIN Booking b ON b.Car_ID = car.Car_ID
                       LEFT JOIN Payment p ON p.Booking_ID = b.Booking_ID AND p.Payment_Status = 'Paid'
                       GROUP BY car.Car_ID, car.Car_Name
                       ORDER BY revenue DESC""")
    top = max([float(r["revenue"]) for r in revenue] + [1.0])
    for r in revenue:
        r["pct"] = round(float(r["revenue"]) / top * 100)
    recent = query("""SELECT b.Booking_ID, c.Name AS Customer, car.Car_Name, b.Start_Date, b.End_Date, b.Booking_Status
                      FROM Booking b
                      JOIN Customer c ON c.Customer_ID = b.Customer_ID
                      JOIN Car car ON car.Car_ID = b.Car_ID
                      ORDER BY b.Booking_ID DESC LIMIT 6""")
    return render_template("admin_dashboard.html", today=today.strftime("%d %B %Y"), kpi=kpi, days=days,
                           status_list=status_list, donut=donut, revenue=revenue, recent=recent)


@app.route("/admin/bookings")
def admin_bookings():
    if not allowed("admin"):
        return redirect(url_for("login"))
    day = request.args.get("date", "").strip()
    sql = """SELECT b.Booking_ID, b.Start_Date, b.End_Date, b.Total_Amount, b.Booking_Status,
                    c.Name AS Customer, car.Car_Name, p.Payment_Status, b.Delivery_Type, b.Delivery_Area
             FROM Booking b
             JOIN Customer c ON c.Customer_ID = b.Customer_ID
             JOIN Car car ON car.Car_ID = b.Car_ID
             LEFT JOIN Payment p ON p.Booking_ID = b.Booking_ID"""
    params = []
    if day:
        try:
            day_date = datetime.strptime(day, "%Y-%m-%d").date()
            sql += " WHERE %s BETWEEN b.Start_Date AND b.End_Date AND b.Booking_Status<>'Cancelled'"
            params.append(day_date)
        except ValueError:
            flash("Please enter a valid date.", "error")
            day = ""
    sql += " ORDER BY b.Start_Date"
    return render_template("admin_bookings.html", bookings=query(sql, tuple(params)),
                           statuses=BOOKING_STATUSES, day=day)


@app.route("/admin/booking/<int:booking_id>/status", methods=["POST"])
def update_status(booking_id):
    if not allowed("admin"):
        return redirect(url_for("login"))
    status = request.form.get("status", "")
    if status not in BOOKING_STATUSES:
        flash("That status is not valid.", "error")
    else:
        set_status(booking_id, status)
        flash(f"Booking #{booking_id} is now {status}.", "success")
    return redirect(url_for("admin_bookings"))


@app.route("/admin/customers")
def customers():
    if not allowed("admin"):
        return redirect(url_for("login"))
    rows = query("""SELECT c.Customer_ID, c.Name, c.Email, c.Phone, COUNT(b.Booking_ID) AS Bookings
                    FROM Customer c
                    LEFT JOIN Booking b ON b.Customer_ID = c.Customer_ID
                    GROUP BY c.Customer_ID, c.Name, c.Email, c.Phone
                    ORDER BY c.Name""")
    return render_template("customers.html", customers=rows)


def car_fields(form):
    """Read the optional 3D and colour fields from the admin form."""
    def num(v):
        try:
            return int(v)
        except (TypeError, ValueError):
            return 99
    tone = lambda key: (form.get(key) or "").strip() or None
    return {
        "Show_In_Hero": 1 if form.get("show_in_hero") == "1" else 0,
        "Hero_Order": num(form.get("hero_order")),
        "Engine": (form.get("engine") or "").strip() or None,
        "Engine_Sub": (form.get("engine_sub") or "").strip() or None,
        "Power": (form.get("power") or "").strip() or None,
        "Top_Speed": (form.get("top_speed") or "").strip() or None,
        "Accel": (form.get("accel") or "").strip() or None,
        "Transmission": (form.get("transmission") or "").strip() or None,
        "Tone_A": tone("tone_a"), "Tone_B": tone("tone_b"), "Tone_Ink": tone("tone_ink"),
        "Credit_Author": (form.get("credit_author") or "").strip() or None,
        "Credit_Licence": (form.get("credit_licence") or "").strip() or None,
        "Credit_URL": (form.get("credit_url") or "").strip() or None,
    }


def apply_uploads(car_id, form, files):
    """Save an optional photo and optional GLB model for a car. Returns a dict of columns to set."""
    cols = {}
    img = save_upload(files.get("image"), "img/cars/uploads", f"car-{car_id}", IMAGE_EXT)
    if img:
        cols["Image_URL"] = img
    mdl = save_upload(files.get("model"), "models", f"car-{car_id}", {"glb"}, must_be_glb=True)
    if mdl:
        cols["Model_File"] = mdl.split("/", 1)[1]  # models are stored directly in static/models
    return cols


def write_car(sql_set, values, car_id):
    query("UPDATE Car SET " + ", ".join(f"{k}=%s" for k in sql_set) + " WHERE Car_ID=%s",
          tuple(sql_set.values()) + (car_id,), commit=True)


@app.route("/admin/cars")
def admin_cars():
    if not allowed("admin"):
        return redirect(url_for("login"))
    rows = query("SELECT * FROM Car ORDER BY Category, Car_ID")
    options = {}
    for o in query("SELECT * FROM Car_Option ORDER BY Kind, Option_ID"):
        options.setdefault(o["Car_ID"], []).append(o)
    return render_template("admin_cars.html", cars=rows, categories=CATEGORIES, licences=LICENCES, options=options)


@app.route("/admin/cars/add", methods=["POST"])
def admin_add_car():
    if not allowed("admin"):
        return redirect(url_for("login"))
    f = request.form
    name = f.get("car_name", "").strip()
    brand = f.get("brand", "").strip()
    category = f.get("category", "")
    rate = to_rate(f.get("daily_rate"))
    if not (name and brand and rate) or category not in CATEGORIES:
        flash("Fill in name, brand, a category from the list, and a rate above 0.", "error")
        return redirect(url_for("admin_cars"))
    try:
        car_id = query("INSERT INTO Car (Car_Name, Brand, Category, Daily_Rate, Is_Active) VALUES (%s,%s,%s,%s,1)",
                       (name, brand, category, rate), commit=True)
        cols = car_fields(f)
        cols.update(apply_uploads(car_id, f, request.files))
        write_car(cols, None, car_id)
        save_gallery(car_id, request.files.getlist("images"))
        flash(f"{name} added to the {category} collection.", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("admin_cars"))


@app.route("/admin/cars/<int:car_id>/update", methods=["POST"])
def admin_update_car(car_id):
    if not allowed("admin"):
        return redirect(url_for("login"))
    f = request.form
    rate = to_rate(f.get("daily_rate"))
    category = f.get("category", "")
    if not rate or category not in CATEGORIES:
        flash("Rate must be above 0, and the category must be from the list.", "error")
        return redirect(url_for("admin_cars"))
    cols = {"Daily_Rate": rate, "Category": category,
            "Is_Active": 1 if f.get("active") == "1" else 0,
            "Show_In_Hero": 1 if f.get("show_in_hero") == "1" else 0,
            "Hero_Order": car_fields(f)["Hero_Order"]}
    try:
        cols.update(apply_uploads(car_id, f, request.files))
        write_car(cols, None, car_id)
        save_gallery(car_id, request.files.getlist("images"))
        flash("Car updated.", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("admin_cars"))


@app.route("/admin/cars/<int:car_id>/option/add", methods=["POST"])
def admin_add_option(car_id):
    if not allowed("admin"):
        return redirect(url_for("login"))
    kind = request.form.get("kind", "")
    name = request.form.get("name", "").strip()
    hex_val = (request.form.get("hex") or "").strip()
    try:
        price = max(0.0, float(request.form.get("add_price") or 0))
    except ValueError:
        price = 0.0
    if kind not in ("colour", "wheel") or not name:
        flash("Choose colour or wheel and give it a name.", "error")
    elif kind == "colour" and not re.match(r"^#[0-9a-fA-F]{6}$", hex_val):
        flash("Pick a colour.", "error")
    else:
        query("INSERT INTO Car_Option (Car_ID, Kind, Name, Hex, Add_Price) VALUES (%s,%s,%s,%s,%s)",
              (car_id, kind, name, hex_val if kind == "colour" else None, price), commit=True)
        flash(f"{name} added to the configurator.", "success")
    return redirect(url_for("admin_cars"))


@app.route("/admin/options/<int:option_id>/delete", methods=["POST"])
def admin_delete_option(option_id):
    if not allowed("admin"):
        return redirect(url_for("login"))
    query("DELETE FROM Car_Option WHERE Option_ID=%s", (option_id,), commit=True)
    flash("Option removed.", "success")
    return redirect(url_for("admin_cars"))


if __name__ == "__main__":
    app.run(
        debug=os.environ.get("FLASK_DEBUG", "1") == "1",
        host="0.0.0.0" if os.environ.get("PORT") else "127.0.0.1",
        port=int(os.environ.get("PORT") or "5000"),
    )
