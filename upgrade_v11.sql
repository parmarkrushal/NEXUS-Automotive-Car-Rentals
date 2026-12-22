-- NEXUS upgrade (v11). Run ONCE in phpMyAdmin on nexus_rental, after upgrade_v10.sql.
USE nexus_rental;
ALTER TABLE Booking
  ADD COLUMN Delivery_Type ENUM('pickup','delivery') NOT NULL DEFAULT 'pickup',
  ADD COLUMN Delivery_Area VARCHAR(80) NULL;
