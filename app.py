import os
import time
from io import BytesIO
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash, check_password_hash

# --- Config ---
DB_HOST = os.environ.get("DB_HOST", "db")
DB_USER = os.environ.get("DB_USER", "ankita_user")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "ankita_pass")
DB_NAME = os.environ.get("DB_NAME", "ankitasmakeovers")

ADMIN_USER = os.environ.get("ADMIN_USER", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "change_this_local_secret")

# -------------------------------
# Database Setup
# -------------------------------
def get_db_connection(retries=5, delay=1):
    last_err = None
    for _ in range(retries):
        try:
            return mysql.connector.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME,
                auth_plugin="mysql_native_password"
            )
        except Error as e:
            last_err = e
            time.sleep(delay)
    raise last_err


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS offers (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255),
            message TEXT,
            contact_id INT,
            sent_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100),
            email VARCHAR(100),
            phone VARCHAR(20)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100),
            email VARCHAR(100),
            phone VARCHAR(30),
            service VARCHAR(100),
            date DATE,
            message TEXT,
            status VARCHAR(20) DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admin_users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100) UNIQUE,
            password_hash VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("SELECT id FROM admin_users WHERE username=%s", (ADMIN_USER,))
    if not cursor.fetchone():
        pw_hash = generate_password_hash(ADMIN_PASSWORD)
        cursor.execute("INSERT INTO admin_users (username, password_hash) VALUES (%s, %s)", (ADMIN_USER, pw_hash))
        print(f"[init_db] Created admin user '{ADMIN_USER}'")

    conn.commit()
    cursor.close()
    conn.close()


init_db()

# -------------------------------
# Helpers
# -------------------------------
def admin_required(f):
    def wrapper(*args, **kwargs):
        if not session.get("admin_user"):
            flash("Please login first!", "warning")
            return redirect(url_for("admin_login"))  # points to /admin/login
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper


@app.context_processor
def inject_utilities():
    return dict(now=datetime.now, timedelta=timedelta)


# -------------------------------
# Routes
# -------------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/book", methods=["GET", "POST"])
def book():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        service = request.form["service"]
        date = request.form["date"]
        message = request.form.get("message", "")

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO appointments (name, email, phone, service, date, message)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, (name, email, phone, service, date, message))
        conn.commit()
        cursor.close()
        conn.close()
        flash("Booking submitted successfully!", "success")
        return redirect(url_for("index"))

    return render_template("book.html")


# -------------------------------
# Admin Login (fixed path)
# -------------------------------
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM admin_users WHERE username=%s", (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session["admin_user"] = username
            flash("Login successful!", "success")
            return redirect(url_for("admin_dashboard"))
        else:
            flash("Invalid credentials", "danger")

    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_user", None)
    flash("Logged out successfully", "info")
    return redirect(url_for("index"))


# -------------------------------
# Admin Dashboard (keeps /admin)
# -------------------------------
@app.route("/admin")
@admin_required
def admin_dashboard():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT COUNT(*) AS count FROM contacts")
        contacts_count = cursor.fetchone()["count"]

        cursor.execute("SELECT COUNT(*) AS count FROM appointments")
        appointments_count = cursor.fetchone()["count"]

        # Safe handling for offers (don't crash if something odd)
        try:
            cursor.execute("SELECT COUNT(*) AS count FROM offers")
            offers_count = cursor.fetchone()["count"]
        except Exception:
            offers_count = 0

        cursor.execute("SELECT name, date, service, phone, status, id FROM appointments ORDER BY id DESC LIMIT 5")
        appointments = cursor.fetchall()

        cursor.close()
        conn.close()

        stats = {
            "contacts": contacts_count,
            "appointments": appointments_count,
            "offers": offers_count
        }

        return render_template("admin.html", stats=stats, appointments=appointments)
    except Exception as e:
        # show error for debugging (will be visible in logs and browser due to debug=True)
        print("[ERROR] Admin dashboard failed:", e)
        return f"<h1>Admin Error:</h1><pre>{e}</pre>", 500


# -------------------------------
# Manage Appointments
# -------------------------------
@app.route("/admin/appointments")
@admin_required
def admin_appointments():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM appointments ORDER BY id DESC")
    appointments = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("admin_appointments.html", appointments=appointments)


@app.route("/admin/mark_completed/<int:aid>")
@admin_required
def mark_completed(aid):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE appointments SET status='Completed' WHERE id=%s", (aid,))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Appointment marked as completed!", "success")
    return redirect(url_for("admin_appointments"))


@app.route("/admin/delete_appointment/<int:aid>")
@admin_required
def delete_appointment(aid):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM appointments WHERE id=%s", (aid,))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Appointment deleted!", "success")
    return redirect(url_for("admin_appointments"))


# -------------------------------
# Contacts
# -------------------------------
@app.route("/admin/contacts", methods=["GET", "POST"])
@admin_required
def manage_contacts():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        cursor.execute("INSERT INTO contacts (name,email,phone) VALUES (%s,%s,%s)", (name, email, phone))
        conn.commit()
        flash("Contact added successfully!", "success")

    cursor.execute("SELECT * FROM contacts ORDER BY id DESC")
    contacts = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("admin_contacts.html", contacts=contacts)


@app.route("/admin/delete_contact/<int:cid>")
@admin_required
def delete_contact(cid):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM contacts WHERE id=%s", (cid,))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Contact deleted successfully!", "success")
    return redirect(url_for('manage_contacts'))


# -------------------------------
# Send Offer (select contacts)
# -------------------------------
@app.route("/admin/send_offer", methods=["GET", "POST"])
@admin_required
def send_offer():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        selected_ids = request.form.getlist("contacts")
        message = request.form["message"]

        for cid in selected_ids:
            cursor.execute("SELECT phone FROM contacts WHERE id=%s", (cid,))
            contact = cursor.fetchone()
            if contact:
                phone = contact["phone"]
                if not phone.startswith("+"):
                    phone = "+91" + phone
                print(f"📢 Sending offer to {phone}: {message}")

        flash(f"Offer sent to {len(selected_ids)} contacts!", "success")

    cursor.execute("SELECT * FROM contacts ORDER BY id DESC")
    contacts = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("admin_send_offer.html", contacts=contacts)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

