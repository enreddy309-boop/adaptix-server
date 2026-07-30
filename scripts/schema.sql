-- ADAPTIX MySQL Database Schema

CREATE DATABASE IF NOT EXISTS adaptix_db;
USE adaptix_db;

-- 1. Users Table
CREATE TABLE IF NOT EXISTS users (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    username VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(255) NOT NULL,
    last_login DATETIME NULL
);

-- 2. User Sessions Table (For Refresh Token storage in MySQL)
CREATE TABLE IF NOT EXISTS user_sessions (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    refresh_token VARCHAR(1000) NOT NULL,
    expires_at DATETIME NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 3. Machines Table
CREATE TABLE IF NOT EXISTS machines (
    id INT AUTO_INCREMENT PRIMARY KEY,
    machine_code VARCHAR(50) NOT NULL UNIQUE,
    machine_name VARCHAR(255) NOT NULL,
    health_score INT DEFAULT 100,
    accumulation_risk VARCHAR(50) DEFAULT 'LOW',
    status VARCHAR(50) DEFAULT 'HEALTHY'
);

-- 4. Parameters Table
CREATE TABLE IF NOT EXISTS parameters (
    id INT AUTO_INCREMENT PRIMARY KEY,
    parameter_code VARCHAR(100) NOT NULL UNIQUE,
    parameter_name VARCHAR(255) NOT NULL
);

-- 5. Telemetry Table (Telemetry Data as requested)
CREATE TABLE IF NOT EXISTS telemetry (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    machine_id VARCHAR(50) NOT NULL,
    temperature FLOAT NOT NULL,
    vibration FLOAT NOT NULL,
    rpm FLOAT NOT NULL,
    current FLOAT NOT NULL,
    production_count INT NOT NULL,
    queue_length INT NOT NULL,
    processing_rate FLOAT NOT NULL,
    INDEX idx_telemetry_timestamp (timestamp),
    INDEX idx_telemetry_machine (machine_id)
);

-- 6. Actions Table
CREATE TABLE IF NOT EXISTS actions (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    action_type VARCHAR(50) NOT NULL,
    category VARCHAR(50) NOT NULL, -- defines whether related to maintenance or accumulation status
    severity VARCHAR(50) NOT NULL, -- 0 to 100% or severity score
    machine_id INT NULL,
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'ACTIVE',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at DATETIME NULL,
    FOREIGN KEY (machine_id) REFERENCES machines(id) ON DELETE SET NULL,
    INDEX idx_actions_type (action_type),
    INDEX idx_actions_category (category),
    INDEX idx_actions_severity (severity),
    INDEX idx_actions_status (status),
    INDEX idx_actions_created_at (created_at)
);

-- 7. Production Records Table
CREATE TABLE IF NOT EXISTS production_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    recorded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total INT NOT NULL DEFAULT 0,
    accepted INT NOT NULL DEFAULT 0,
    rejected INT NOT NULL DEFAULT 0,
    throughput FLOAT NOT NULL DEFAULT 0,
    INDEX idx_production_recorded_at (recorded_at)
);

-- 8. Maintenance Events Table
CREATE TABLE IF NOT EXISTS maintenance_events (
    id INT AUTO_INCREMENT PRIMARY KEY,
    machine_name VARCHAR(255) NOT NULL,
    activity VARCHAR(255) NOT NULL,
    event_type VARCHAR(50) NOT NULL, -- 'UPCOMING' or 'HISTORY'
    event_date VARCHAR(50) NOT NULL
);

-- 9. Accumulation Predictions Table
CREATE TABLE IF NOT EXISTS accumulation_predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    next_node VARCHAR(255) NOT NULL,
    station_name VARCHAR(255) NOT NULL,
    risk_level INT NOT NULL,
    predicted_time VARCHAR(50) NOT NULL,
    confidence INT NOT NULL,
    queue_growth INT NOT NULL,
    potential_loss INT NOT NULL
);

-- 10. Queue Trend Records Table
CREATE TABLE IF NOT EXISTS queue_trend_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    time_label VARCHAR(50) NOT NULL,
    node1 INT NOT NULL,
    node2 INT NOT NULL,
    node3 INT NOT NULL
);

-- 11. Alerts Table
CREATE TABLE IF NOT EXISTS alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category VARCHAR(50) NOT NULL, -- 'DASHBOARD', 'ACCUMULATION', 'INSIGHTS'
    severity VARCHAR(50) NOT NULL, -- 'CRITICAL', 'WARNING', 'INFO'
    title VARCHAR(255) NULL,
    message TEXT NOT NULL,
    time_label VARCHAR(50) NULL
);

-- 12. Recommendations Table
CREATE TABLE IF NOT EXISTS recommendations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category VARCHAR(50) NOT NULL, -- 'ACCUMULATION', 'INSIGHTS'
    priority VARCHAR(50) NULL,
    title VARCHAR(255) NULL,
    description TEXT NULL,
    message TEXT NULL
);

-- 13. Root Cause Breakdown Table
CREATE TABLE IF NOT EXISTS root_causes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    machine VARCHAR(255) NOT NULL,
    parameter VARCHAR(255) NOT NULL,
    impact INT NOT NULL
);

-- 14. Historical Hotspots Table
CREATE TABLE IF NOT EXISTS historical_hotspots (
    id INT AUTO_INCREMENT PRIMARY KEY,
    machine VARCHAR(255) NOT NULL,
    events INT NOT NULL
);

-- 15. Top Insights Table
CREATE TABLE IF NOT EXISTS insights (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category VARCHAR(50) NOT NULL,
    message TEXT NOT NULL
);