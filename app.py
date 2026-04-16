from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import csv
import os

app = Flask(__name__)
app.secret_key = "secret123"

DB_NAME = 'database.db'


# ✅ INIT DATABASE (RUN ONLY ONCE)
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            g1 INTEGER,
            g2 INTEGER,
            g3 INTEGER
        )
    ''')

    # Load CSV only if table empty
    c.execute("SELECT COUNT(*) FROM students")
    count = c.fetchone()[0]

    if count == 0:
        try:
            with open('sample.csv', 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    c.execute(
                        'INSERT INTO students (name, g1, g2, g3) VALUES (?, ?, ?, ?)',
                        (row['name'], int(row['G1']), int(row['G2']), int(row['G3']))
                    )
        except FileNotFoundError:
            print("sample.csv not found, skipping initial data load")

    conn.commit()
    conn.close()


@app.route('/')
def index():
    return redirect(url_for('login'))


# 🔐 LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "admin":
            session['user'] = username
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error="Invalid credentials")

    return render_template('login.html')


# 🔒 DASHBOARD
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    # ✅ show latest student
    c.execute('SELECT * FROM students ORDER BY id DESC LIMIT 1')
    student = c.fetchone()

    conn.close()

    if not student:
        return "No data found", 404

    total = student['g1'] + student['g2'] + student['g3']
    percentage = round((total / 60) * 100, 2)
    sgpa = round(percentage / 9.5, 2)
    average = round(total / 3, 2)

    # Grade logic
    if percentage >= 90:
        grade = "A+"
    elif percentage >= 75:
        grade = "A"
    elif percentage >= 60:
        grade = "B"
    else:
        grade = "C"

    labels = ['G1', 'G2', 'G3']
    marks = [student['g1'], student['g2'], student['g3']]

    return render_template(
        'dashboard.html',
        student=student,
        percentage=percentage,
        sgpa=sgpa,
        average=average,
        grade=grade,
        labels=labels,
        marks_data=marks,
        total_obtained=total
    )


# ➕ ADD STUDENT
@app.route('/add_student', methods=['POST'])
def add_student():
    if 'user' not in session:
        return redirect(url_for('login'))

    name = request.form['name']
    g1 = int(request.form['g1'])
    g2 = int(request.form['g2'])
    g3 = int(request.form['g3'])

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute(
        'INSERT INTO students (name, g1, g2, g3) VALUES (?, ?, ?, ?)',
        (name, g1, g2, g3)
    )

    conn.commit()
    conn.close()

    return redirect(url_for('dashboard'))


# 🔓 LOGOUT
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# 🚀 RUN APP (FIXED FOR RENDER)
if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)