-- CertifyFlow Database Initialization Script
-- This script runs automatically when the MySQL container starts for the first time

-- Use the database (already created by Docker)
USE automation_certificates;

-- Create admin table for authentication
CREATE TABLE IF NOT EXISTS admin (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create certificate template table
CREATE TABLE IF NOT EXISTS certificate_template (
    id INT AUTO_INCREMENT PRIMARY KEY,
    file_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Create students table
CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    grade VARCHAR(10),
    certificate_id VARCHAR(100) UNIQUE,
    certificate_path VARCHAR(500),
    status VARCHAR(100) DEFAULT 'Not Sent',
    reason TEXT,
    sent_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_email (email),
    INDEX idx_certificate_id (certificate_id),
    INDEX idx_status (status)
);

-- Create email logs table for tracking
CREATE TABLE IF NOT EXISTS email_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT,
    email VARCHAR(255) NOT NULL,
    subject VARCHAR(500),
    status VARCHAR(50) DEFAULT 'pending',
    error_message TEXT,
    sent_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE SET NULL
);

-- Insert default admin user (change password after first login!)
-- Default credentials: admin@certifyflow.com / admin123
INSERT INTO admin (email, password) VALUES ('admin@certifyflow.com', 'admin123')
ON DUPLICATE KEY UPDATE email = email;

-- Grant permissions to the application user
GRANT ALL PRIVILEGES ON automation_certificates.* TO 'certifyflow'@'%';
FLUSH PRIVILEGES;
