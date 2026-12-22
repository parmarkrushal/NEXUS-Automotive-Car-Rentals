-- NEXUS upgrade (v10). Run ONCE in phpMyAdmin on nexus_rental, after upgrade_v9.sql.
USE nexus_rental;

-- Colours and wheels that the admin sets for each car (shown on the Configure page)
CREATE TABLE IF NOT EXISTS Car_Option (
    Option_ID INT AUTO_INCREMENT PRIMARY KEY,
    Car_ID    INT NOT NULL,
    Kind      ENUM('colour','wheel') NOT NULL,
    Name      VARCHAR(60) NOT NULL,
    Hex       CHAR(7) NULL,
    Add_Price DECIMAL(10,2) NOT NULL DEFAULT 0,
    FOREIGN KEY (Car_ID) REFERENCES Car(Car_ID)
);
