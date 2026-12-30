CREATE DATABASE IF NOT EXISTS drug_testing;
USE drug_testing;
CREATE TABLE IF NOT EXISTS users (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100) NOT NULL,
 email VARCHAR(120) NOT NULL UNIQUE, password_hash VARCHAR(255) NOT NULL,
 role ENUM('officer','supervisor','admin') NOT NULL DEFAULT 'officer', created_at DATETIME DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS test_kits (id INT PRIMARY KEY, name VARCHAR(100) NOT NULL, instructions TEXT NOT NULL, wait_seconds INT NOT NULL);
CREATE TABLE IF NOT EXISTS colour_references (id INT PRIMARY KEY, kit_id INT NOT NULL, label VARCHAR(50) NOT NULL,
 result ENUM('Positive','Negative') NOT NULL, r INT NOT NULL, g INT NOT NULL, b INT NOT NULL, FOREIGN KEY (kit_id) REFERENCES test_kits(id));
CREATE TABLE IF NOT EXISTS cases (id INT AUTO_INCREMENT PRIMARY KEY, case_no VARCHAR(50) NOT NULL UNIQUE, sample_desc VARCHAR(255) NOT NULL,
 user_id INT NOT NULL, created_at DATETIME DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (user_id) REFERENCES users(id));
CREATE TABLE IF NOT EXISTS test_results (id INT AUTO_INCREMENT PRIMARY KEY, case_id INT NOT NULL, kit_id INT NOT NULL,
 result VARCHAR(20) NOT NULL, rgb VARCHAR(20) NOT NULL, latitude DOUBLE, longitude DOUBLE, photo VARCHAR(100) NOT NULL,
 photo_hash CHAR(64) NOT NULL, created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY (case_id) REFERENCES cases(id), FOREIGN KEY (kit_id) REFERENCES test_kits(id));
CREATE TABLE IF NOT EXISTS audit_logs (id INT AUTO_INCREMENT PRIMARY KEY, user_id INT NOT NULL, action VARCHAR(255) NOT NULL,
 created_at DATETIME DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (user_id) REFERENCES users(id));
-- DEMO values only. Replace with your kit manufacturer's instructions and colour chart.
INSERT IGNORE INTO test_kits VALUES (1,'Demo Kit A','Follow the leaflet supplied with the kit. Then photograph the reaction next to a white card.',30);
INSERT IGNORE INTO colour_references VALUES (1,1,'Demo purple','Positive',110,50,140),(2,1,'Demo clear','Negative',215,210,200);
