from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = "doctor_in_one_click_secret"

DATABASE = "database.db"

# ---------------- DATABASE ----------------

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():

    conn = get_db()

    # Patient table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            mobile TEXT,
            address TEXT
        )
    """)

    # Doctor table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            qualification TEXT NOT NULL,
            specialization TEXT NOT NULL,
            experience TEXT,
            clinic TEXT,
            area TEXT NOT NULL,
            contact TEXT,
            available_time TEXT,
            diseases TEXT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # Disease table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS diseases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            disease_name TEXT UNIQUE NOT NULL,
            description TEXT
        )
    """)

    # Appointment table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            doctor_id INTEGER NOT NULL,
            appointment_date TEXT NOT NULL,
            appointment_time TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            FOREIGN KEY (doctor_id) REFERENCES doctors(id)
        )
    """)

    # Feedback table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            doctor_id INTEGER,
            rating INTEGER,
            comment TEXT,
            FOREIGN KEY (patient_id) REFERENCES patients(id),
            FOREIGN KEY (doctor_id) REFERENCES doctors(id)
        )
    """)

    conn.commit()
    conn.close()


# ---------------- HOME ----------------

@app.route("/")
def index():
    return render_template("index.html")


# ---------------- PATIENT REGISTER ----------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        mobile = request.form["mobile"]
        address = request.form["address"]
        password = request.form["password"]

        conn = get_db()

        try:

            conn.execute("""
                INSERT INTO patients
                (name, email, password, mobile, address)
                VALUES (?, ?, ?, ?, ?)
            """, (name, email, password, mobile, address))

            conn.commit()
            conn.close()

            return redirect(url_for("login"))

        except sqlite3.IntegrityError:

            conn.close()

            return "Email already registered."


    return render_template("register.html")


# ---------------- PATIENT LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()

        user = conn.execute("""
            SELECT * FROM patients
            WHERE email = ? AND password = ?
        """, (email, password)).fetchone()

        conn.close()

        if user:

            session["patient_id"] = user["id"]
            session["patient_name"] = user["name"]

            return redirect(url_for("index"))

        return "Invalid email or password."


    return render_template("login.html")


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("index"))


# ---------------- ADD SAMPLE DOCTORS ----------------

@app.route("/add_doctors")
def add_doctors():

    conn = get_db()

    doctors = [

        (
            "Dr. ABC",
            "MBBS, MD",
            "General Physician",
            "8 Years",
            "ABC Clinic",
            "Niphad",
            "9876543210",
            "10 AM - 2 PM",
            "Fever, Cold, Cough, Viral Infection",
            "abc@gmail.com",
            "1234"
        ),

        (
            "Dr. XYZ",
            "MBBS",
            "General Physician",
            "5 Years",
            "XYZ Clinic",
            "Niphad",
            "9876543211",
            "5 PM - 9 PM",
            "Fever, Cold, Cough, Headache",
            "xyz@gmail.com",
            "1234"
        ),

        (
            "Dr. PQR",
            "MBBS, MD Dermatology",
            "Dermatologist",
            "7 Years",
            "PQR Skin Clinic",
            "Niphad",
            "9876543212",
            "11 AM - 4 PM",
            "Skin Allergy, Rash, Acne, Itching",
            "pqr@gmail.com",
            "1234"
        ),

        (
            "Dr. LMN",
            "BDS",
            "Dentist",
            "6 Years",
            "LMN Dental Clinic",
            "Niphad",
            "9876543213",
            "10 AM - 6 PM",
            "Toothache, Dental Pain, Gum Problems",
            "lmn@gmail.com",
            "1234"
        ),

        (
            "Dr. RST",
            "MBBS, MS Orthopedic",
            "Orthopedic",
            "10 Years",
            "RST Hospital",
            "Nashik",
            "9876543214",
            "9 AM - 1 PM",
            "Back Pain, Joint Pain, Fracture, Arthritis",
            "rst@gmail.com",
            "1234"
        )
    ]

    for doctor in doctors:

        try:

            conn.execute("""
                INSERT INTO doctors
                (
                    name,
                    qualification,
                    specialization,
                    experience,
                    clinic,
                    area,
                    contact,
                    available_time,
                    diseases,
                    email,
                    password
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, doctor)

        except sqlite3.IntegrityError:
            pass

    conn.commit()
    conn.close()

    return "Sample doctor data added successfully!"


# ---------------- SEARCH DOCTORS ----------------

@app.route("/search")
def search():

    disease = request.args.get("disease", "")
    area = request.args.get("area", "")

    conn = get_db()

    query = "SELECT * FROM doctors WHERE 1=1"
    values = []

    if disease:

        query += " AND diseases LIKE ?"
        values.append("%" + disease + "%")


    if area:

        query += " AND area LIKE ?"
        values.append("%" + area + "%")


    doctors = conn.execute(
        query,
        values
    ).fetchall()

    conn.close()

    return render_template(
        "search.html",
        doctors=doctors,
        disease=disease,
        area=area
    )


# ---------------- DOCTOR PROFILE ----------------

@app.route("/doctor/<int:doctor_id>")
def doctor_profile(doctor_id):

    conn = get_db()

    doctor = conn.execute("""
        SELECT * FROM doctors
        WHERE id = ?
    """, (doctor_id,)).fetchone()

    conn.close()

    if doctor is None:
        return "Doctor not found."

    return render_template(
        "doctor_profile.html",
        doctor=doctor
    )


# ---------------- APPOINTMENT ----------------

@app.route("/appointment/<int:doctor_id>", methods=["GET", "POST"])
def appointment(doctor_id):

    if "patient_id" not in session:

        return redirect(url_for("login"))


    conn = get_db()

    doctor = conn.execute("""
        SELECT * FROM doctors
        WHERE id = ?
    """, (doctor_id,)).fetchone()


    if doctor is None:

        conn.close()

        return "Doctor not found."


    if request.method == "POST":

        date = request.form["date"]
        time = request.form["time"]

        patient_name = session["patient_name"]


        conn.execute("""
            INSERT INTO appointments
            (
                patient_name,
                doctor_id,
                appointment_date,
                appointment_time,
                status
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            patient_name,
            doctor_id,
            date,
            time,
            "Pending"
        ))


        conn.commit()
        conn.close()

        return redirect(
            url_for("appointment_success")
        )


    conn.close()

    return render_template(
        "appointment.html",
        doctor=doctor
    )


