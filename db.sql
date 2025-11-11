-- Run this in your local MySQL to create the database and table
CREATE DATABASE IF NOT EXISTS ankitasmakeovers_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ankitasmakeovers_db;


CREATE TABLE IF NOT EXISTS appointments (
id INT AUTO_INCREMENT PRIMARY KEY,
name VARCHAR(100) NOT NULL,
email VARCHAR(100) NOT NULL,
phone VARCHAR(20) NOT NULL,
service VARCHAR(100) NOT NULL,
date DATE NOT NULL,
message TEXT,
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
