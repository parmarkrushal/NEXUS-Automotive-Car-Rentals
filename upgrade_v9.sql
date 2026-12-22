-- NEXUS upgrade (v9). Run this ONCE in phpMyAdmin on the nexus_rental database, AFTER upgrade_v8.sql.
USE nexus_rental;

-- 1. A gallery: several photos per car (shown on the booking page)
CREATE TABLE IF NOT EXISTS Car_Image (
    Image_ID   INT AUTO_INCREMENT PRIMARY KEY,
    Car_ID     INT NOT NULL,
    Image_URL  VARCHAR(255) NOT NULL,
    Sort_Order INT NOT NULL DEFAULT 0,
    FOREIGN KEY (Car_ID) REFERENCES Car(Car_ID)
);

-- 2. Copy each car's existing photo into the gallery so nothing is lost
INSERT INTO Car_Image (Car_ID, Image_URL, Sort_Order)
SELECT Car_ID, Image_URL, 0 FROM Car WHERE Image_URL IS NOT NULL;