# ---------------- APPOINTMENT SUCCESS ----------------

@app.route("/appointment_success")
def appointment_success():

    return """
    <h1>Appointment Booked Successfully!</h1>
    <p>Your appointment request has been submitted.</p>
    <a href="/">Go to Home</a>
    """


# =====================================================
# DOCTOR LOGIN
# =====================================================

@app.route("/doctor_login", methods=["GET", "POST"])
def doctor_login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()

        doctor = conn.execute("""
            SELECT * FROM doctors
            WHERE email = ? AND password = ?
        """, (email, password)).fetchone()

        conn.close()


        if doctor:

            session["doctor_id"] = doctor["id"]
            session["doctor_name"] = doctor["name"]

            return redirect(
                url_for("doctor_dashboard")
            )


        return "Invalid doctor email or password."


    return """
    <html>
    <head>
        <title>Doctor Login</title>
        <link rel="stylesheet"
        href="/static/css/style.css">
    </head>

    <body>

        <div class="login-container">

            <h1>Doctor Login</h1>

            <form method="POST">

                <input
                    type="email"
                    name="email"
                    placeholder="Doctor Email"
                    required
                >

                <input
                    type="password"
                    name="password"
                    placeholder="Password"
                    required
                >

                <button type="submit">
                    Login
                </button>

            </form>

            <br>

            <a href="/">Back to Home</a>

        </div>

    </body>
    </html>
    """


# ---------------- DOCTOR DASHBOARD ----------------

@app.route("/doctor_dashboard")
def doctor_dashboard():

    if "doctor_id" not in session:

        return redirect(
            url_for("doctor_login")
        )


    conn = get_db()

    doctor = conn.execute("""
        SELECT * FROM doctors
        WHERE id = ?
    """, (session["doctor_id"],)).fetchone()


    appointments = conn.execute("""
        SELECT *
        FROM appointments
        WHERE doctor_id = ?
    """, (session["doctor_id"],)).fetchall()


    conn.close()


    return render_template(
        "doctor_profile.html",
        doctor=doctor,
        appointments=appointments,
        dashboard=True
    )


# ---------------- DOCTOR LOGOUT ----------------

@app.route("/doctor_logout")
def doctor_logout():

    session.pop("doctor_id", None)
    session.pop("doctor_name", None)

    return redirect(url_for("index"))


# =====================================================
# ADMIN
# =====================================================

ADMIN_EMAIL = "admin@gmail.com"
ADMIN_PASSWORD = "admin123"


@app.route("/admin", methods=["GET", "POST"])
def admin():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]


        if email == ADMIN_EMAIL and password == ADMIN_PASSWORD:

            session["admin"] = True

            return redirect(
                url_for("admin_dashboard")
            )


        return "Invalid Admin Email or Password."


    return render_template("admin.html")


# ---------------- ADMIN DASHBOARD ----------------

@app.route("/admin_dashboard")
def admin_dashboard():

    if "admin" not in session:

        return redirect(
            url_for("admin")
        )


    conn = get_db()

    doctors = conn.execute("""
        SELECT * FROM doctors
    """).fetchall()


    appointments = conn.execute("""
        SELECT
            appointments.*,
            doctors.name AS doctor_name
        FROM appointments
        JOIN doctors
        ON appointments.doctor_id = doctors.id
    """).fetchall()


    conn.close()


    return render_template(
        "admin.html",
        doctors=doctors,
        appointments=appointments,
        dashboard=True
    )


# ---------------- ADMIN LOGOUT ----------------

@app.route("/admin_logout")
def admin_logout():

    session.pop("admin", None)

    return redirect(
        url_for("index")
    )


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":

    create_tables()

    app.run(debug=True)