# Library Management System — DBMS Mini Project

## Tech Stack
- Frontend: HTML5, CSS3, Vanilla JS
- Backend: Python Flask
- Database: MySQL

## Setup Instructions

### 1. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 2. Set up MySQL database
Open MySQL Workbench or CLI and run:
```bash
mysql -u root -p < database.sql
```
Or paste the contents of `database.sql` into MySQL Workbench and execute.

### 3. Configure DB credentials
Open `app.py` and update the `DB_CONFIG` block:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'YOUR_MYSQL_PASSWORD',
    'database': 'library_db'
}
```

### 4. Run the app
```bash
python app.py
```
Visit: http://127.0.0.1:5000

### Default Login
- Username: `admin`
- Password: `admin123`

## Folder Structure
```
project/
├── app.py              # Flask routes and logic
├── database.sql        # MySQL schema + sample data
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── books.html
│   ├── add_book.html
│   ├── edit_book.html
│   ├── students.html
│   ├── add_student.html
│   ├── edit_student.html
│   ├── issue_book.html
│   ├── issued_list.html
│   └── return_book.html
└── static/
    ├── css/style.css
    └── js/main.js
```

## Fine Calculation
Rs. 2 per day after the due date.
