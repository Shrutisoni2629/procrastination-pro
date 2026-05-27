-- ============================================================
-- Procrastination Detector - Database Schema
-- MySQL 8.0 Compatible
-- Run this in MySQL Workbench before starting the app
-- ============================================================

CREATE DATABASE IF NOT EXISTS procrastination_db;
USE procrastination_db;

-- ── USERS TABLE ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100)        NOT NULL,
    email         VARCHAR(150)        UNIQUE NOT NULL,
    password_hash VARCHAR(255)        NOT NULL,
    created_at    DATETIME            DEFAULT CURRENT_TIMESTAMP,
    last_login    DATETIME            NULL
);

-- ── TASKS TABLE ───────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS tasks (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    user_id      INT                 NOT NULL,
    task_name    VARCHAR(200)        NOT NULL,
    category     VARCHAR(50)         DEFAULT 'General',
    priority     ENUM('High','Medium','Low') DEFAULT 'Medium',
    status       ENUM('Pending','In Progress','Completed','Rescheduled') DEFAULT 'Pending',
    deadline     DATE                NULL,
    assigned_on  DATE                DEFAULT (CURRENT_DATE),
    completed_on DATE                NULL,
    time_spent   FLOAT               DEFAULT 0.0,  -- hours
    notes        TEXT                NULL,
    created_at   DATETIME            DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ── ACTIVITY LOGS TABLE ───────────────────────────────────────
CREATE TABLE IF NOT EXISTS activity_logs (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT          NOT NULL,
    action     VARCHAR(200) NOT NULL,
    timestamp  DATETIME     DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ── DUMMY DATA ────────────────────────────────────────────────
-- Passwords are hashed versions of "Password@123"
INSERT INTO users (name, email, password_hash) VALUES
('Arjun Sharma',  'arjun@demo.com',  'pbkdf2:sha256:600000$demo$hashedpassword1'),
('Priya Mehta',   'priya@demo.com',  'pbkdf2:sha256:600000$demo$hashedpassword2'),
('Rahul Verma',   'rahul@demo.com',  'pbkdf2:sha256:600000$demo$hashedpassword3'),
('Sneha Kapoor',  'sneha@demo.com',  'pbkdf2:sha256:600000$demo$hashedpassword4');

-- NOTE: Use the app signup to create real users with proper hashed passwords.
-- Dummy users above are for schema demo only.
