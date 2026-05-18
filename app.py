"""
Library Management System - Flask Backend
Author: Mini Project
Description: Full-stack Library Management System using Flask + MySQL
"""

import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from mysql.connector import errorcode
from datetime import date, timedelta
from functools import wraps

app = Flask(__name__)
app.secret_key = 'library_secret_key_2024'

# ─── Database Configuration ───────────────────────────────────────────────────
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_FILE = os.path.join(BASE_DIR, 'database.sql')
DB_CONFIG = {
    'host': '127.0.0.1',
    'port': '3306',
    'user': 'root',
    'password': 'root',    # Change to your MySQL root password
    'database': 'library_db'
}


def initialize_database():
    """Create the database and tables if they do not exist."""
    init_config = DB_CONFIG.copy()
    init_config.pop('database', None)

    db = None
    cur = None
    try:
        db = mysql.connector.connect(**init_config)
        cur = db.cursor()
        if not os.path.exists(DB_FILE):
            raise FileNotFoundError(f"Database schema file not found: {DB_FILE}")

        with open(DB_FILE, 'r', encoding='utf-8') as f:
            sql_commands = f.read()

        statements = []
        statement = []
        for line in sql_commands.splitlines():
            line = line.strip()
            if not line or line.startswith('--') or line.startswith('/*') or line.startswith('*/'):
                continue
            statement.append(line)
            if line.endswith(';'):
                sql = ' '.join(statement).rstrip(';').strip()
                if sql:
                    statements.append(sql)
                statement = []

        for sql in statements:
            cur.execute(sql)

        db.commit()
    finally:
        if cur:
            cur.close()
        if db:
            db.close()


def get_db():
    """Create and return a MySQL connection."""
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_BAD_DB_ERROR:
            initialize_database()
            return mysql.connector.connect(**DB_CONFIG)
        raise

# ─── Auth Decorator ────────────────────────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'logged_in' not in session:
            flash('Please login first.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# ─── Auth Routes ──────────────────────────────────────────────────────────────
@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'logged_in' in session:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password'].strip()
        try:
            db = get_db()
            cur = db.cursor(dictionary=True)
            cur.execute("SELECT * FROM admin WHERE username=%s AND password=%s", (username, password))
            admin = cur.fetchone()
            cur.close(); db.close()
            if admin:
                session['logged_in'] = True
                session['username'] = username
                flash('Welcome back, ' + username + '!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid username or password.', 'danger')
        except Exception as e:
            flash('Database error: ' + str(e), 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))

# ─── Dashboard ────────────────────────────────────────────────────────────────
@app.route('/dashboard')
@login_required
def dashboard():
    try:
        db = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT COUNT(*) AS total FROM books")
        total_books = cur.fetchone()['total']
        cur.execute("SELECT COUNT(*) AS total FROM students")
        total_students = cur.fetchone()['total']
        cur.execute("SELECT COUNT(*) AS total FROM issued_books WHERE status='issued'")
        total_issued = cur.fetchone()['total']
        cur.execute("SELECT COUNT(*) AS total FROM issued_books WHERE status='issued' AND due_date < CURDATE()")
        overdue = cur.fetchone()['total']
        cur.close(); db.close()
        return render_template('dashboard.html',
            total_books=total_books,
            total_students=total_students,
            total_issued=total_issued,
            overdue=overdue)
    except Exception as e:
        flash('Error loading dashboard: ' + str(e), 'danger')
        return render_template('dashboard.html', total_books=0, total_students=0, total_issued=0, overdue=0)

# ─── Book Management ──────────────────────────────────────────────────────────
@app.route('/books')
@login_required
def books():
    search = request.args.get('search', '').strip()
    try:
        db = get_db()
        cur = db.cursor(dictionary=True)
        if search:
            cur.execute("SELECT * FROM books WHERE title LIKE %s OR author LIKE %s",
                        ('%'+search+'%', '%'+search+'%'))
        else:
            cur.execute("SELECT * FROM books ORDER BY book_id")
        book_list = cur.fetchall()
        cur.close(); db.close()
    except Exception as e:
        flash('Error: ' + str(e), 'danger')
        book_list = []
    return render_template('books.html', books=book_list, search=search)

