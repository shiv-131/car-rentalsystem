# ---------------- User: View All Cars & Availability ----------------

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from datetime import datetime
from car_rental.extensions.db import get_db, get_cursor
from car_rental.extensions.security import generate_password_hash, check_password_hash
from flask import session
import random
import smtplib
from email.mime.text import MIMEText
from email.message import EmailMessage
from car_rental.mail_config import MAIL_USERNAME, MAIL_PASSWORD, MAIL_DEFAULT_SENDER, MAIL_SERVER, MAIL_PORT
import logging

main = Blueprint('main', __name__)

# Configure logging
logging.basicConfig(level=logging.DEBUG, filename='email_debug.log', filemode='a', format='%(asctime)s - %(levelname)s - %(message)s')

def get_db_cursor():
    db = get_db()
    cursor = get_cursor(db)
    return db, cursor

# ---------------- Home ----------------
@main.route("/")
def home():
    db, cursor = get_db_cursor()
    cursor.execute("SELECT * FROM cars ORDER BY id DESC")
    cars = cursor.fetchall()
    db.close()
    return render_template("index.html", cars=cars)


# ---------------- about_us ----------------

@main.route("/about_us")
def about_us():
    return render_template("about_us.html")


# ---------------- contact ----------------

@main.route("/contact")
def contact():
    return render_template("contact.html")



