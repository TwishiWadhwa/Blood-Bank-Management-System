from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# ---------------- DATABASE CONNECTION ---------------- #

def get_db_connection():
    conn = sqlite3.connect("bloodbank.db")
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- INITIALIZE DATABASE ---------------- #

def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS donor (
            donor_id INTEGER PRIMARY KEY,
            donor_name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT,
            blood_group TEXT NOT NULL,
            phone TEXT NOT NULL,
            last_donation_date TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS hospital (
            hospital_id INTEGER PRIMARY KEY,
            hospital_name TEXT NOT NULL,
            location TEXT NOT NULL,
            contact TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS blood_unit (
            unit_id INTEGER PRIMARY KEY,
            blood_group TEXT NOT NULL,
            donation_date TEXT,
            expiry_date TEXT,
            status TEXT,
            donor_id INTEGER,
            FOREIGN KEY (donor_id) REFERENCES donor(donor_id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS blood_request (
            request_id INTEGER PRIMARY KEY,
            blood_group TEXT NOT NULL,
            units_required INTEGER NOT NULL,
            request_date TEXT,
            status TEXT,
            hospital_id INTEGER,
            FOREIGN KEY (hospital_id) REFERENCES hospital(hospital_id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS blood_issue (
            issue_id INTEGER PRIMARY KEY,
            issue_date TEXT,
            request_id INTEGER,
            unit_id INTEGER,
            FOREIGN KEY (request_id) REFERENCES blood_request(request_id),
            FOREIGN KEY (unit_id) REFERENCES blood_unit(unit_id)
        )
    """)

    conn.commit()
    conn.close()


def seed_db():
    """Insert sample data only if tables are empty."""
    conn = get_db_connection()

    # Check if data already exists
    count = conn.execute("SELECT COUNT(*) FROM donor").fetchone()[0]
    if count > 0:
        conn.close()
        return

    # ---- DONORS ----
    conn.executemany(
        "INSERT INTO donor VALUES (?,?,?,?,?,?,?)",
        [
            (1, 'Rahul Sharma', 25, 'Male', 'O+', '9876543210', '2024-01-10'),
            (2, 'Priya Mehta', 23, 'Female', 'A+', '9876543211', '2024-02-15'),
            (3, 'Amit Verma', 30, 'Male', 'B+', '9876543212', '2024-01-25'),
            (4, 'Sneha Kapoor', 28, 'Female', 'AB+', '9876543213', '2024-03-01'),
            (5, 'Rohan Gupta', 26, 'Male', 'O-', '9876543214', '2024-02-20'),
            (6, 'Anjali Shah', 24, 'Female', 'A-', '9876543215', '2024-03-05'),
            (7, 'Vijay Jain', 29, 'Male', 'B-', '9876543216', '2024-01-18'),
            (8, 'Pooja Singh', 27, 'Female', 'O+', '9876543217', '2024-02-28'),
            (9, 'Karan Patel', 31, 'Male', 'A+', '9876543218', '2024-03-10'),
            (10, 'Neha Agarwal', 22, 'Female', 'B+', '9876543219', '2024-01-30'),
            (11, 'Arjun Nair', 34, 'Male', 'AB-', '9876543220', '2024-02-12'),
            (12, 'Meera Joshi', 25, 'Female', 'O+', '9876543221', '2024-03-15'),
        ]
    )

    # ---- HOSPITALS ----
    conn.executemany(
        "INSERT INTO hospital VALUES (?,?,?,?)",
        [
            (1, 'City Hospital', 'Indore', '9123456780'),
            (2, 'Apollo Hospital', 'Indore', '9123456781'),
            (3, 'Care Hospital', 'Bhopal', '9123456782'),
            (4, 'Global Hospital', 'Delhi', '9123456783'),
            (5, 'Sunrise Hospital', 'Mumbai', '9123456784'),
            (6, 'Metro Hospital', 'Indore', '9123456785'),
            (7, 'Lotus Hospital', 'Pune', '9123456786'),
            (8, 'Medicare Hospital', 'Delhi', '9123456787'),
            (9, 'Hope Hospital', 'Bhopal', '9123456788'),
            (10, 'LifeCare Hospital', 'Indore', '9123456789'),
        ]
    )

    # ---- BLOOD UNITS ----
    conn.executemany(
        "INSERT INTO blood_unit VALUES (?,?,?,?,?,?)",
        [
            (1, 'O+', '2024-03-01', '2024-05-01', 'Available', 1),
            (2, 'A+', '2024-03-02', '2024-05-02', 'Available', 2),
            (3, 'B+', '2024-03-03', '2024-05-03', 'Issued', 3),
            (4, 'AB+', '2024-03-04', '2024-05-04', 'Available', 4),
            (5, 'O-', '2024-03-05', '2024-05-05', 'Available', 5),
            (6, 'A-', '2024-03-06', '2024-05-06', 'Available', 6),
            (7, 'B-', '2024-03-07', '2024-05-07', 'Available', 7),
            (8, 'O+', '2024-03-08', '2024-05-08', 'Issued', 8),
            (9, 'A+', '2024-03-09', '2024-05-09', 'Available', 9),
            (10, 'B+', '2024-03-10', '2024-05-10', 'Available', 10),
            (11, 'AB-', '2024-03-11', '2024-05-11', 'Available', 11),
            (12, 'O+', '2024-03-12', '2024-05-12', 'Available', 12),
        ]
    )

    # ---- BLOOD REQUESTS ----
    conn.executemany(
        "INSERT INTO blood_request VALUES (?,?,?,?,?,?)",
        [
            (1, 'O+', 2, '2024-03-15', 'Pending', 1),
            (2, 'A+', 1, '2024-03-16', 'Completed', 2),
            (3, 'B+', 3, '2024-03-17', 'Pending', 3),
            (4, 'AB+', 1, '2024-03-18', 'Completed', 4),
            (5, 'O-', 2, '2024-03-19', 'Pending', 5),
            (6, 'A-', 1, '2024-03-20', 'Completed', 6),
            (7, 'B-', 2, '2024-03-21', 'Pending', 7),
            (8, 'O+', 1, '2024-03-22', 'Completed', 8),
            (9, 'A+', 2, '2024-03-23', 'Pending', 9),
            (10, 'B+', 1, '2024-03-24', 'Completed', 10),
        ]
    )

    # ---- BLOOD ISSUES ----
    conn.executemany(
        "INSERT INTO blood_issue VALUES (?,?,?,?)",
        [
            (1, '2024-03-16', 2, 2),
            (2, '2024-03-18', 4, 4),
            (3, '2024-03-20', 6, 6),
            (4, '2024-03-22', 8, 8),
            (5, '2024-03-24', 10, 3),
            (6, '2024-03-25', 1, 1),
            (7, '2024-03-26', 3, 5),
            (8, '2024-03-27', 5, 7),
            (9, '2024-03-28', 7, 9),
            (10, '2024-03-29', 9, 10),
        ]
    )

    conn.commit()
    conn.close()
    print("✅ Database seeded with sample data.")


init_db()
seed_db()


# ---------------- HOME PAGE ---------------- #

@app.route("/")
def index():
    conn = get_db_connection()
    donor_count = conn.execute("SELECT COUNT(*) FROM donor").fetchone()[0]
    hospital_count = conn.execute("SELECT COUNT(*) FROM hospital").fetchone()[0]
    request_count = conn.execute("SELECT COUNT(*) FROM blood_request").fetchone()[0]
    inventory_count = conn.execute("SELECT COUNT(*) FROM blood_unit WHERE status='Available'").fetchone()[0]
    conn.close()
    return render_template("index.html",
        donor_count=donor_count,
        hospital_count=hospital_count,
        request_count=request_count,
        inventory_count=inventory_count
    )


# ---------------- DONORS ---------------- #

@app.route("/donors")
def donors():
    conn = get_db_connection()
    donors = conn.execute("SELECT * FROM donor ORDER BY donor_id").fetchall()
    conn.close()
    return render_template("donors.html", donors=donors)


@app.route("/add_donor", methods=["GET","POST"])
def add_donor():

    if request.method == "POST":

        donor_name = request.form["donor_name"]
        age = request.form["age"]
        gender = request.form["gender"]
        blood_group = request.form["blood_group"]
        phone = request.form["phone"]
        last_donation_date = request.form.get("last_donation_date", "")

        conn = get_db_connection()

        conn.execute(
        "INSERT INTO donor (donor_name,age,gender,blood_group,phone,last_donation_date) VALUES (?,?,?,?,?,?)",
        (donor_name, age, gender, blood_group, phone, last_donation_date)
        )

        conn.commit()
        conn.close()

        return redirect("/donors")

    return render_template("add_donor.html")


# ---------------- HOSPITALS ---------------- #

@app.route("/hospitals")
def hospitals():

    conn = get_db_connection()

    hospitals = conn.execute("SELECT * FROM hospital ORDER BY hospital_id").fetchall()

    conn.close()

    return render_template("hospitals.html", hospitals=hospitals)


@app.route("/add_hospital", methods=["GET","POST"])
def add_hospital():

    if request.method == "POST":

        hospital_name = request.form["hospital_name"]
        location = request.form["location"]
        contact = request.form["contact"]

        conn = get_db_connection()

        conn.execute(
        "INSERT INTO hospital (hospital_name,location,contact) VALUES (?,?,?)",
        (hospital_name, location, contact)
        )

        conn.commit()
        conn.close()

        return redirect("/hospitals")

    return render_template("add_hospital.html")


# ---------------- BLOOD REQUESTS ---------------- #

@app.route("/requests")
def requests_page():

    conn = get_db_connection()

    requests = conn.execute("""
    SELECT blood_request.request_id, hospital.hospital_name,
           blood_request.blood_group, blood_request.units_required,
           blood_request.request_date, blood_request.status
    FROM blood_request
    JOIN hospital ON blood_request.hospital_id = hospital.hospital_id
    ORDER BY blood_request.request_id
    """).fetchall()

    conn.close()

    return render_template("requests.html", requests=requests)


@app.route("/add_request", methods=["GET","POST"])
def add_request():

    conn = get_db_connection()

    if request.method == "POST":

        hospital_id = request.form["hospital_id"]
        blood_group = request.form["blood_group"]
        units_required = request.form["units_required"]
        request_date = request.form.get("request_date", "")
        status = request.form.get("status", "Pending")

        conn.execute(
        "INSERT INTO blood_request (hospital_id,blood_group,units_required,request_date,status) VALUES (?,?,?,?,?)",
        (hospital_id, blood_group, units_required, request_date, status)
        )

        conn.commit()
        conn.close()

        return redirect("/requests")

    hospitals = conn.execute("SELECT * FROM hospital ORDER BY hospital_id").fetchall()

    conn.close()

    return render_template("add_request.html", hospitals=hospitals)


# ---------------- BLOOD INVENTORY ---------------- #

@app.route("/inventory")
def inventory():
    conn = get_db_connection()
    units = conn.execute("""
    SELECT blood_unit.unit_id, blood_unit.blood_group,
           blood_unit.donation_date, blood_unit.expiry_date,
           blood_unit.status, donor.donor_name
    FROM blood_unit
    JOIN donor ON blood_unit.donor_id = donor.donor_id
    ORDER BY blood_unit.unit_id
    """).fetchall()
    conn.close()
    return render_template("inventory.html", units=units)


# ---------------- RUN SERVER ---------------- #

if __name__ == "__main__":
    app.run(debug=True)