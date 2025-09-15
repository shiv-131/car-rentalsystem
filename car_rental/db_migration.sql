-- Add columns for booking times to bookings table
ALTER TABLE bookings
  ADD COLUMN start_time TIME NULL,
  ADD COLUMN end_time TIME NULL,
  ADD COLUMN dob DATE NULL,
  ADD COLUMN license_no VARCHAR(50) NULL,
  ADD COLUMN aadhaar VARCHAR(12) NULL;

-- Add a deposit column to the cars table
ALTER TABLE cars ADD COLUMN deposit DECIMAL(10, 2) NOT NULL DEFAULT 0.00;

-- Add a fuel_type column to the cars table
ALTER TABLE cars ADD COLUMN fuel_type VARCHAR(20) NOT NULL DEFAULT 'Petrol';
