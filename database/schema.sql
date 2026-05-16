
-- HOTEL MANAGEMENT SYSTEM DATABASE SCHEMA

-- Create Database and use it
CREATE DATABASE IF NOT EXISTS hotel_management_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
USE hotel_management_db;

-- Drop existing tables if the schema is being re-run
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS rooms;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS staff;

-- TABLE: CUSTOMERS
CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    phone VARCHAR(20) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    address VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_customer_phone CHECK (CHAR_LENGTH(phone) >= 10),
    CONSTRAINT chk_customer_email CHECK (email LIKE '%@%.%')
) ENGINE=InnoDB;

-- TABLE: ROOMS
CREATE TABLE rooms (
    room_id INT AUTO_INCREMENT PRIMARY KEY,
    room_number VARCHAR(10) NOT NULL UNIQUE,
    room_type ENUM('Single','Double','Suite','Deluxe','Standard') NOT NULL DEFAULT 'Standard',
    category ENUM('Standard','Deluxe','Suite') NOT NULL DEFAULT 'Standard',
    capacity TINYINT UNSIGNED NOT NULL DEFAULT 2,
    price DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    status ENUM('Available','Occupied','Maintenance','Reserved') NOT NULL DEFAULT 'Available',
    description VARCHAR(512),
    amenities VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_room_capacity CHECK (capacity > 0),
    CONSTRAINT chk_room_price CHECK (price >= 0)
) ENGINE=InnoDB;

-- TABLE: STAFF (Optional)
CREATE TABLE staff (
    staff_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(80) NOT NULL,
    last_name VARCHAR(80) NOT NULL,
    role ENUM('Manager','Receptionist','Housekeeping','Maintenance') NOT NULL DEFAULT 'Receptionist',
    phone VARCHAR(20) UNIQUE,
    email VARCHAR(120) UNIQUE,
    hired_on DATE NOT NULL,
    status ENUM('Active','Inactive') NOT NULL DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_staff_phone CHECK (phone IS NULL OR CHAR_LENGTH(phone) >= 10)
) ENGINE=InnoDB;

-- TABLE: BOOKINGS
CREATE TABLE bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    room_id INT NOT NULL,
    check_in DATE NOT NULL,
    check_out DATE NOT NULL,
    number_of_guests TINYINT UNSIGNED NOT NULL DEFAULT 1,
    subtotal DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    tax_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    total_price DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    special_requests VARCHAR(512),
    booking_status ENUM('Confirmed','Checked-In','Checked-Out','Cancelled') NOT NULL DEFAULT 'Confirmed',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_booking_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE,
    CONSTRAINT fk_booking_room FOREIGN KEY (room_id) REFERENCES rooms(room_id) ON DELETE RESTRICT,
    CONSTRAINT chk_booking_dates CHECK (check_out > check_in),
    CONSTRAINT chk_booking_guests CHECK (number_of_guests > 0),
    CONSTRAINT chk_booking_price CHECK (subtotal >= 0 AND tax_amount >= 0 AND total_price >= 0)
) ENGINE=InnoDB;

-- TABLE: PAYMENTS
CREATE TABLE payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    payment_method ENUM('Credit Card','Debit Card','Cash','Online Transfer') NOT NULL,
    payment_status ENUM('Pending','Completed','Failed','Refunded') NOT NULL DEFAULT 'Completed',
    transaction_id VARCHAR(100),
    notes VARCHAR(512),
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_payment_booking FOREIGN KEY (booking_id) REFERENCES bookings(booking_id) ON DELETE CASCADE,
    CONSTRAINT chk_payment_amount CHECK (amount > 0)
) ENGINE=InnoDB;

-- Indexes
CREATE INDEX idx_customers_email ON customers(email);
CREATE INDEX idx_customers_phone ON customers(phone);
CREATE INDEX idx_rooms_status ON rooms(status);
CREATE INDEX idx_rooms_category ON rooms(category);
CREATE INDEX idx_bookings_dates ON bookings(check_in, check_out);
CREATE INDEX idx_bookings_status ON bookings(booking_status);
CREATE INDEX idx_payments_status ON payments(payment_status);

-- FUNCTIONS
DROP FUNCTION IF EXISTS fn_booking_nights;
DELIMITER $$
CREATE FUNCTION fn_booking_nights(p_check_in DATE, p_check_out DATE)
RETURNS INT DETERMINISTIC
BEGIN
    RETURN GREATEST(DATEDIFF(p_check_out, p_check_in), 0);
