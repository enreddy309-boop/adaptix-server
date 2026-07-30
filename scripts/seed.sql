-- ADAPTIX Initial Seed Data

USE adaptix_db;

-- 1. Insert Initial User (admin / adaptix123)
INSERT INTO users (name, username, password_hash, role, last_login)
VALUES ('Erragari Nikhil Reddy', 'admin', 'adaptix123', 'TD ILP.Engineer.ILP', '2026-07-24 09:38:51')
ON DUPLICATE KEY UPDATE name=VALUES(name);

-- Also insert nikhil.reddy user for testing
INSERT INTO users (name, username, password_hash, role, last_login)
VALUES ('Erragari Nikhil Reddy', 'nikhil.reddy', 'adaptix123', 'TD ILP.Engineer.ILP', '2026-07-24 09:38:51')
ON DUPLICATE KEY UPDATE name=VALUES(name);

-- 2. Machines Seed Data
INSERT INTO machines (id, machine_code, machine_name, health_score, accumulation_risk, status) VALUES
(1, 'WD001', 'Wire Drawing', 95, 'LOW', 'HEALTHY'),
(2, 'CH002', 'Cold Heading', 82, 'MEDIUM', 'WARNING'),
(3, 'TR003', 'Thread Rolling', 68, 'HIGH', 'CRITICAL')
ON DUPLICATE KEY UPDATE machine_name=VALUES(machine_name);

-- 3. Parameters Seed Data
INSERT INTO parameters (parameter_code, parameter_name) VALUES
('temperature', 'Temperature'),
('vibration', 'Vibration'),
('rpm', 'RPM'),
('current', 'Current')
ON DUPLICATE KEY UPDATE parameter_name=VALUES(parameter_name);

-- 4. Accumulation Predictions
INSERT INTO accumulation_predictions (next_node, station_name, risk_level, predicted_time, confidence, queue_growth, potential_loss) VALUES
('Thread Rolling', 'Thread Rolling Station', 92, '12 min', 96, 14, 120);

-- 5. Queue Trend Data
INSERT INTO queue_trend_records (time_label, node1, node2, node3) VALUES
('08:00', 20, 40, 60),
('09:00', 25, 48, 72),
('10:00', 30, 55, 90),
('11:00', 28, 52, 85),
('12:00', 35, 60, 110);

-- 6. Production & Throughput Records
INSERT INTO production_records (recorded_at, total, accepted, rejected, throughput) VALUES
('2026-07-24 08:00:00', 1200, 1150, 50, 850),
('2026-07-24 09:00:00', 1350, 1300, 50, 910),
('2026-07-24 10:00:00', 1400, 1360, 40, 950),
('2026-07-24 11:00:00', 1280, 1230, 50, 880),
('2026-07-24 12:00:00', 1500, 1450, 50, 990);

-- 7. Maintenance Events
INSERT INTO maintenance_events (machine_name, activity, event_type, event_date) VALUES
('Thread Rolling', 'Bearing Replacement', 'UPCOMING', '2026-08-01'),
('Cold Heading', 'Belt Inspection', 'UPCOMING', '2026-08-05'),
('Wire Drawing', 'Die Cleaning', 'UPCOMING', '2026-08-10'),
('Cold Heading', 'Lubrication', 'HISTORY', '2026-07-10'),
('Wire Drawing', 'Calibration', 'HISTORY', '2026-07-05');

-- 8. Alerts Seed Data
INSERT INTO alerts (category, severity, title, message, time_label) VALUES
('DASHBOARD', 'CRITICAL', 'Accumulation Risk', 'Accumulation predicted at Thread Rolling', '2 min ago'),
('ACCUMULATION', 'CRITICAL', 'Bottleneck Warning', 'Accumulation predicted in 12 minutes.', '2 min ago'),
('INSIGHTS', 'critical', 'Accumulation Predicted', 'Thread Rolling queue expected to overflow in 12 minutes.', '2 min ago');

-- 9. Recommendations Seed Data
INSERT INTO recommendations (category, priority, title, description, message) VALUES
('ACCUMULATION', 'HIGH', 'Reduce Feed Rate', 'Reduce upstream feed rate by 8%', 'Reduce upstream feed rate by 8%'),
('INSIGHTS', 'HIGH', 'Reduce Feed Rate', 'Reduce upstream feed rate by 8% to prevent queue build-up.', 'Reduce upstream feed rate by 8%');

-- 10. Root Cause Factors
INSERT INTO root_causes (machine, parameter, impact) VALUES
('Thread Rolling', 'Speed', 42),
('Thread Rolling', 'Vibration', 28),
('Cold Heading', 'Temperature', 15);

-- 11. Historical Hotspots
INSERT INTO historical_hotspots (machine, events) VALUES
('Thread Rolling', 18),
('Cold Heading', 12),
('Wire Drawing', 3);

-- 12. Top Insights
INSERT INTO insights (category, message) VALUES
('DASHBOARD', 'Thread Rolling speed variation contributes 42% of accumulation risk.'),
('ACCUMULATION', 'Thread Rolling speed fluctuations contribute 42% of accumulation risk.');