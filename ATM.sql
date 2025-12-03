-- Create Database
CREATE DATABASE  flask;
USE flask;



-- Create Employee Table (Admin Login)
CREATE TABLE employee (
    emp_id VARCHAR(20) PRIMARY KEY,
    password VARCHAR(50) NOT NULL
);

-- Create Accounts Table (Customer Bank Accounts)
CREATE TABLE accounts (
    mob_no VARCHAR(15) UNIQUE NOT NULL,
    acc_no VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    balance INT DEFAULT 0
);

-- Insert Admin Login Credentials
INSERT INTO employee (emp_id, password)
VALUES ('admin101', '12345');

-- Insert Sample Accounts (Optional)
INSERT INTO accounts (mob_no, acc_no, name, balance) VALUES 
('9876543210', '1234567890', 'Sowmya', 5000),
('9123456789', '9876543211', 'Teja', 2500);

select * from accounts;
select * from employee;