# ---------------- Register ----------------
@main.route("/register", methods=["GET", "POST"])
def register():
    db, cursor = get_db_cursor()
    if request.method == "POST":
        name = request.form.get("name", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        phone = request.form.get("phone", "")
        address = request.form.get("address", "")

        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        existing_user = cursor.fetchone()

        if existing_user:
            flash("Email already registered!", "danger")
            db.close()
            return redirect(url_for("main.register"))

        hashed_password = generate_password_hash(password)
        cursor.execute(
            "INSERT INTO users (name, email, password, phone, address, is_admin) VALUES (%s, %s, %s, %s, %s, %s)",
            (name, email, hashed_password, phone, address, 0),
        )
        db.commit()

        # Generate and send OTP
        otp = random.randint(100000, 999999)
        session['otp'] = otp
        session['otp_email'] = email

        try:
            msg = MIMEText(f"Your OTP for verification is: {otp}")
            msg['Subject'] = "OTP Verification"
            msg['From'] = MAIL_DEFAULT_SENDER
            msg['To'] = email

            with smtplib.SMTP(MAIL_SERVER, MAIL_PORT) as server:
                server.starttls()
                server.login(MAIL_USERNAME, MAIL_PASSWORD)
                server.sendmail(MAIL_DEFAULT_SENDER, email, msg.as_string())

            flash("OTP sent successfully to your email.", "success")
        except Exception as e:
            flash(f"Failed to send OTP: {str(e)}", "danger")
            db.close()
            return redirect(url_for("main.register"))

        # Redirect to verify OTP page
        db.close()
        return redirect(url_for("main.verify_otp"))

    db.close()
    return render_template("register.html")

# ---------------- Login ----------------
@main.route("/login", methods=["GET", "POST"])
def login():
    db, cursor = get_db_cursor()
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["name"]
            session["is_admin"] = user["is_admin"]

            flash("Login successful!", "success")

            db.close()
            if user["is_admin"]:
                return redirect(url_for("main.admin_dashboard"))
            else:
                return redirect(url_for("main.view_cars"))  # Redirect to available cars page
        else:
            flash("Invalid email or password", "danger")
    db.close()
    return render_template("login.html")

# ---------------- User Dashboard & Bookings ----------------

@main.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        flash("Please login first!", "danger")
        return redirect(url_for("main.login"))
    db, cursor = get_db_cursor()
    cursor.execute("SELECT * FROM users WHERE id=%s", (session["user_id"],))
    user = cursor.fetchone()
    cursor.execute("""
        SELECT b.id, b.start_date, b.end_date, b.total_price, b.status, c.car_name, c.brand, c.model, c.deposit, c.image_url, c.fuel_type, c.average_per_km
        FROM bookings b
        JOIN cars c ON b.car_id = c.id
        WHERE b.user_id = %s
        ORDER BY b.start_date DESC
    """, (session["user_id"],))
    bookings = cursor.fetchall()
    db.close()
    return render_template("dashboard.html", user=user, bookings=bookings)



# ---------------- User: View All Cars & Availability ----------------
@main.route("/cars")
def view_cars():
    if "user_id" not in session:
        flash("Please login first!", "danger")
        return redirect(url_for("main.login"))
    db, cursor = get_db_cursor()
    # Get all cars
    cursor.execute("SELECT id, car_name, brand, model, price_per_day, deposit, fuel_type, image_url, average_per_km FROM cars")
    all_cars = cursor.fetchall()
    # Get all car IDs that are currently booked and not yet returned (status is 'Booked')
    cursor.execute("SELECT car_id FROM bookings WHERE status='Booked'")
    booked_ids = {row['car_id'] for row in cursor.fetchall()}
    # Only show cars that are not currently booked
    available_cars = [car for car in all_cars if car['id'] not in booked_ids]
    db.close()
    return render_template("user_cars.html", cars=available_cars)

# ---------------- Car Booking (User) ----------------
@main.route("/book", methods=["GET", "POST"])
def book_car():
    if "user_id" not in session:
        flash("Please login first!", "danger")
        return redirect(url_for("main.login"))
    db, cursor = get_db_cursor()
    if request.method == "POST":
        car_id = request.form.get("car_id", "")
        start_date = request.form.get("start_date_time", "")
        end_date = request.form.get("end_date_time", "")
        dob = request.form.get("dob", "")
        license_no = request.form.get("license_no", "")
        adhar_card = request.form.get("adhar_card", "")
        cursor.execute("SELECT car_name, brand, model, price_per_day, deposit FROM cars WHERE id=%s", (car_id,))
        car = cursor.fetchone()
        if not car:
            flash("Car not found!", "danger")
            db.close()
            return redirect(url_for("main.book_car"))

        # Validate date inputs
        if not start_date or not end_date:
            flash("Start date and end date are required.", "danger")
            db.close()
            return redirect(url_for("main.book_car"))

        try:
            d1 = datetime.strptime(start_date, "%Y-%m-%dT%H:%M")
            d2 = datetime.strptime(end_date, "%Y-%m-%dT%H:%M")
        except ValueError:
            flash("Invalid date format. Please use YYYY-MM-DDTHH:MM.", "danger")
            db.close()
            return redirect(url_for("main.book_car"))

        days = (d2 - d1).days + 1
        if days <= 0:
            flash("End date must be after start date!", "danger")
            db.close()
            return redirect(url_for("main.book_car"))
        total_price = days * car["price_per_day"]
        deposit = car["deposit"]
        cursor.execute(
            "INSERT INTO bookings (user_id, car_id, start_date, end_date, total_price, status) VALUES (%s, %s, %s, %s, %s, %s)",
            (session["user_id"], car_id, start_date, end_date, total_price, "Booked")
        )
        db.commit()

        # Fetch user email
        cursor.execute("SELECT email FROM users WHERE id=%s", (session["user_id"],))
        user = cursor.fetchone()

        # Send booking confirmation email
        try:
            msg = EmailMessage()
            msg.set_content(f"Your booking for {car['car_name']} ({car['brand']} {car['model']}) has been confirmed.\n\nDetails:\nStart Date: {start_date}\nEnd Date: {end_date}\nTotal Price: ₹{total_price}\nDeposit: ₹{deposit}\n\nThank you for choosing GoCar!")
            msg['Subject'] = "Booking Confirmation"
            msg['From'] = MAIL_DEFAULT_SENDER
            msg['To'] = user['email']

            with smtplib.SMTP(MAIL_SERVER, MAIL_PORT) as server:
                server.starttls()
                server.login(MAIL_USERNAME, MAIL_PASSWORD)
                server.send_message(msg)

            flash("Booking confirmation email sent successfully.", "success")
        except Exception as e:
            logging.error(f"Failed to send booking confirmation email: {str(e)}")
            flash(f"Failed to send booking confirmation email: {str(e)}", "danger")

        db.close()
        flash(f"Booking successful! Total price: ₹{total_price}, Deposit: ₹{deposit}", "success")
        return redirect(url_for("main.dashboard"))
    # Only show cars that are not currently booked
    cursor.execute("SELECT * FROM cars")
    all_cars = cursor.fetchall()
    cursor.execute("SELECT car_id FROM bookings WHERE status='Booked'")
    booked_ids = {row['car_id'] for row in cursor.fetchall()}
    available_cars = [car for car in all_cars if car['id'] not in booked_ids]
    db.close()
    return render_template("car_booking.html", cars=available_cars)

# ---------------- Cancel Booking (User) ----------------
@main.route("/cancel_booking/<int:booking_id>")
def cancel_booking(booking_id):
    if "user_id" not in session:
        flash("Please login first!", "danger")
        return redirect(url_for("main.login"))
    db, cursor = get_db_cursor()
    cursor.execute("SELECT * FROM bookings WHERE id=%s AND user_id=%s", (booking_id, session["user_id"]))
    booking = cursor.fetchone()
    if not booking:
        flash("Booking not found!", "danger")
        db.close()
        return redirect(url_for("main.dashboard"))
    cursor.execute("UPDATE bookings SET status='Cancelled' WHERE id=%s", (booking_id,))
    db.commit()
    db.close()
    flash("Booking cancelled.", "info")
    return redirect(url_for("main.dashboard"))

# ---------------- Admin Dashboard ----------------
@main.route("/admin")
def admin_dashboard():
    if "user_id" not in session or not session.get("is_admin"):
        flash("Access denied! Admins only.", "danger")
        return redirect(url_for("main.login"))
    db, cursor = get_db_cursor()
    cursor.execute("SELECT id, car_name, brand, model, price_per_day, deposit, fuel_type, image_url, average_per_km FROM cars")
    cars = cursor.fetchall()
    db.close()
    return render_template("admin_dashboard.html", cars=cars)

# ---------------- Add Car ----------------
@main.route("/admin/add_car", methods=["POST"])
def add_car():
    if "user_id" not in session or not session.get("is_admin"):
        flash("Access denied!", "danger")
        return redirect(url_for("main.login"))
    db, cursor = get_db_cursor()
    car_name = request.form.get("car_name", "")
    brand = request.form.get("brand", "")
    model = request.form.get("model", "")
    price_per_day = request.form.get("price_per_day", "")
    deposit = request.form.get("deposit", "0.00")
    fuel_type = request.form.get("fuel_type", "Petrol")
    image_url = request.form.get("image_url", "")
    average_per_km = request.form.get("average_per_km", "")  # Added field
    cursor.execute(
        "INSERT INTO cars (car_name, brand, model, price_per_day, deposit, fuel_type, image_url, average_per_km) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
        (car_name, brand, model, price_per_day, deposit, fuel_type, image_url, average_per_km),
    )
    db.commit()
    db.close()
    flash("Car added successfully!", "success")
    return redirect(url_for("main.admin_dashboard"))

# ---------------- Delete Car ----------------
@main.route("/admin/delete_car/<int:car_id>")
def delete_car(car_id):
    if "user_id" not in session or not session.get("is_admin"):
        flash("Access denied!", "danger")
        return redirect(url_for("main.login"))
    db, cursor = get_db_cursor()
    cursor.execute("SELECT COUNT(*) as cnt FROM bookings WHERE car_id=%s", (car_id,))
    result = cursor.fetchone()
    if result and result["cnt"] > 0:
        flash("Cannot delete: This car has active or past bookings.", "danger")
        db.close()
        return redirect(url_for("main.admin_dashboard"))
    cursor.execute("DELETE FROM cars WHERE id=%s", (car_id,))
    db.commit()
    db.close()
    flash("Car deleted successfully!", "info")
    return redirect(url_for("main.admin_dashboard"))

# ---------------- Update Car ----------------
@main.route("/admin/update_car/<int:car_id>", methods=["GET", "POST"])
def update_car(car_id):
    if "user_id" not in session or not session.get("is_admin"):
        flash("Access denied! Admins only.", "danger")
        return redirect(url_for("main.login"))
    db, cursor = get_db_cursor()
    cursor.execute("SELECT * FROM cars WHERE id=%s", (car_id,))
    car = cursor.fetchone()
    if not car:
        flash("Car not found!", "danger")
        db.close()
        return redirect(url_for("main.admin_dashboard"))
    if request.method == "POST":
        car_name = request.form.get("car_name", "")
        brand = request.form.get("brand", "")
        model = request.form.get("model", "")
        price_per_day = request.form.get("price_per_day", "")
        deposit = request.form.get("deposit", "0.00")
        fuel_type = request.form.get("fuel_type", "Petrol")
        image_url = request.form.get("image_url", "")
        average_per_km = request.form.get("average_per_km", "")  # Added field
        cursor.execute(
            "UPDATE cars SET car_name=%s, brand=%s, model=%s, price_per_day=%s, deposit=%s, fuel_type=%s, image_url=%s, average_per_km=%s WHERE id=%s",
            (car_name, brand, model, price_per_day, deposit, fuel_type, image_url, average_per_km, car_id)
        )
        db.commit()
        db.close()
        flash("Car updated successfully!", "success")
        return redirect(url_for("main.admin_dashboard"))
    db.close()
    return render_template("update_car.html", car=car)


# ---------------- Admin Bookings Management ----------------
@main.route("/admin/bookings")
def admin_bookings():
    if "user_id" not in session or not session.get("is_admin"):
        flash("Access denied! Admins only.", "danger")
        return redirect(url_for("main.login"))
    db, cursor = get_db_cursor()
    cursor.execute("""
        SELECT b.*, u.name as user_name, c.car_name FROM bookings b
        JOIN users u ON b.user_id=u.id
        JOIN cars c ON b.car_id=c.id
        ORDER BY b.start_date DESC
    """)
    bookings = cursor.fetchall()
    db.close()
    return render_template("admin_bookings.html", bookings=bookings)

# ---------------- Logout ----------------
@main.route("/logout")
def logout():
    session.clear()
    flash("You have logged out successfully.", "info")
    return redirect(url_for("main.login"))

#----------------admin--------------------
def ensure_admin():
    db, cursor = get_db_cursor()
    cursor.execute("SELECT * FROM users WHERE email=%s", ("admin@example.com",))
    admin = cursor.fetchone()
    if not admin:
        hashed_password = generate_password_hash("admin123")
        cursor.execute("""
            INSERT INTO users (name, email, password, phone, address, license_no, dob, is_admin)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, ("Admin", "admin@example.com", hashed_password, "9999999999", "Admin HQ", "ADMIN123", "1990-01-01", 1))
        db.commit()
        print("Admin user created!")
    else:
        print("Admin user already exists.")
    db.close()

ensure_admin()

@main.route("/send_otp", methods=["POST"])
def send_otp():
    email = request.form.get("email")
    if not email:
        flash("Email is required to send OTP.", "danger")
        return redirect(url_for("main.register"))

    otp = random.randint(100000, 999999)  # Generate a 6-digit OTP
    session['otp'] = otp  # Store OTP in session
    session['otp_email'] = email

    # Send OTP via email
    try:
        msg = MIMEText(f"Your OTP for verification is: {otp}")
        msg['Subject'] = "OTP Verification"
        msg['From'] = MAIL_DEFAULT_SENDER
        msg['To'] = email

        with smtplib.SMTP(MAIL_SERVER, MAIL_PORT) as server:
            server.starttls()
            server.login(MAIL_USERNAME, MAIL_PASSWORD)
            server.sendmail(MAIL_DEFAULT_SENDER, email, msg.as_string())

        flash("OTP sent successfully to your email.", "success")
    except Exception as e:
        flash(f"Failed to send OTP: {str(e)}", "danger")
        return redirect(url_for("main.register"))

    return redirect(url_for("main.verify_otp"))

@main.route("/verify_otp", methods=["GET", "POST"])
def verify_otp():
    if request.method == "POST":
        user_otp = request.form.get("otp")
        if not user_otp:
            flash("Please enter the OTP.", "danger")
            return redirect(url_for("main.verify_otp"))

        if 'otp' in session and str(session['otp']) == user_otp:
            flash("OTP verified successfully!", "success")
            session.pop('otp', None)  # Clear OTP from session
            session.pop('otp_email', None)
            return redirect(url_for("main.login"))
        else:
            flash("Invalid OTP. Please try again.", "danger")

    return render_template("verify_otp.html")

# ---------------- Update Car Availability ----------------
@main.route("/update_car_availability")
def update_car_availability():
    db, cursor = get_db_cursor()
    # Update bookings where the end date has passed
    cursor.execute(
        "UPDATE bookings SET status='Completed' WHERE end_date < NOW() AND status='Booked'"
    )
    db.commit()
    db.close()
    flash("Car availability updated successfully.", "success")
    return redirect(url_for("main.admin_dashboard"))

# ---------------- Car List ----------------
@main.route("/car_list")
def car_list():
    if "user_id" not in session:
        flash("Please login first!", "danger")
        return redirect(url_for("main.login"))
    db, cursor = get_db_cursor()
    cursor.execute("SELECT * FROM cars")
    cars = cursor.fetchall()
    db.close()
    return render_template("car_list.html", cars=cars)
