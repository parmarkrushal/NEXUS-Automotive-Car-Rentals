-- NEXUS upgrade (v8). Run this ONCE in phpMyAdmin on the nexus_rental database.
-- It keeps all existing customers, bookings and payments. Do not run it twice.
USE nexus_rental;

-- 1. New columns on Car (photo, 3D model, hero slider, specs, colours, credits)
ALTER TABLE Car
  ADD COLUMN Image_URL      VARCHAR(255) NULL,
  ADD COLUMN Model_File     VARCHAR(120) NULL,
  ADD COLUMN Show_In_Hero   TINYINT(1)  NOT NULL DEFAULT 0,
  ADD COLUMN Hero_Order     INT         NOT NULL DEFAULT 99,
  ADD COLUMN Engine         VARCHAR(60)  NULL,
  ADD COLUMN Engine_Sub     VARCHAR(80)  NULL,
  ADD COLUMN Power          VARCHAR(30)  NULL,
  ADD COLUMN Top_Speed      VARCHAR(30)  NULL,
  ADD COLUMN Accel          VARCHAR(30)  NULL,
  ADD COLUMN Transmission   VARCHAR(60)  NULL,
  ADD COLUMN Tone_A         CHAR(7)      NULL,
  ADD COLUMN Tone_B         CHAR(7)      NULL,
  ADD COLUMN Tone_Ink       CHAR(7)      NULL,
  ADD COLUMN Credit_Author  VARCHAR(120) NULL,
  ADD COLUMN Credit_Licence VARCHAR(60)  NULL,
  ADD COLUMN Credit_URL     VARCHAR(255) NULL;

-- 2. Rename the old 'Innova' row to match its 3D model (Innova Zenix)
UPDATE Car SET Car_Name='Innova Zenix', Brand='Toyota', Category='MUV' WHERE Car_Name='Innova';

-- 3. Add any car that is missing (safe to re-check), then fill in its details below
INSERT INTO Car (Car_Name, Brand, Category, Daily_Rate, Is_Active)
SELECT '911 GT3 RS','Porsche','Sports',12000,1 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM Car WHERE Car_Name='911 GT3 RS');
INSERT INTO Car (Car_Name, Brand, Category, Daily_Rate, Is_Active)
SELECT 'Ghost','Rolls-Royce','Luxury',25000,1 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM Car WHERE Car_Name='Ghost');
INSERT INTO Car (Car_Name, Brand, Category, Daily_Rate, Is_Active)
SELECT 'M2 (G87)','BMW','Sports',7500,1 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM Car WHERE Car_Name='M2 (G87)');
INSERT INTO Car (Car_Name, Brand, Category, Daily_Rate, Is_Active)
SELECT 'Creta','Hyundai','SUV',2500,1 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM Car WHERE Car_Name='Creta');
INSERT INTO Car (Car_Name, Brand, Category, Daily_Rate, Is_Active)
SELECT 'Swift','Suzuki','Hatchback',1500,1 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM Car WHERE Car_Name='Swift');
INSERT INTO Car (Car_Name, Brand, Category, Daily_Rate, Is_Active)
SELECT 'City','Honda','Sedan',2300,1 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM Car WHERE Car_Name='City');
INSERT INTO Car (Car_Name, Brand, Category, Daily_Rate, Is_Active)
SELECT 'Thar','Mahindra','Off-road',3000,1 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM Car WHERE Car_Name='Thar');
INSERT INTO Car (Car_Name, Brand, Category, Daily_Rate, Is_Active)
SELECT 'Innova Zenix','Toyota','MUV',3500,1 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM Car WHERE Car_Name='Innova Zenix');
INSERT INTO Car (Car_Name, Brand, Category, Daily_Rate, Is_Active)
SELECT 'Fortuner','Toyota','SUV',4500,1 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM Car WHERE Car_Name='Fortuner');

-- 4. Details, 3D models, photos, hero slider and credits (sample specs and prices)
UPDATE Car SET Category='Sports', Model_File='porsche-911-gt3-rs.glb', Image_URL='img/cars/porsche-911-gt3-rs.webp',
  Show_In_Hero=1, Hero_Order=1, Engine='4.0 Liter', Engine_Sub='Naturally aspirated flat-six', Power='518 hp',
  Top_Speed='296 km/h', Accel='3.2 s', Transmission='7-speed PDK', Tone_A='#d62b2b', Tone_B='#5a0a0f', Tone_Ink='#ffffff',
  Credit_Author='VTDAT23', Credit_Licence='CC BY 4.0',
  Credit_URL='https://sketchfab.com/3d-models/porsche-911-gt3-rs-weissach-549c25c48c474274be5373f1f2fe20a8'
  WHERE Car_Name='911 GT3 RS';
UPDATE Car SET Category='Luxury', Model_File='rolls-royce-ghost.glb', Image_URL='img/cars/rolls-royce-ghost.webp',
  Show_In_Hero=1, Hero_Order=2, Engine='6.75 Liter', Engine_Sub='Twin-turbo V12', Power='563 hp',
  Top_Speed='250 km/h', Accel='4.8 s', Transmission='8-speed automatic', Tone_A='#2a2c34', Tone_B='#07080b', Tone_Ink='#f5f3ee',
  Credit_Author='kurojishi', Credit_Licence='CC BY 4.0',
  Credit_URL='https://sketchfab.com/3d-models/rolls-royce-ghost-1f614e803fc24946b83bdc2dd9926d62'
  WHERE Car_Name='Ghost';
