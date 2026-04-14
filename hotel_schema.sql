--  Hotel Management System – SQL Script
--  Database : hoteldb
--  Schema   : hotel_schema

-- Create schema
CREATE SCHEMA IF NOT EXISTS hotel_schema;

--  Set search path
SET search_path TO hotel_schema;

-- Drop table if it already exists
DROP TABLE IF EXISTS hotel;

-- Create table
CREATE TABLE hotel (
    id          SERIAL PRIMARY KEY,
    guest_name  VARCHAR(100)  NOT NULL,
    room_number INT           NOT NULL,
    check_in    DATE          NOT NULL,
    check_out   DATE          NOT NULL,
    status      VARCHAR(50)   NOT NULL DEFAULT 'Booked'
);

--  INSERT sample records
INSERT INTO hotel (guest_name, room_number, check_in, check_out, status) VALUES
    ('Rahul Sharma',    101, '2025-04-01', '2025-04-05', 'Checked-Out'),
    ('Priya Mehta',     205, '2025-04-03', '2025-04-07', 'Checked-In'),
    ('Anil Kapoor',     310, '2025-04-08', '2025-04-10', 'Booked'),
    ('Sneha Patil',     102, '2025-04-09', '2025-04-12', 'Booked'),
    ('Vikram Singh',    408, '2025-04-05', '2025-04-06', 'Checked-Out');

--  Verify
SELECT * FROM hotel ORDER BY id;
