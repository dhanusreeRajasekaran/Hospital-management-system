import sqlite3
def connect_db():
    return sqlite3.connect("hospital.db")
def create_table():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            phone TEXT NOT NULL,
            address TEXT NOT NULL)""")
    conn.commit()
    conn.close()

def add_patient(name, age, gender, phone, address):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO patients (name, age, gender, phone, address)
        VALUES (?, ?, ?, ?, ?)
    """, (name, age, gender, phone, address))
    patient_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return patient_id
def get_patients():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM patients")
    records = cursor.fetchall()
    conn.close()
    return records
create_table()
def update_patient(patient_id, name, age, gender, phone, address):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE patients
        SET name=?, age=?, gender=?, phone=?, address=?
        WHERE id=?
    """, (name, age, gender, phone, address, patient_id))

    conn.commit()
    conn.close()

def delete_patient(patient_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM patients WHERE id=?",
        (patient_id,)
    )

    conn.commit()
    conn.close()



def create_doctor_table():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialization TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def add_doctor(name, specialization, phone, email):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO doctors (name, specialization, phone, email)
        VALUES (?, ?, ?, ?)
    """, (name, specialization, phone, email))

    doctor_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return doctor_id


def get_doctors():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM doctors")

    records = cursor.fetchall()

    conn.close()

    return records


create_doctor_table()

def create_appointment_table():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            appointment_date TEXT NOT NULL,
            appointment_time TEXT NOT NULL,
            reason TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def add_appointment(patient_id, doctor_id, date, time, reason):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO appointments
        (patient_id, doctor_id, appointment_date, appointment_time, reason)
        VALUES (?, ?, ?, ?, ?)
    """, (patient_id, doctor_id, date, time, reason))

    appointment_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return appointment_id


def get_appointments():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT appointments.id,
               patients.name,
               doctors.name,
               appointments.appointment_date,
               appointments.appointment_time,
               appointments.reason,
               appointments.patient_id,
               appointments.doctor_id
        FROM appointments
        JOIN patients ON appointments.patient_id = patients.id
        JOIN doctors ON appointments.doctor_id = doctors.id
    """)

    records = cursor.fetchall()

    conn.close()

    return records


create_appointment_table()
def create_billing_table():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            consultation_fee REAL NOT NULL,
            medicine_charges REAL NOT NULL,
            other_charges REAL NOT NULL,
            total_amount REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()

def add_bill(patient_id, consultation_fee,
              medicine_charges, other_charges, total_amount):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO bills
        (patient_id, consultation_fee, medicine_charges,
         other_charges, total_amount)
        VALUES (?, ?, ?, ?, ?)
    """, (patient_id, consultation_fee,
          medicine_charges, other_charges, total_amount))

    bill_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return bill_id

def get_bills():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT bills.id, patients.name,
               bills.consultation_fee,
               bills.medicine_charges,
               bills.other_charges,
               bills.total_amount,
               bills.patient_id
        FROM bills
        JOIN patients ON bills.patient_id = patients.id
    """)

    bills = cursor.fetchall()

    conn.close()

    return bills
create_billing_table()

# Get total appointments

def get_appointment_count():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM appointments")

    count = cursor.fetchone()[0]

    conn.close()

    return count


# Get total bills

def get_bill_count():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM bills")

    count = cursor.fetchone()[0]

    conn.close()

    return count

