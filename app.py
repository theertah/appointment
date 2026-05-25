from flask import Flask, render_template, request, jsonify
import oracledb

app = Flask(__name__)

# Reusable DB connection helper
def get_db_connection():
    return oracledb.connect(
        user="system",
        password="dbms058",
        dsn="localhost:1521/xe"
    )

@app.route('/')
def home():
    return render_template('app.html')

# --- API: Fetch all departments ---
@app.route('/api/departments', methods=['GET'])
def get_departments():
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT DISTINCT DEPTID, DEPTNAME FROM department ORDER BY DEPTNAME")
        rows = cursor.fetchall()
        departments = [{"deptid": row[0], "deptname": row[1]} for row in rows]
        cursor.close()
        connection.close()
        return jsonify(departments)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- API: Fetch doctors by department ID ---
@app.route('/api/doctors/<deptid>', methods=['GET'])
def get_doctors(deptid):
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(
            """
            SELECT d.DID, d.DNAME, d.DEMAIL, TO_CHAR(d.AVAIL_TIME, 'HH24:MI') AS AVAIL_TIME
            FROM doctor d
            WHERE d.DEPTID = :1
            ORDER BY d.DNAME
            """,
            (deptid,)
        )
        rows = cursor.fetchall()
        doctors = [
            {"did": row[0], "dname": row[1], "demail": row[2], "avail_time": row[3]}
            for row in rows
        ]
        cursor.close()
        connection.close()
        return jsonify(doctors)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- API: Fetch patient details by Patient ID ---
@app.route('/api/patient/<pid>', methods=['GET'])
def get_patient(pid):
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(
            "SELECT PID, PNAME, AGE, PEMAIL, PHNO, GENDER FROM patient WHERE PID = :1",
            (pid,)
        )
        row = cursor.fetchone()
        cursor.close()
        connection.close()
        if row:
            patient = {
                "pid": row[0], "pname": row[1], "age": row[2],
                "pemail": row[3], "phno": row[4], "gender": row[5]
            }
            return jsonify(patient)
        else:
            return jsonify(None)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- Book Appointment ---
@app.route('/book', methods=['POST'])
def book():
    pid = request.form['pid']
    pname = request.form['pname']
    age = int(request.form['age'])
    email = request.form['email']
    phone = request.form['phone']
    gender = request.form['gender']
    doctorid = request.form['doctorid']
    deptid = request.form['deptid']

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Check if patient already exists
        cursor.execute("SELECT COUNT(*) FROM patient WHERE PID = :1", (pid,))
        count = cursor.fetchone()[0]

        if count == 0:
            # Insert new patient
            cursor.execute(
                """
                INSERT INTO patient (PID, PNAME, AGE, PEMAIL, PHNO, GENDER)
                VALUES (:1, :2, :3, :4, :5, :6)
                """,
                (pid, pname, age, email, phone, gender)
            )
        else:
            # Update existing patient details
            cursor.execute(
                """
                UPDATE patient
                SET PNAME = :1, AGE = :2, PEMAIL = :3, PHNO = :4, GENDER = :5
                WHERE PID = :6
                """,
                (pname, age, email, phone, gender, pid)
            )

        # Insert appointment
        cursor.execute(
            """
            INSERT INTO appointment (AID, DID, PID)
            VALUES (appointment_seq.NEXTVAL, :1, :2)
            """,
            (doctorid, pid)
        )

        connection.commit()
        cursor.close()
        connection.close()

        return render_template('app.html', success="Appointment booked successfully!")

    except Exception as e:
        return render_template('app.html', error=str(e))

if __name__ == '__main__':
    app.run(debug=True)