END$$
DELIMITER ;

DROP FUNCTION IF EXISTS fn_calculate_tax;
DELIMITER $$
CREATE FUNCTION fn_calculate_tax(p_amount DECIMAL(10,2), p_tax_rate DECIMAL(5,2))
RETURNS DECIMAL(10,2) DETERMINISTIC
BEGIN
    RETURN ROUND(p_amount * p_tax_rate, 2);
END$$
DELIMITER ;

DROP FUNCTION IF EXISTS fn_calculate_bill;
DELIMITER $$
CREATE FUNCTION fn_calculate_bill(
    p_check_in DATE,
    p_check_out DATE,
    p_room_price DECIMAL(10,2),
    p_tax_rate DECIMAL(5,2)
)
RETURNS DECIMAL(10,2) DETERMINISTIC
BEGIN
    DECLARE v_nights INT DEFAULT fn_booking_nights(p_check_in, p_check_out);
    DECLARE v_subtotal DECIMAL(10,2) DEFAULT ROUND(p_room_price * v_nights, 2);
    DECLARE v_tax DECIMAL(10,2) DEFAULT fn_calculate_tax(v_subtotal, p_tax_rate);
    RETURN ROUND(v_subtotal + v_tax, 2);
END$$
DELIMITER ;

-- STORED PROCEDURES
DROP PROCEDURE IF EXISTS sp_create_booking;
DELIMITER $$
CREATE PROCEDURE sp_create_booking(
    IN p_customer_id INT,
    IN p_room_id INT,
    IN p_check_in DATE,
    IN p_check_out DATE,
    IN p_guests INT,
    IN p_special_requests VARCHAR(512),
    OUT p_booking_id INT
)
BEGIN
    DECLARE v_room_price DECIMAL(10,2);
    DECLARE v_capacity INT;
    DECLARE v_status ENUM('Available','Occupied','Maintenance','Reserved');
    DECLARE v_nights INT;
    DECLARE v_subtotal DECIMAL(10,2);
    DECLARE v_tax DECIMAL(10,2);
    DECLARE v_total DECIMAL(10,2);
    DECLARE v_conflict_count INT DEFAULT 0;

    SET p_booking_id = NULL;

    IF p_check_out <= p_check_in THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Check-out date must be after check-in date';
    END IF;

    IF p_guests <= 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Number of guests must be greater than 0';
    END IF;

    SELECT price, capacity, status
    INTO v_room_price, v_capacity, v_status
    FROM rooms
    WHERE room_id = p_room_id
    FOR UPDATE;

    IF v_room_price IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Room not found';
    END IF;

    IF v_capacity < p_guests THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Selected room cannot accommodate the requested number of guests';
    END IF;

    IF v_status = 'Maintenance' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Selected room is under maintenance';
    END IF;

    SELECT COUNT(*) INTO v_conflict_count
    FROM bookings
    WHERE room_id = p_room_id
      AND booking_status IN ('Confirmed','Checked-In')
      AND p_check_in < check_out
      AND p_check_out > check_in;

    IF v_conflict_count > 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Selected room is not available for the requested period';
    END IF;

    SET v_nights = fn_booking_nights(p_check_in, p_check_out);
    SET v_subtotal = ROUND(v_room_price * v_nights, 2);
    SET v_tax = fn_calculate_tax(v_subtotal, 0.10);
    SET v_total = ROUND(v_subtotal + v_tax, 2);

    START TRANSACTION;
        INSERT INTO bookings (
            customer_id,
            room_id,
            check_in,
            check_out,
            number_of_guests,
            subtotal,
            tax_amount,
            total_price,
            special_requests,
            booking_status
        ) VALUES (
            p_customer_id,
            p_room_id,
            p_check_in,
            p_check_out,
            p_guests,
            v_subtotal,
            v_tax,
            v_total,
            p_special_requests,
            'Confirmed'
        );

        SET p_booking_id = LAST_INSERT_ID();
        UPDATE rooms SET status = 'Occupied' WHERE room_id = p_room_id;
    COMMIT;
END$$
DELIMITER ;

