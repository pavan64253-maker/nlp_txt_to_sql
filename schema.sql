-- 1. Create the database
CREATE DATABASE IF NOT EXISTS company_db;
USE company_db;

-- 2. Create the employees table
DROP TABLE IF EXISTS employees;
CREATE TABLE IF NOT EXISTS employees (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    department VARCHAR(50) NOT NULL,
    salary DECIMAL(10, 2) NOT NULL,
    city VARCHAR(50) NOT NULL
);

-- 3. Insert sample employee records (clear old rows first if re-running)
TRUNCATE TABLE employees;

INSERT INTO employees (name, department, salary, city) VALUES
('Aarav Sharma', 'IT', 75000.00, 'Hyderabad'),
('Priya Reddy', 'HR', 48000.00, 'Bengaluru'),
('Rohan Verma', 'IT', 92000.00, 'Pune'),
('Sneha Nair', 'Finance', 65000.00, 'Chennai'),
('Karthik Rao', 'Sales', 42000.00, 'Hyderabad'),
('Ananya Gupta', 'IT', 58000.00, 'Mumbai'),
('Vikram Patel', 'Finance', 81000.00, 'Ahmedabad'),
('Divya Menon', 'HR', 52000.00, 'Kochi');

-- 4. Create a separate SELECT-only MySQL user for AI-generated queries
CREATE USER IF NOT EXISTS 'ai_reader'@'localhost' IDENTIFIED BY 'Reader@123';
ALTER USER 'ai_reader'@'localhost' IDENTIFIED BY 'Reader@123';
GRANT SELECT ON company_db.* TO 'ai_reader'@'localhost';
FLUSH PRIVILEGES;
