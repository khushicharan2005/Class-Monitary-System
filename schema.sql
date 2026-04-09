CREATE DATABASE IF NOT EXISTS class_monitor_db;
USE class_monitor_db;

CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    reg_no VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    focus_score FLOAT DEFAULT 100.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS violations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_reg_no VARCHAR(50) NOT NULL,
    violation_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    image_path VARCHAR(255) NOT NULL,
    type VARCHAR(50) NOT NULL,
    FOREIGN KEY (student_reg_no) REFERENCES students(reg_no) ON DELETE CASCADE
);

-- Insert mock students for testing OpenCV face recognition mapping
INSERT INTO students (reg_no, name) VALUES
('REG001', 'John Doe'),
('REG002', 'Jane Smith'),
('REG003', 'Alice Johnson');