DROP PROCEDURE IF EXISTS sp_checkout_booking;
DELIMITER $$
CREATE PROCEDURE sp_checkout_booking(
    IN p_booking_id INT,
    OUT p_success TINYINT
)
BEGIN
    DECLARE v_room_id INT;
    DECLARE v_status ENUM('Confirmed','Checked-In','Checked-Out','Cancelled');

    SET p_success = 0;

    SELECT room_id, booking_status
    INTO v_room_id, v_status
    FROM bookings
    WHERE booking_id = p_booking_id
    FOR UPDATE;

    IF v_room_id IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Booking not found';
    END IF;

    IF v_status NOT IN ('Confirmed','Checked-In') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Booking cannot be checked out in its current status';
    END IF;

    UPDATE bookings
    SET booking_status = 'Checked-Out'
    WHERE booking_id = p_booking_id;

    IF NOT EXISTS (
        SELECT 1
        FROM bookings
        WHERE room_id = v_room_id
          AND booking_status IN ('Confirmed','Checked-In')
          AND booking_id != p_booking_id
          AND check_out > CURDATE()
    ) THEN
        UPDATE rooms SET status = 'Available' WHERE room_id = v_room_id;
    END IF;

    SET p_success = 1;
END$$
DELIMITER ;

DROP PROCEDURE IF EXISTS sp_cancel_booking;
DELIMITER $$
CREATE PROCEDURE sp_cancel_booking(
    IN p_booking_id INT,
    OUT p_success TINYINT
)
BEGIN
    DECLARE v_room_id INT;
    DECLARE v_status ENUM('Confirmed','Checked-In','Checked-Out','Cancelled');

    SET p_success = 0;

    SELECT room_id, booking_status
    INTO v_room_id, v_status
    FROM bookings
    WHERE booking_id = p_booking_id
    FOR UPDATE;

    IF v_room_id IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Booking not found';
    END IF;

    IF v_status NOT IN ('Confirmed','Checked-In') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Booking cannot be cancelled in its current status';
    END IF;

    UPDATE bookings
    SET booking_status = 'Cancelled'
    WHERE booking_id = p_booking_id;

    IF NOT EXISTS (
        SELECT 1
        FROM bookings
        WHERE room_id = v_room_id
          AND booking_status IN ('Confirmed','Checked-In')
          AND booking_id != p_booking_id
          AND check_out > CURDATE()
    ) THEN
        UPDATE rooms SET status = 'Available' WHERE room_id = v_room_id;
    END IF;

    SET p_success = 1;
END$$
DELIMITER ;

-- TRIGGERS
DROP TRIGGER IF EXISTS trg_after_booking_insert;
DELIMITER $$
CREATE TRIGGER trg_after_booking_insert
AFTER INSERT ON bookings
FOR EACH ROW
BEGIN
    IF NEW.booking_status IN ('Confirmed','Checked-In') THEN
        UPDATE rooms SET status = 'Occupied' WHERE room_id = NEW.room_id;
    END IF;
END$$
DELIMITER ;

DROP TRIGGER IF EXISTS trg_after_booking_update;
DELIMITER $$
CREATE TRIGGER trg_after_booking_update
AFTER UPDATE ON bookings
FOR EACH ROW
BEGIN
    IF NEW.booking_status IN ('Cancelled','Checked-Out') THEN
        IF NOT EXISTS (
            SELECT 1
            FROM bookings
            WHERE room_id = NEW.room_id
              AND booking_status IN ('Confirmed','Checked-In')
              AND booking_id != NEW.booking_id
              AND check_out > CURDATE()
        ) THEN
            UPDATE rooms SET status = 'Available' WHERE room_id = NEW.room_id;
        END IF;
    END IF;

    IF NEW.booking_status = 'Checked-In' THEN
        UPDATE rooms SET status = 'Occupied' WHERE room_id = NEW.room_id;
    END IF;
END$$
DELIMITER ;

-- VIEWS
CREATE OR REPLACE VIEW available_rooms_view AS
SELECT room_id, room_number, room_type, category, capacity, price, status, description, amenities
FROM rooms
WHERE status = 'Available';

CREATE OR REPLACE VIEW occupied_rooms_view AS
SELECT room_id, room_number, room_type, category, capacity, price, status, description, amenities
FROM rooms
WHERE status = 'Occupied';

