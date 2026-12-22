-- NEXUS fresh install (full current schema). For an EXISTING database use upgrade_v8.sql instead.
CREATE DATABASE IF NOT EXISTS nexus_rental CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE nexus_rental;

CREATE TABLE IF NOT EXISTS Admin (
    Admin_ID      INT AUTO_INCREMENT PRIMARY KEY,
    Username      VARCHAR(50) NOT NULL UNIQUE,
    Password_Hash VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS Customer (
    Customer_ID   INT AUTO_INCREMENT PRIMARY KEY,
    Name          VARCHAR(100) NOT NULL,
    Email         VARCHAR(100) NOT NULL UNIQUE,
    Phone         VARCHAR(15) NOT NULL,
    Password_Hash VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS Car (
    Car_ID     INT AUTO_INCREMENT PRIMARY KEY,
    Car_Name   VARCHAR(100)  NOT NULL,
    Brand      VARCHAR(50)   NOT NULL,
    Category   VARCHAR(50)   NOT NULL,
    Daily_Rate DECIMAL(10,2) NOT NULL,
    Is_Active  TINYINT(1)    NOT NULL DEFAULT 1,
    Image_URL  VARCHAR(255)  NULL,
    Model_File VARCHAR(120)  NULL,
    Show_In_Hero TINYINT(1)  NOT NULL DEFAULT 0,
    Hero_Order INT           NOT NULL DEFAULT 99,
    Engine VARCHAR(60) NULL, Engine_Sub VARCHAR(80) NULL, Power VARCHAR(30) NULL,
    Top_Speed VARCHAR(30) NULL, Accel VARCHAR(30) NULL, Transmission VARCHAR(60) NULL,
    Tone_A CHAR(7) NULL, Tone_B CHAR(7) NULL, Tone_Ink CHAR(7) NULL,
    Credit_Author VARCHAR(120) NULL, Credit_Licence VARCHAR(60) NULL, Credit_URL VARCHAR(255) NULL
);

CREATE TABLE IF NOT EXISTS Booking (
    Booking_ID     INT AUTO_INCREMENT PRIMARY KEY,
    Customer_ID    INT NOT NULL,
    Car_ID         INT NOT NULL,
    Start_Date     DATE NOT NULL,
    End_Date       DATE NOT NULL,
    Total_Amount   DECIMAL(10,2) NOT NULL,
    Booking_Status ENUM('Pending','Confirmed','Cancelled','Completed') NOT NULL DEFAULT 'Confirmed',
    Delivery_Type ENUM('pickup','delivery') NOT NULL DEFAULT 'pickup',
    Delivery_Area VARCHAR(80) NULL,
    FOREIGN KEY (Customer_ID) REFERENCES Customer(Customer_ID),
    FOREIGN KEY (Car_ID) REFERENCES Car(Car_ID)
);

CREATE TABLE IF NOT EXISTS Payment (
    Payment_ID     INT AUTO_INCREMENT PRIMARY KEY,
    Booking_ID     INT NOT NULL UNIQUE,
    Amount         DECIMAL(10,2) NOT NULL,
    Payment_Date   DATE NOT NULL,
    Payment_Status ENUM('Pending','Paid','Failed','Refunded') NOT NULL DEFAULT 'Pending',
    FOREIGN KEY (Booking_ID) REFERENCES Booking(Booking_ID)
);

CREATE TABLE IF NOT EXISTS Car_Image (
    Image_ID   INT AUTO_INCREMENT PRIMARY KEY,
    Car_ID     INT NOT NULL,
    Image_URL  VARCHAR(255) NOT NULL,
    Sort_Order INT NOT NULL DEFAULT 0,
    FOREIGN KEY (Car_ID) REFERENCES Car(Car_ID)
);

CREATE TABLE IF NOT EXISTS Car_Option (
    Option_ID INT AUTO_INCREMENT PRIMARY KEY,
    Car_ID    INT NOT NULL,
    Kind      ENUM('colour','wheel') NOT NULL,
    Name      VARCHAR(60) NOT NULL,
    Hex       CHAR(7) NULL,
    Add_Price DECIMAL(10,2) NOT NULL DEFAULT 0,
    FOREIGN KEY (Car_ID) REFERENCES Car(Car_ID)
);
