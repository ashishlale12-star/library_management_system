-- Library Management System - Database Schema
-- Run this file in MySQL to set up the database

CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;

-- Admin/Librarian table
CREATE TABLE IF NOT EXISTS admin (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);


-- Books table
CREATE TABLE IF NOT EXISTS books (
    book_id VARCHAR(20) PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    author VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    available_qty INT NOT NULL DEFAULT 1
);

-- Students table
CREATE TABLE IF NOT EXISTS students (
    roll_no VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    department VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE
);

-- Issued Books table (with FK constraints)
CREATE TABLE IF NOT EXISTS issued_books (
    issue_id INT AUTO_INCREMENT PRIMARY KEY,
    book_id VARCHAR(20) NOT NULL,
    roll_no VARCHAR(20) NOT NULL,
    issue_date DATE NOT NULL,
    due_date DATE NOT NULL,
    return_date DATE DEFAULT NULL,
    fine DECIMAL(10,2) DEFAULT 0.00,
    status ENUM('issued', 'returned') DEFAULT 'issued',
    FOREIGN KEY (book_id) REFERENCES books(book_id) ON DELETE CASCADE,
    FOREIGN KEY (roll_no) REFERENCES students(roll_no) ON DELETE CASCADE
);

-- Default admin credentials (username: admin, password: admin123)
INSERT IGNORE INTO admin (username, password) VALUES ('admin', 'admin123');

-- Sample data for books
INSERT IGNORE INTO books VALUES
('B001', 'Database Management Systems', 'Ramakrishnan', 'Computer Science', 5, 5),
('B002', 'Operating System Concepts', 'Silberschatz', 'Computer Science', 3, 3),
('B003', 'Data Structures', 'Mark Allen Weiss', 'Computer Science', 4, 4),
('B004', 'Computer Networks', 'Tanenbaum', 'Networking', 2, 2),
('B005', 'Discrete Mathematics', 'Kenneth Rosen', 'Mathematics', 6, 6);

-- Sample students
INSERT IGNORE INTO students VALUES
('CS001', 'Alice Johnson', 'Computer Science', 'alice@example.com'),
('CS002', 'Bob Smith', 'Computer Science', 'bob@example.com'),
('EC001', 'Carol White', 'Electronics', 'carol@example.com');
