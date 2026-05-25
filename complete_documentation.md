# 🏥 Doctor Appointment System — Complete Documentation

## Table of Contents
1. [What Was Wrong (All Problems Found)](#part-1-what-was-wrong)
2. [What We Fixed (All Solutions)](#part-2-what-we-fixed)
3. [How the System Works (Architecture)](#part-3-how-the-system-works)
4. [Code Explanation: app.py (Line by Line)](#part-4-apppy-explained)
5. [Code Explanation: app.html (Line by Line)](#part-5-apphtml-explained)
6. [How to Start the App (Every Time)](#part-6-how-to-start)

---

# Part 1: What Was Wrong

We found **4 major problems**. Here's each one explained simply:

---

## Problem 1: Departments and Doctors Were Hardcoded in HTML

### What was wrong:
In the original `app.html`, the departments and doctors were typed directly into the HTML code — they were NOT coming from the database.

```html
<!-- ORIGINAL (BAD) — Data was hardcoded, NOT from database -->
<select id="department" onchange="updateDoctors()">
    <option value="Cardiology">Cardiology</option>
    <option value="Neurology">Neurology</option>
    <option value="Orthopedics">Orthopedics</option>
</select>
```

```javascript
// ORIGINAL (BAD) — Doctors were hardcoded in JavaScript
if (dept === "Cardiology") {
    doctorSelect.innerHTML += "<option value='1'>Dr. Theertha.A</option>";
    doctorSelect.innerHTML += "<option value='2'>Dr. Sanjana K</option>";
}
```

### Why it's a problem:
- If you add a new doctor or department in the database, the webpage won't show it
- The HTML and database are completely disconnected
- You'd have to manually edit the HTML every time data changes

---

## Problem 2: No API Endpoints to Read from Database

### What was wrong:
The original `app.py` had only **2 routes**:
- `/` — shows the page
- `/book` — inserts data into the database

There was **no way** for the HTML page to **read** data from the database. It could only **write** (insert).

### Why it's a problem:
For the dropdowns to show departments and doctors from the database, the HTML page needs to **ask** the server "what departments exist?" — but there was no route to handle that question.

---

## Problem 3: Oracle Listener Configured with Wrong IP Address

### What was wrong:
The Oracle Listener configuration file (`listener.ora`) had an old IP address:

```
# ORIGINAL (BAD) — Old IP that no longer exists on this machine
(ADDRESS = (PROTOCOL = TCP)(HOST = 10.251.6.6)(PORT = 1521))
```

The same problem existed in `tnsnames.ora`:

```
# ORIGINAL (BAD) — Same old IP
XE =
  (DESCRIPTION =
    (ADDRESS = (PROTOCOL = TCP)(HOST = 10.251.6.6)(PORT = 1521))
```

### Why it's a problem:
- `10.251.6.6` was probably your old WiFi/network IP address
- When your network changed, this IP no longer exists on your computer
- The listener tries to listen on that IP → fails → crashes immediately
- Python can't connect to Oracle if the listener isn't running
- Error: `TNS-12545: Connect failed because target host or object does not exist`

---

## Problem 4: Oracle Database Not Registered with Listener

### What was wrong:
Even after fixing the IP and starting the listener, the Oracle database service (`XE`) wasn't registered with it.

```
Services Summary...
Service "CLRExtProc" has 1 instance(s).
// Notice: XE is NOT listed here!
```

### Why it's a problem:
- The listener is like a receptionist — it receives connection requests
- The database (XE) needs to "sign in" with the receptionist
- If XE isn't registered, the listener says "I don't know any service called XE"
- Error: `DPY-6001: Service "xe" is not registered with the listener`

---

# Part 2: What We Fixed

## Fix 1: Made Dropdowns Load from Database

**Replaced** hardcoded HTML with JavaScript `fetch()` calls that ask the server for data.

````carousel
### Before (Hardcoded):
```html
<option value="Cardiology">Cardiology</option>
<option value="Neurology">Neurology</option>
```
The data was typed into the HTML file directly.
<!-- slide -->
### After (Dynamic from DB):
```html
<select id="department" name="deptid" onchange="loadDoctors()">
    <option value="">Select Department</option>
    <!-- Populated dynamically from DB -->
</select>
```
```javascript
fetch('/api/departments')
    .then(res => res.json())
    .then(data => {
        data.forEach(dept => {
            // Create options from database data
        });
    });
```
The data comes from the Oracle database automatically.
````

## Fix 2: Added 3 New API Endpoints in app.py

| New Endpoint | What It Does | SQL Query |
|---|---|---|
| `GET /api/departments` | Returns all departments | `SELECT DEPTID, DEPTNAME FROM department` |
| `GET /api/doctors/<deptid>` | Returns doctors in a department | `SELECT * FROM doctor WHERE DEPTID = :1` |
| `GET /api/patient/<pid>` | Returns patient details | `SELECT * FROM patient WHERE PID = :1` |

## Fix 3: Changed Listener IP to localhost

**File:** `C:\app\theer\product\21c\homes\OraDB21Home1\network\admin\listener.ora`

```diff
-      (ADDRESS = (PROTOCOL = TCP)(HOST = 10.251.6.6)(PORT = 1521))
+      (ADDRESS = (PROTOCOL = TCP)(HOST = localhost)(PORT = 1521))
```

**File:** `C:\app\theer\product\21c\homes\OraDB21Home1\network\admin\tnsnames.ora`

```diff
-    (ADDRESS = (PROTOCOL = TCP)(HOST = 10.251.6.6)(PORT = 1521))
+    (ADDRESS = (PROTOCOL = TCP)(HOST = localhost)(PORT = 1521))
```

`localhost` always means "this computer" — so it works regardless of what your WiFi IP is.

## Fix 4: Registered Database with Listener

Ran these SQL commands as SYSDBA:

```sql
-- Tell Oracle DB where the listener is
ALTER SYSTEM SET LOCAL_LISTENER='(ADDRESS=(PROTOCOL=TCP)(HOST=localhost)(PORT=1521))' SCOPE=BOTH;

-- Tell Oracle DB to register itself with that listener
ALTER SYSTEM REGISTER;
```

## Bonus Fixes

| Fix | What | Why |
|---|---|---|
| Gender values changed | `Male` → `M`, `Female` → `F` | Database column is `CHAR(1)` — only 1 character fits |
| Patient upsert logic | Check if PID exists before INSERT | Prevents "duplicate key" error if patient books again |
| Success/error messages | Shows green/red banner | User knows if booking worked or failed |
| Patient auto-fill | Enter PID → form fills automatically | Saves time for returning patients |

---

# Part 3: How the System Works

## Architecture Overview

```mermaid
flowchart LR
    subgraph "Your Computer"
        A["🌐 Browser\n(app.html)"] -->|"HTTP requests\n(fetch/form submit)"| B["🐍 Flask Server\n(app.py)\nPort 5000"]
        B -->|"SQL queries\n(oracledb)"| C["🗄️ Oracle DB\n(XE)\nPort 1521"]
    end
```

## Detailed Data Flow

```mermaid
sequenceDiagram
    participant B as 🌐 Browser
    participant F as 🐍 Flask (app.py)
    participant O as 🗄️ Oracle DB

    Note over B: Page loads in browser

    rect rgb(230, 245, 255)
    Note over B,O: Step 1: Load Departments
    B->>F: GET /api/departments
    F->>O: SELECT DEPTID, DEPTNAME FROM department
    O-->>F: [("den1", "dental")]
    F-->>B: JSON: [{"deptid":"den1","deptname":"dental"}]
    Note over B: Dropdown shows "dental"
    end

    rect rgb(230, 255, 230)
    Note over B,O: Step 2: User picks "dental"
    B->>F: GET /api/doctors/den1
    F->>O: SELECT * FROM doctor WHERE DEPTID='den1'
    O-->>F: [("1", "aniket", "ani@gmail.com", "15:00")]
    F-->>B: JSON: [{"did":"1","dname":"aniket",...}]
    Note over B: Dropdown shows "aniket"
    end

    rect rgb(255, 245, 230)
    Note over B,O: Step 3: User submits form
    B->>F: POST /book (pid, pname, age, ...)
    F->>O: INSERT INTO patient VALUES(...)
    F->>O: INSERT INTO appointment VALUES(...)
    O-->>F: Success
    F-->>B: "Appointment booked successfully!"
    end
```

## What is `fetch()`?

Think of `fetch()` as a **phone call** from the browser to the server:

```
Browser: "Hey Flask, give me all departments"          → fetch('/api/departments')
Flask:   "Let me check the database..."                → cursor.execute('SELECT...')
Oracle:  "Here's what I have: dental (den1)"           → returns rows
Flask:   "Here you go, browser"                        → return jsonify(data)
Browser: "Thanks! I'll put that in the dropdown"       → creates <option> elements
```

## What is an API Endpoint?

An **API endpoint** is just a URL that returns **data** (JSON) instead of a **webpage** (HTML).

| URL | Returns | Type |
|---|---|---|
| `/` | Full HTML page | **Webpage** |
| `/api/departments` | `[{"deptid":"den1","deptname":"dental"}]` | **API (JSON data)** |
| `/api/doctors/den1` | `[{"did":"1","dname":"aniket",...}]` | **API (JSON data)** |

---

# Part 4: app.py Explained

## Line 1-2: Importing Libraries

```python
from flask import Flask, render_template, request, jsonify    # Line 1
import oracledb                                                # Line 2
```

| Import | What it does |
|---|---|
| `Flask` | Creates the web server |
| `render_template` | Loads HTML files from the `templates/` folder |
| `request` | Lets you read form data the user submitted |
| `jsonify` | Converts Python dictionaries/lists into JSON format |
| `oracledb` | Python library to talk to Oracle Database |

## Line 4: Creating the App

```python
app = Flask(__name__)    # Line 4
```

This creates a Flask application. Think of it as **turning on the server**. `__name__` tells Flask where to find files like templates.

## Lines 6-12: Database Connection Helper

```python
def get_db_connection():                    # Line 7
    return oracledb.connect(
        user="system",                      # Line 9:  Oracle username
        password="dbms058",                 # Line 10: Oracle password
        dsn="localhost:1521/xe"             # Line 11: Where Oracle DB is
    )
```

### What is `dsn`?
DSN = **Data Source Name**. It tells Python where to find Oracle:
- `localhost` = this computer (127.0.0.1)
- `1521` = the port Oracle listener uses
- `xe` = the Oracle Express Edition service name

### Why a helper function?
Instead of writing the same 4 lines of connection code in every route, we write it once and call `get_db_connection()` whenever needed.

## Lines 14-16: Home Page Route

```python
@app.route('/')              # Line 14: When someone visits http://127.0.0.1:5000/
def home():                  # Line 15: Run this function
    return render_template('app.html')  # Line 16: Show the app.html file
```

### What is `@app.route('/')`?
This is a **decorator** — it tells Flask: "When someone visits the URL `/`, run the function below it."

Think of it like a **door label**:
- Door labeled `/` → leads to `home()` function → shows `app.html`
- Door labeled `/book` → leads to `book()` function → saves data

## Lines 18-31: Departments API

```python
@app.route('/api/departments', methods=['GET'])   # Line 19
def get_departments():                            # Line 20
    try:                                          # Line 21: Try this, catch errors
        connection = get_db_connection()           # Line 22: Connect to Oracle
        cursor = connection.cursor()               # Line 23: Create a cursor
```

### What is a cursor?
A **cursor** is like a **pointer** that reads through database results row by row. Think of it as your finger pointing at rows in a spreadsheet.

```python
        cursor.execute("SELECT DISTINCT DEPTID, DEPTNAME FROM department ORDER BY DEPTNAME")
```

### Breaking down the SQL:
| Part | Meaning |
|---|---|
| `SELECT` | Get/read data |
| `DISTINCT` | No duplicates |
| `DEPTID, DEPTNAME` | Get these 2 columns |
| `FROM department` | From the department table |
| `ORDER BY DEPTNAME` | Sort alphabetically by name |

```python
        rows = cursor.fetchall()       # Get ALL rows as a list of tuples
        # rows = [("den1", "dental")]  — This is what Oracle returns
```

```python
        departments = [{"deptid": row[0], "deptname": row[1]} for row in rows]
        # Converts to: [{"deptid": "den1", "deptname": "dental"}]
```

### What is this `[... for row in rows]`?
This is a **list comprehension** — a shortcut for building a list. It's the same as:

```python
departments = []
for row in rows:
    dept = {"deptid": row[0], "deptname": row[1]}
    departments.append(dept)
```

- `row[0]` = first column (DEPTID) = `"den1"`
- `row[1]` = second column (DEPTNAME) = `"dental"`

```python
        cursor.close()                 # Done reading — close the cursor
        connection.close()             # Done with DB — close connection
        return jsonify(departments)    # Send the list as JSON to the browser
```

### What does `jsonify()` do?
Converts Python data into **JSON** (JavaScript Object Notation) — the format that browsers understand:

```
Python dict:  {"deptid": "den1", "deptname": "dental"}
      ↓ jsonify() ↓
JSON string:  {"deptid": "den1", "deptname": "dental"}
```

```python
    except Exception as e:                      # If anything goes wrong...
        return jsonify({"error": str(e)}), 500  # Send the error as JSON
```

## Lines 33-57: Doctors API

```python
@app.route('/api/doctors/<deptid>', methods=['GET'])    # Line 34
def get_doctors(deptid):                                # Line 35
```

### What is `<deptid>`?
This is a **URL parameter**. When the browser calls `/api/doctors/den1`:
- Flask sees `<deptid>` in the route
- It captures `den1` and passes it to the function as `deptid`

```python
        cursor.execute(
            """
            SELECT d.DID, d.DNAME, d.DEMAIL,
                   TO_CHAR(d.AVAIL_TIME, 'HH24:MI') AS AVAIL_TIME
            FROM doctor d
            WHERE d.DEPTID = :1
            ORDER BY d.DNAME
            """,
            (deptid,)       # :1 gets replaced with the deptid value
        )
```

### Breaking down the SQL:
| Part | Meaning |
|---|---|
| `d.DID, d.DNAME, d.DEMAIL` | Get these columns (`d` is an alias for `doctor`) |
| `TO_CHAR(d.AVAIL_TIME, 'HH24:MI')` | Convert timestamp to readable time like `"15:00"` |
| `WHERE d.DEPTID = :1` | Only doctors in this department |
| `:1` | **Bind variable** — safely replaced with `deptid` value |

### What is `:1` (bind variable)?
Instead of putting the value directly in the SQL (which is dangerous — **SQL injection**), we use `:1` as a placeholder:

```python
# ❌ DANGEROUS — Never do this:
cursor.execute(f"SELECT * FROM doctor WHERE DEPTID = '{deptid}'")

# ✅ SAFE — What we do:
cursor.execute("SELECT * FROM doctor WHERE DEPTID = :1", (deptid,))
```

## Lines 59-81: Patient Lookup API

```python
@app.route('/api/patient/<pid>', methods=['GET'])
def get_patient(pid):
```

This works the same way as departments, but:
- Uses `fetchone()` instead of `fetchall()` (we only expect 1 patient)
- Returns the patient data if found, or `None` if not found

```python
        row = cursor.fetchone()     # Get just ONE row (or None)
        if row:
            patient = { ... }       # Convert to dict
            return jsonify(patient) # Send to browser
        else:
            return jsonify(None)    # Patient doesn't exist
```

## Lines 83-139: Booking Appointment

```python
@app.route('/book', methods=['POST'])       # Line 84: Only accepts POST requests
def book():
    pid = request.form['pid']               # Line 86: Get PID from form
    pname = request.form['pname']           # Line 87: Get name from form
    age = int(request.form['age'])          # Line 88: Get age (convert to integer)
```

### What is `request.form['pid']`?
When the user clicks "Book Appointment", the browser sends all form data to Flask. `request.form` is a dictionary containing everything:

```python
request.form = {
    'pid': 'P001',
    'pname': 'John',
    'age': '25',        # Everything comes as strings
    'email': 'john@gmail.com',
    ...
}
```

### The Upsert Logic (Insert or Update):

```python
        # Check if this patient already exists
        cursor.execute("SELECT COUNT(*) FROM patient WHERE PID = :1", (pid,))
        count = cursor.fetchone()[0]    # count = 0 (new) or 1 (existing)

        if count == 0:
            # NEW patient → INSERT
            cursor.execute(
                "INSERT INTO patient (PID, PNAME, AGE, PEMAIL, PHNO, GENDER) "
                "VALUES (:1, :2, :3, :4, :5, :6)",
                (pid, pname, age, email, phone, gender)
            )
        else:
            # EXISTING patient → UPDATE their details
            cursor.execute(
                "UPDATE patient SET PNAME=:1, AGE=:2, PEMAIL=:3, PHNO=:4, GENDER=:5 "
                "WHERE PID=:6",
                (pname, age, email, phone, gender, pid)
            )
```

### Creating the Appointment:

```python
        cursor.execute(
            "INSERT INTO appointment (AID, DID, PID) "
            "VALUES (appointment_seq.NEXTVAL, :1, :2)",
            (doctorid, pid)
        )
```

| Part | Meaning |
|---|---|
| `appointment_seq.NEXTVAL` | Gets the next number from the sequence (1, 2, 3...) — auto-generates AID |
| `:1` | Doctor ID |
| `:2` | Patient ID |

```python
        connection.commit()     # SAVE all changes to the database permanently
```

> [!IMPORTANT]
> `connection.commit()` is **critical**. Without it, INSERT and UPDATE changes are **not saved** — they get rolled back when the connection closes.

## Lines 141-142: Starting the Server

```python
if __name__ == '__main__':      # Line 141: Only run if executed directly
    app.run(debug=True)         # Line 142: Start Flask on port 5000
```

`debug=True` means:
- Auto-restarts when you save code changes
- Shows detailed errors in the browser

---

# Part 5: app.html Explained

## Lines 1-42: HTML Structure and CSS

```html
<!DOCTYPE html>          <!-- Tells browser this is an HTML5 page -->
<html lang="en">         <!-- English language page -->
<head>
  <meta charset="UTF-8" />                          <!-- Character encoding -->
  <meta name="viewport" content="width=device-width" />  <!-- Mobile responsive -->
  <title>Doctor Appointment System</title>           <!-- Browser tab title -->
```

The `<style>` section defines how things look (colors, spacing, fonts).

## Lines 48-53: Jinja2 Template Tags

```html
{% if success %}
<div class="alert-success">{{ success }}</div>
{% endif %}
{% if error %}
<div class="alert-error">{{ error }}</div>
{% endif %}
```

### What is `{% %}` and `{{ }}`?
These are **Jinja2** template tags — Flask's way of inserting Python data into HTML:
- `{% if success %}` — Python-like if statement
- `{{ success }}` — Prints the value of the variable

When Flask does `render_template('app.html', success="Booked!")`:
- `{% if success %}` → true
- `{{ success }}` → shows "Booked!"
- A green box appears with the message

## Lines 55-97: The HTML Form

```html
<form action="/book" method="post">
```

- `action="/book"` — When submitted, send data to the `/book` URL
- `method="post"` — Use POST method (sends data in the body, not URL)

Each input has:
- `id` — for JavaScript to find it (e.g., `document.getElementById('pid')`)
- `name` — for Flask to read it (e.g., `request.form['pid']`)

```html
<input type="text" id="pid" name="pid" onblur="lookupPatient()" required />
```

| Attribute | Purpose |
|---|---|
| `type="text"` | It's a text input |
| `id="pid"` | JavaScript uses this to find the element |
| `name="pid"` | Flask receives this as `request.form['pid']` |
| `onblur="lookupPatient()"` | When user clicks away from this field, run `lookupPatient()` |
| `required` | Form can't be submitted if this is empty |

## Lines 100-118: Loading Departments (JavaScript)

```javascript
window.addEventListener('DOMContentLoaded', function () {
```

This says: "When the page finishes loading, run this function." It's like saying "when the door opens, turn on the lights."

```javascript
    fetch('/api/departments')               // Make HTTP request to Flask
```

`fetch()` sends a request to your Flask server. It's like the browser making a phone call:
- Browser → calls `/api/departments`
- Flask → queries Oracle → returns JSON

```javascript
        .then(res => res.json())            // Convert response to JSON
```

`.then()` means "when the response arrives, do this." `res.json()` converts the raw response into a JavaScript object we can use.

```javascript
        .then(data => {
            // data = [{"deptid": "den1", "deptname": "dental"}]
            const deptSelect = document.getElementById('department');
```

`document.getElementById('department')` finds the `<select>` dropdown with `id="department"`.

```javascript
            data.forEach(dept => {                      // Loop through each department
                const opt = document.createElement('option');  // Create new <option>
                opt.value = dept.deptid;                // Set value to "den1"
                opt.textContent = dept.deptname;        // Set display text to "dental"
                deptSelect.appendChild(opt);            // Add it to the dropdown
            });
```

This creates:
```html
<option value="den1">dental</option>
```
...and adds it to the Department dropdown, **dynamically from the database**.

## Lines 120-144: Loading Doctors

```javascript
function loadDoctors() {
    const deptid = document.getElementById('department').value;  // Get selected dept
```

This runs when you **change** the department dropdown (because of `onchange="loadDoctors()"`).

```javascript
    fetch('/api/doctors/' + deptid)     // e.g., /api/doctors/den1
```

Calls Flask with the selected department ID. Flask queries `SELECT FROM doctor WHERE DEPTID='den1'` and returns matching doctors.

The rest creates `<option>` elements for each doctor, just like departments.

## Lines 163-191: Patient Auto-Fill

```javascript
function lookupPatient() {
    const pid = document.getElementById('pid').value.trim();
    fetch('/api/patient/' + pid)        // e.g., /api/patient/P001
        .then(res => res.json())
        .then(data => {
            if (data && data.pid) {
                // Patient exists! Fill in the form automatically
                document.getElementById('pname').value = data.pname;
                document.getElementById('age').value = data.age;
                ...
            }
        });
}
```

This runs when you type a Patient ID and press Tab (click away from the field). If the patient exists in the database, it fills in their name, age, email, etc. automatically.

---

# Part 6: How to Start (Every Time)

Every time you restart your computer, do these steps in order:

### Step 1: Start Oracle Listener
Open **PowerShell as Administrator** and run:
```
lsnrctl start
```

### Step 2: Register Database (if needed)
If you get "service not registered" errors, open **Command Prompt** and run:
```
sqlplus "system/dbms058 as sysdba" @"C:\Program Files\Apache Software Foundation\Tomcat 11.0\webapps\docApp\register.sql"
```

### Step 3: Start Flask
Open a **regular Command Prompt** and run:
```
cd "C:\Program Files\Apache Software Foundation\Tomcat 11.0\webapps\docApp"
python app.py
```

### Step 4: Open Browser
Go to **http://127.0.0.1:5000**

---

# Summary of All Files Changed

| File | What Changed | Why |
|---|---|---|
| [app.py](file:///c:/Program%20Files/Apache%20Software%20Foundation/Tomcat%2011.0/webapps/docApp/app.py) | Added 3 API endpoints + patient upsert + DB helper | Connect frontend to database |
| [app.html](file:///c:/Program%20Files/Apache%20Software%20Foundation/Tomcat%2011.0/webapps/docApp/templates/app.html) | Replaced hardcoded data with fetch() calls | Load data dynamically from DB |
| [listener.ora](file:///C:/app/theer/product/21c/homes/OraDB21Home1/network/admin/listener.ora) | Changed HOST from `10.251.6.6` to `localhost` | Fix listener crash |
| [tnsnames.ora](file:///C:/app/theer/product/21c/homes/OraDB21Home1/network/admin/tnsnames.ora) | Changed HOST from `10.251.6.6` to `localhost` | Fix connection routing |
| [register.sql](file:///c:/Program%20Files/Apache%20Software%20Foundation/Tomcat%2011.0/webapps/docApp/register.sql) | Set LOCAL_LISTENER + REGISTER | Register DB with listener |
