-- Create Calculator Database
CREATE DATABASE IF NOT EXISTS calculator_db;
USE calculator_db;

-- Create Calculation History Table
CREATE TABLE IF NOT EXISTS history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    expression VARCHAR(255) NOT NULL,
    result VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