CREATE OR REPLACE VIEW booking_history_view AS
SELECT
    b.booking_id,
    b.customer_id,
    c.full_name AS customer_name,
    b.room_id,
    r.room_number,
    r.room_type,
    r.category,
    b.check_in,
    b.check_out,
    b.number_of_guests,
    b.subtotal,
    b.tax_amount,
    b.total_price,
    b.special_requests,
    b.booking_status,
    b.created_at
FROM bookings b
JOIN customers c ON b.customer_id = c.customer_id
JOIN rooms r ON b.room_id = r.room_id;

CREATE OR REPLACE VIEW monthly_payments_summary AS
SELECT
    YEAR(payment_date) AS year,
    MONTH(payment_date) AS month,
    SUM(amount) AS total_earned
FROM payments
WHERE payment_status = 'Completed'
GROUP BY YEAR(payment_date), MONTH(payment_date)
ORDER BY YEAR(payment_date), MONTH(payment_date);

-- SAMPLE DATA
INSERT INTO customers (full_name, phone, email, address) VALUES
('John Smith', '1234567890', 'john.smith@email.com', '123 Main Street, New York, NY'),
('Emma Johnson', '9876543210', 'emma.johnson@email.com', '456 Oak Avenue, Los Angeles, CA'),
('Michael Brown', '5555555555', 'michael.brown@email.com', '789 Pine Road, Chicago, IL'),
('Sarah Davis', '4444444444', 'sarah.davis@email.com', '321 Elm Street, Houston, TX'),
('Robert Wilson', '3333333333', 'robert.wilson@email.com', '654 Maple Drive, Phoenix, AZ');

INSERT INTO rooms (room_number, room_type, category, capacity, price, status, description, amenities) VALUES
('101', 'Single', 'Standard', 1, 80.00, 'Available', 'Comfortable single room with city view', 'WiFi, AC, TV, Bathroom'),
('102', 'Double', 'Standard', 2, 120.00, 'Available', 'Spacious double room', 'WiFi, AC, TV, Double Bed, Bathroom'),
('103', 'Suite', 'Suite', 4, 200.00, 'Available', 'Luxury suite with living area', 'WiFi, AC, TV, Kitchen, Bathroom, Sitting Area'),
('104', 'Deluxe', 'Deluxe', 2, 150.00, 'Available', 'Premium deluxe room', 'WiFi, AC, Premium TV, Mini Bar, Bathroom'),
('105', 'Double', 'Standard', 2, 120.00, 'Available', 'Standard double room', 'WiFi, AC, TV, Double Bed, Bathroom'),
('106', 'Single', 'Standard', 1, 80.00, 'Maintenance', 'Single room under maintenance', 'WiFi, AC, TV, Bathroom'),
('107', 'Suite', 'Suite', 4, 200.00, 'Available', 'Luxury suite with terrace', 'WiFi, AC, TV, Kitchen, Bathroom, Terrace'),
('108', 'Double', 'Standard', 2, 120.00, 'Available', 'Comfortable double room', 'WiFi, AC, TV, Double Bed, Bathroom');

INSERT INTO bookings (customer_id, room_id, check_in, check_out, number_of_guests, subtotal, tax_amount, total_price, booking_status) VALUES
(1, 101, '2026-05-10', '2026-05-12', 1, 160.00, 16.00, 176.00, 'Confirmed'),
(2, 102, '2026-05-15', '2026-05-18', 2, 360.00, 36.00, 396.00, 'Confirmed'),
(3, 103, '2026-05-20', '2026-05-23', 3, 600.00, 60.00, 660.00, 'Confirmed'),
(4, 104, '2026-05-08', '2026-05-10', 2, 300.00, 30.00, 330.00, 'Checked-Out'),
(5, 105, '2026-05-25', '2026-05-28', 2, 360.00, 36.00, 396.00, 'Cancelled');

INSERT INTO payments (booking_id, amount, payment_method, payment_status, transaction_id, notes) VALUES
(1, 176.00, 'Credit Card', 'Completed', 'TXN001', 'Full payment received'),
(2, 396.00, 'Debit Card', 'Completed', 'TXN002', 'Full payment received'),
(3, 660.00, 'Online Transfer', 'Completed', 'TXN003', 'Full payment received'),
(4, 330.00, 'Cash', 'Completed', 'TXN004', 'Full payment received'),
(5, 396.00, 'Credit Card', 'Refunded', 'TXN005', 'Booking cancelled and refunded');