@app.route('/books/add', methods=['GET', 'POST'])
@login_required
def add_book():
    if request.method == 'POST':
        book_id = request.form['book_id'].strip()
        title   = request.form['title'].strip()
        author  = request.form['author'].strip()
        category= request.form['category'].strip()
        qty     = int(request.form['quantity'])
        try:
            db = get_db()
            cur = db.cursor()
            cur.execute("INSERT INTO books VALUES (%s,%s,%s,%s,%s,%s)",
                        (book_id, title, author, category, qty, qty))
            db.commit()
            cur.close(); db.close()
            flash('Book added successfully!', 'success')
            return redirect(url_for('books'))
        except mysql.connector.IntegrityError:
            flash('Book ID already exists.', 'danger')
        except Exception as e:
            flash('Error: ' + str(e), 'danger')
    return render_template('add_book.html')

@app.route('/books/edit/<book_id>', methods=['GET', 'POST'])
@login_required
def edit_book(book_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == 'POST':
        title    = request.form['title'].strip()
        author   = request.form['author'].strip()
        category = request.form['category'].strip()
        qty      = int(request.form['quantity'])
        try:
            cur.execute("UPDATE books SET title=%s, author=%s, category=%s, quantity=%s WHERE book_id=%s",
                        (title, author, category, qty, book_id))
            db.commit()
            flash('Book updated successfully!', 'success')
            return redirect(url_for('books'))
        except Exception as e:
            flash('Error: ' + str(e), 'danger')
    cur.execute("SELECT * FROM books WHERE book_id=%s", (book_id,))
    book = cur.fetchone()
    cur.close(); db.close()
    return render_template('edit_book.html', book=book)

@app.route('/books/delete/<book_id>')
@login_required
def delete_book(book_id):
    try:
        db = get_db()
        cur = db.cursor()
        cur.execute("DELETE FROM books WHERE book_id=%s", (book_id,))
        db.commit()
        cur.close(); db.close()
        flash('Book deleted successfully!', 'success')
    except Exception as e:
        flash('Error: ' + str(e), 'danger')
    return redirect(url_for('books'))

# ─── Student Management ───────────────────────────────────────────────────────
@app.route('/students')
@login_required
def students():
    search = request.args.get('search', '').strip()
    try:
        db = get_db()
        cur = db.cursor(dictionary=True)
        if search:
            cur.execute("SELECT * FROM students WHERE roll_no LIKE %s OR name LIKE %s",
                        ('%'+search+'%', '%'+search+'%'))
        else:
            cur.execute("SELECT * FROM students ORDER BY roll_no")
        student_list = cur.fetchall()
        cur.close(); db.close()
    except Exception as e:
        flash('Error: ' + str(e), 'danger')
        student_list = []
    return render_template('students.html', students=student_list, search=search)

@app.route('/students/add', methods=['GET', 'POST'])
@login_required
def add_student():
    if request.method == 'POST':
        roll_no = request.form['roll_no'].strip()
        name    = request.form['name'].strip()
        dept    = request.form['department'].strip()
        email   = request.form['email'].strip()
        try:
            db = get_db()
            cur = db.cursor()
            cur.execute("INSERT INTO students VALUES (%s,%s,%s,%s)", (roll_no, name, dept, email))
            db.commit()
            cur.close(); db.close()
            flash('Student added successfully!', 'success')
            return redirect(url_for('students'))
        except mysql.connector.IntegrityError:
            flash('Roll number or email already exists.', 'danger')
        except Exception as e:
            flash('Error: ' + str(e), 'danger')
    return render_template('add_student.html')

@app.route('/students/edit/<roll_no>', methods=['GET', 'POST'])
@login_required
def edit_student(roll_no):
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == 'POST':
        name  = request.form['name'].strip()
        dept  = request.form['department'].strip()
        email = request.form['email'].strip()
        try:
            cur.execute("UPDATE students SET name=%s, department=%s, email=%s WHERE roll_no=%s",
                        (name, dept, email, roll_no))
            db.commit()
            flash('Student updated successfully!', 'success')
            return redirect(url_for('students'))
        except Exception as e:
            flash('Error: ' + str(e), 'danger')
    cur.execute("SELECT * FROM students WHERE roll_no=%s", (roll_no,))
    student = cur.fetchone()
    cur.close(); db.close()
    return render_template('edit_student.html', student=student)

@app.route('/students/delete/<roll_no>')
@login_required
def delete_student(roll_no):
    try:
        db = get_db()
        cur = db.cursor()
        cur.execute("DELETE FROM students WHERE roll_no=%s", (roll_no,))
        db.commit()
        cur.close(); db.close()
        flash('Student deleted successfully!', 'success')
    except Exception as e:
        flash('Error: ' + str(e), 'danger')
    return redirect(url_for('students'))

# ─── Issue Book ───────────────────────────────────────────────────────────────
@app.route('/issue', methods=['GET', 'POST'])
@login_required
def issue_book():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM books WHERE available_qty > 0 ORDER BY title")
    available_books = cur.fetchall()
    cur.execute("SELECT * FROM students ORDER BY name")
    all_students = cur.fetchall()

    if request.method == 'POST':
        book_id    = request.form['book_id']
        roll_no    = request.form['roll_no']
        issue_date = request.form['issue_date']
        due_date   = request.form['due_date']
        try:
            # Check availability again before issuing
            cur.execute("SELECT available_qty FROM books WHERE book_id=%s", (book_id,))
            book = cur.fetchone()
            if not book or book['available_qty'] <= 0:
                flash('Book is not available for issue.', 'danger')
            else:
                cur.execute("INSERT INTO issued_books (book_id, roll_no, issue_date, due_date) VALUES (%s,%s,%s,%s)",
                            (book_id, roll_no, issue_date, due_date))
                cur.execute("UPDATE books SET available_qty = available_qty - 1 WHERE book_id=%s", (book_id,))
                db.commit()
                flash('Book issued successfully!', 'success')
                return redirect(url_for('issued_list'))
        except Exception as e:
            flash('Error: ' + str(e), 'danger')

    cur.close(); db.close()
    today = date.today().isoformat()
    default_due = (date.today() + timedelta(days=14)).isoformat()
    return render_template('issue_book.html', books=available_books, students=all_students,
                           today=today, default_due=default_due)

# ─── Issued Books List ────────────────────────────────────────────────────────
@app.route('/issued')
@login_required
def issued_list():
    try:
        db = get_db()
        cur = db.cursor(dictionary=True)
        # JOIN query to get full details
        cur.execute("""
            SELECT ib.issue_id, b.title, b.author, s.name AS student_name,
                   s.roll_no, ib.issue_date, ib.due_date, ib.return_date,
                   ib.fine, ib.status,
                   CASE WHEN ib.status='issued' AND ib.due_date < CURDATE()
                        THEN 'overdue' ELSE ib.status END AS display_status
            FROM issued_books ib
            JOIN books b ON ib.book_id = b.book_id
            JOIN students s ON ib.roll_no = s.roll_no
            ORDER BY ib.status ASC, ib.due_date ASC
        """)
        records = cur.fetchall()
        cur.close(); db.close()
    except Exception as e:
        flash('Error: ' + str(e), 'danger')
        records = []
    return render_template('issued_list.html', records=records, today=date.today())

# ─── Return Book ──────────────────────────────────────────────────────────────
@app.route('/return/<int:issue_id>', methods=['GET', 'POST'])
@login_required
def return_book(issue_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""
        SELECT ib.*, b.title, s.name AS student_name
        FROM issued_books ib
        JOIN books b ON ib.book_id = b.book_id
        JOIN students s ON ib.roll_no = s.roll_no
        WHERE ib.issue_id=%s
    """, (issue_id,))
    record = cur.fetchone()

    if request.method == 'POST':
        return_date = request.form['return_date']
        ret_d = date.fromisoformat(return_date)
        due_d = record['due_date']
        # Calculate fine: Rs. 2 per day after due date
        fine = 0.0
        if ret_d > due_d:
            overdue_days = (ret_d - due_d).days
            fine = overdue_days * 2.0
        try:
            cur.execute("""UPDATE issued_books
                           SET return_date=%s, fine=%s, status='returned'
                           WHERE issue_id=%s""", (return_date, fine, issue_id))
            cur.execute("UPDATE books SET available_qty = available_qty + 1 WHERE book_id=%s",
                        (record['book_id'],))
            db.commit()
            if fine > 0:
                flash(f'Book returned. Fine charged: Rs. {fine:.2f}', 'warning')
            else:
                flash('Book returned successfully. No fine.', 'success')
            return redirect(url_for('issued_list'))
        except Exception as e:
            flash('Error: ' + str(e), 'danger')

    cur.close(); db.close()
    today = date.today().isoformat()
    return render_template('return_book.html', record=record, today=today)

# ─── Run ──────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=True)
