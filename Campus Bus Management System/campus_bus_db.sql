
CREATE DATABASE IF NOT EXISTS campus_bus_db;

USE campus_bus_db;

-- 1. STUDENT ROUTE PREFERENCES

CREATE TABLE IF NOT EXISTS student_route_preferences (
    preference_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL UNIQUE,
    route_id INT NOT NULL,
    pickup_stop_id INT NOT NULL,
    preference_status VARCHAR(20) DEFAULT 'ACTIVE',

    FOREIGN KEY (student_id)
        REFERENCES students(student_id),

    FOREIGN KEY (route_id, pickup_stop_id)
        REFERENCES route_stops(route_id, stop_id)
);


-- 2. STUDENT TRIP ASSIGNMENTS

CREATE TABLE IF NOT EXISTS student_trip_assignments (
    assignment_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    trip_id INT NOT NULL,
    pickup_stop_id INT NOT NULL,
    assignment_status VARCHAR(20) DEFAULT 'ACTIVE',
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (student_id)
        REFERENCES students(student_id),

    FOREIGN KEY (trip_id)
        REFERENCES trips(trip_id),

    FOREIGN KEY (pickup_stop_id)
        REFERENCES stops(stop_id),

    UNIQUE (student_id, trip_id)
);


-- 3. BUS GPS LOCATION (FOR FUTURE USE)

CREATE TABLE IF NOT EXISTS bus_gps_locations (
    location_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    bus_id INT NOT NULL,
    trip_id INT NOT NULL,
    latitude DECIMAL(10,7),
    longitude DECIMAL(10,7),
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (bus_id)
        REFERENCES buses(bus_id),

    FOREIGN KEY (trip_id)
        REFERENCES trips(trip_id),

    INDEX idx_bus_tracking (bus_id, trip_id, recorded_at)
);


-- 4. ROUTE-WISE STUDENT DEMAND VIEW

CREATE OR REPLACE VIEW route_student_demand AS
SELECT
    r.route_id,
    r.route_name,
    COUNT(p.student_id) AS total_students
FROM routes r
LEFT JOIN student_route_preferences p
    ON r.route_id = p.route_id
    AND p.preference_status = 'ACTIVE'
GROUP BY r.route_id, r.route_name;


-- 5. BUS CAPACITY SUMMARY VIEW

CREATE OR REPLACE VIEW trip_capacity_summary AS
SELECT
    t.trip_id,
    b.bus_number,
    b.capacity,
    COUNT(a.assignment_id) AS assigned_students,
    b.capacity - COUNT(a.assignment_id) AS remaining_capacity
FROM trips t
JOIN buses b
    ON t.bus_id = b.bus_id
LEFT JOIN student_trip_assignments a
    ON t.trip_id = a.trip_id
    AND a.assignment_status = 'ACTIVE'
GROUP BY
    t.trip_id,
    b.bus_number,
    b.capacity;


-- 6. CHECK THE NEW TABLES AND VIEWS

SHOW TABLES;

SELECT * FROM route_student_demand;

SELECT * FROM trip_capacity_summary;

SHOW TABLES;

USE campus_bus_db;

CREATE TABLE IF NOT EXISTS notifications (
    notification_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    notification_title VARCHAR(100) NOT NULL,
    notification_message VARCHAR(255) NOT NULL,
    notification_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notification_status VARCHAR(20) DEFAULT 'UNREAD',

    FOREIGN KEY (student_id)
        REFERENCES students(student_id)
);

USE campus_bus_db;

SHOW TABLES;

SELECT * FROM students;
SELECT * FROM drivers;
SELECT * FROM buses;
SELECT * FROM routes;
SELECT * FROM stops;
SELECT * FROM route_stops;
SELECT * FROM trips;
SELECT * FROM student_route_preferences;
SELECT * FROM student_trip_assignments;
SELECT * FROM notifications;
SELECT * FROM bus_gps_locations;

SELECT * FROM route_student_demand;
SELECT * FROM trip_capacity_summary;

USE campus_bus_db;

CREATE TABLE IF NOT EXISTS user_accounts (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    role VARCHAR(20) NOT NULL,
    student_id INT,
    FOREIGN KEY (student_id) REFERENCES students(student_id)
);

INSERT IGNORE INTO user_accounts
(username, password, role)
VALUES ('admin', 'admin123', 'ADMIN');

USE campus_bus_db;

INSERT INTO user_accounts (username, password, role)
VALUES ('admin', 'admin123', 'ADMIN')
ON DUPLICATE KEY UPDATE
password = 'admin123',
role = 'ADMIN';

SELECT * FROM user_accounts;

CREATE TABLE stops (
    stop_id INT PRIMARY KEY,
    stop_name VARCHAR(100) NOT NULL
);

INSERT INTO stops (stop_id, stop_name)
VALUES
(1, 'Tambaram'),
(2, 'Chromepet'),
(3, 'Pallavaram'),
(4, 'Guindy');

SELECT
    rs.route_id,
    s.stop_name,
    rs.stop_order,
    rs.arrival_time
FROM route_stops rs
JOIN stops s
ON rs.stop_id = s.stop_id
ORDER BY rs.route_id, rs.stop_order;

USE campus_bus_db;

INSERT INTO trips
(bus_id, route_id, driver_id, trip_date,
 departure_time, arrival_time, trip_status)
VALUES
(1, 1, 1, '2026-12-05', '07:00:00', '07:45:00', 'SCHEDULED'),

(2, 2, 2, '2026-12-05', '07:30:00', '08:00:00', 'SCHEDULED'),

(1, 1, 1, '2026-12-06', '08:00:00', '08:45:00', 'SCHEDULED'),

(2, 2, 2, '2026-12-06', '09:00:00', '09:30:00', 'SCHEDULED'),

(1, 1, 1, '2026-12-07', '10:00:00', '10:45:00', 'SCHEDULED'),

(2, 2, 2, '2026-12-07', '11:00:00', '11:30:00', 'SCHEDULED'),

(1, 1, 1, '2026-12-08', '13:00:00', '13:45:00', 'SCHEDULED');

SELECT * FROM trips;

USE campus_bus_db;

SELECT * FROM students;
SELECT * FROM trips;
SELECT * FROM bus_seats;
DESCRIBE bookings;

SELECT * FROM bookings;