UPDATE Car SET Category='Sports', Model_File='bmw-m2.glb', Image_URL='img/cars/bmw-m2.webp',
  Show_In_Hero=1, Hero_Order=3, Engine='3.0 Liter', Engine_Sub='Twin-turbo inline-six', Power='453 hp',
  Top_Speed='250 km/h', Accel='3.9 s', Transmission='8-speed automatic', Tone_A='#1f4fd1', Tone_B='#0a1c4f', Tone_Ink='#ffffff',
  Credit_Author='Ddiaz Design', Credit_Licence='CC BY-NC-SA 4.0',
  Credit_URL='https://sketchfab.com/3d-models/2023-bmw-m2-m-performance-parts-g87-bb8b3a1f0abb46e0a5b460f1f6ffd9b4'
  WHERE Car_Name='M2 (G87)';
UPDATE Car SET Category='SUV', Model_File='hyundai-creta.glb', Image_URL='img/cars/hyundai-creta.webp',
  Show_In_Hero=0, Hero_Order=99, Engine='1.5 Liter', Engine_Sub='Naturally aspirated petrol', Power='115 hp',
  Top_Speed='170 km/h', Accel='12.5 s', Transmission='6-speed manual', Tone_A='#eef1f5', Tone_B='#9ca8b8', Tone_Ink='#111114',
  Credit_Author='Ddiaz Design', Credit_Licence='CC BY-NC 4.0',
  Credit_URL='https://sketchfab.com/3d-models/2020-hyundai-ix25-2022-hyundai-creta-fa88bbdbe0df406b8eab167b9591d2f2'
  WHERE Car_Name='Creta';
UPDATE Car SET Category='Hatchback', Model_File='suzuki-swift.glb', Image_URL='img/cars/suzuki-swift.webp',
  Show_In_Hero=0, Hero_Order=99, Engine='1.2 Liter', Engine_Sub='Mild-hybrid four-cylinder', Power='82 hp',
  Top_Speed='165 km/h', Accel='12.0 s', Transmission='5-speed manual', Tone_A='#ffc61a', Tone_B='#a87400', Tone_Ink='#111114',
  Credit_Author='Ddiaz Design', Credit_Licence='CC BY-NC-SA 4.0',
  Credit_URL='https://sketchfab.com/3d-models/2024-suzuki-swift-hybrid-plus-e044b2bf74c34dbbba73be7abfdd9593'
  WHERE Car_Name='Swift';
UPDATE Car SET Category='Sedan', Model_File='honda-city.glb', Image_URL='img/cars/honda-city.webp',
  Show_In_Hero=0, Hero_Order=99, Engine='1.5 Liter', Engine_Sub='Naturally aspirated i-VTEC', Power='117 hp',
  Top_Speed='185 km/h', Accel='11.5 s', Transmission='CVT', Tone_A='#2f4f4f', Tone_B='#0f1f1f', Tone_Ink='#ffffff',
  Credit_Author='dewa', Credit_Licence='CC BY 4.0',
  Credit_URL='https://sketchfab.com/3d-models/honda-city-2017-75671276d4da476294202a5dc050a99e'
  WHERE Car_Name='City';
UPDATE Car SET Category='Off-road', Model_File='mahindra-thar.glb', Image_URL='img/cars/mahindra-thar.webp',
  Show_In_Hero=1, Hero_Order=4, Engine='2.0 Liter', Engine_Sub='mStallion turbo petrol', Power='150 hp',
  Top_Speed='160 km/h', Accel='12.0 s', Transmission='6-speed manual', Tone_A='#5e6e3a', Tone_B='#1f2a14', Tone_Ink='#ffffff',
  Credit_Author='MB_Mahesh', Credit_Licence='CC BY 4.0',
  Credit_URL='https://sketchfab.com/3d-models/thar-4x4-66ee970b18014c98a1750064b65657b0'
  WHERE Car_Name='Thar';
UPDATE Car SET Category='MUV', Model_File='toyota-innova-zenix.glb', Image_URL='img/cars/toyota-innova-zenix.webp',
  Show_In_Hero=1, Hero_Order=6, Engine='2.0 Liter', Engine_Sub='Hybrid four-cylinder', Power='172 hp',
  Top_Speed='180 km/h', Accel='10.5 s', Transmission='e-CVT', Tone_A='#d9dde3', Tone_B='#7f8896', Tone_Ink='#111114',
  Credit_Author='3dShowroom', Credit_Licence='CC BY 4.0',
  Credit_URL='https://sketchfab.com/3d-models/toyota-kijang-innova-zenix-2023-highpoly-c8e1bbc9292b4e198dba839c32f02fa9'
  WHERE Car_Name='Innova Zenix';
UPDATE Car SET Category='SUV', Model_File='toyota-fortuner.glb', Image_URL='img/cars/toyota-fortuner.webp',
  Show_In_Hero=1, Hero_Order=5, Engine='2.7 Liter', Engine_Sub='Petrol four-cylinder', Power='166 hp',
  Top_Speed='175 km/h', Accel='11.5 s', Transmission='6-speed automatic', Tone_A='#2b2d33', Tone_B='#0b0c10', Tone_Ink='#ffffff',
  Credit_Author='BHP3D', Credit_Licence='CC BY 4.0',
  Credit_URL='https://sketchfab.com/3d-models/2015-toyota-fortuner-663a6ab1ca4248acb3d0468cb23ad52b'
  WHERE Car_Name='Fortuner';
