"""Idempotent database setup for NEXUS (works with local MySQL and TiDB Cloud).

Creates the database/tables (from schema.sql), seeds the 9 sample cars (if missing),
populates Car_Image (if missing), and optionally creates the admin user if
ADMIN_PASSWORD env var is set (username defaults to ADMIN_USERNAME or 'admin').
"""
import os
import mysql.connector
from werkzeug.security import generate_password_hash

from app import DB

BASE = os.path.dirname(os.path.abspath(__file__))

CARS_SQL = [
    ("911 GT3 RS", "Porsche", "Sports", 12000, "porsche-911-gt3-rs.glb", "img/cars/porsche-911-gt3-rs.webp",
     1, 1, "4.0 Liter", "Naturally aspirated flat-six", "518 hp", "296 km/h", "3.2 s", "7-speed PDK",
     "#d62b2b", "#5a0a0f", "#ffffff", "VTDAT23", "CC BY 4.0",
     "https://sketchfab.com/3d-models/porsche-911-gt3-rs-weissach-549c25c48c474274be5373f1f2fe20a8"),
    ("Ghost", "Rolls-Royce", "Luxury", 25000, "rolls-royce-ghost.glb", "img/cars/rolls-royce-ghost.webp",
     1, 2, "6.75 Liter", "Twin-turbo V12", "563 hp", "250 km/h", "4.8 s", "8-speed automatic",
     "#2a2c34", "#07080b", "#f5f3ee", "kurojishi", "CC BY 4.0",
     "https://sketchfab.com/3d-models/rolls-royce-ghost-1f614e803fc24946b83bdc2dd9926d62"),
    ("M2 (G87)", "BMW", "Sports", 7500, "bmw-m2.glb", "img/cars/bmw-m2.webp",
     1, 3, "3.0 Liter", "Twin-turbo inline-six", "453 hp", "250 km/h", "3.9 s", "8-speed automatic",
     "#1f4fd1", "#0a1c4f", "#ffffff", "Ddiaz Design", "CC BY-NC-SA 4.0",
     "https://sketchfab.com/3d-models/2023-bmw-m2-m-performance-parts-g87-bb8b3a1f0abb46e0a5b460f1f6ffd9b4"),
    ("Creta", "Hyundai", "SUV", 2500, "hyundai-creta.glb", "img/cars/hyundai-creta.webp",
     0, 99, "1.5 Liter", "Naturally aspirated petrol", "115 hp", "170 km/h", "12.5 s", "6-speed manual",
     "#eef1f5", "#9ca8b8", "#111114", "Ddiaz Design", "CC BY-NC 4.0",
     "https://sketchfab.com/3d-models/2020-hyundai-ix25-2022-hyundai-creta-fa88bbdbe0df406b8eab167b9591d2f2"),
    ("Swift", "Suzuki", "Hatchback", 1500, "suzuki-swift.glb", "img/cars/suzuki-swift.webp",
     0, 99, "1.2 Liter", "Mild-hybrid four-cylinder", "82 hp", "165 km/h", "12.0 s", "5-speed manual",
     "#ffc61a", "#a87400", "#111114", "Ddiaz Design", "CC BY-NC-SA 4.0",
     "https://sketchfab.com/3d-models/2024-suzuki-swift-hybrid-plus-e044b2bf74c34dbbba73be7abfdd9593"),
    ("City", "Honda", "Sedan", 2300, "honda-city.glb", "img/cars/honda-city.webp",
     0, 99, "1.5 Liter", "Naturally aspirated i-VTEC", "117 hp", "185 km/h", "11.5 s", "CVT",
     "#2f4f4f", "#0f1f1f", "#ffffff", "dewa", "CC BY 4.0",
     "https://sketchfab.com/3d-models/honda-city-2017-75671276d4da476294202a5dc050a99e"),
    ("Thar", "Mahindra", "Off-road", 3000, "mahindra-thar.glb", "img/cars/mahindra-thar.webp",
     1, 4, "2.0 Liter", "mStallion turbo petrol", "150 hp", "160 km/h", "12.0 s", "6-speed manual",
     "#5e6e3a", "#1f2a14", "#ffffff", "MB_Mahesh", "CC BY 4.0",
     "https://sketchfab.com/3d-models/thar-4x4-66ee970b18014c98a1750064b65657b0"),
    ("Innova Zenix", "Toyota", "MUV", 3500, "toyota-innova-zenix.glb", "img/cars/toyota-innova-zenix.webp",
     1, 6, "2.0 Liter", "Hybrid four-cylinder", "172 hp", "180 km/h", "10.5 s", "e-CVT",
     "#d9dde3", "#7f8896", "#111114", "3dShowroom", "CC BY 4.0",
     "https://sketchfab.com/3d-models/toyota-kijang-innova-zenix-2023-highpoly-c8e1bbc9292b4e198dba839c32f02fa9"),
    ("Fortuner", "Toyota", "SUV", 4500, "toyota-fortuner.glb", "img/cars/toyota-fortuner.webp",
     1, 5, "2.7 Liter", "Petrol four-cylinder", "166 hp", "175 km/h", "11.5 s", "6-speed automatic",
     "#2b2d33", "#0b0c10", "#ffffff", "BHP3D", "CC BY 4.0",
     "https://sketchfab.com/3d-models/2015-toyota-fortuner-663a6ab1ca4248acb3d0468cb23ad52b"),
]


def main():
    db_name = DB["database"]
    server_cfg = {k: v for k, v in DB.items() if k != "database"}
    conn = mysql.connector.connect(**server_cfg)
    cur = conn.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    cur.execute(f"USE `{db_name}`")

    with open(os.path.join(BASE, "schema.sql"), "r", encoding="utf-8") as f:
        schema = f.read()

    for stmt in schema.split(";"):
        lines = [ln for ln in stmt.splitlines() if not ln.strip().startswith("--")]
        sql = "\n".join(lines).strip()
        if not sql:
            continue
        upper = sql.upper()
        if upper.startswith("CREATE DATABASE") or upper.startswith("USE "):
            continue
        cur.execute(sql)

    for car in CARS_SQL:
        cur.execute("SELECT Car_ID FROM Car WHERE Car_Name = %s", (car[0],))
        row = cur.fetchone()
        if not row:
            cur.execute(
                """INSERT INTO Car (
                    Car_Name, Brand, Category, Daily_Rate, Is_Active,
                    Model_File, Image_URL, Show_In_Hero, Hero_Order,
                    Engine, Engine_Sub, Power, Top_Speed, Accel, Transmission,
                    Tone_A, Tone_B, Tone_Ink, Credit_Author, Credit_Licence, Credit_URL
                ) VALUES (%s,%s,%s,%s,1,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                car,
            )
            car_id = cur.lastrowid
        else:
            car_id = row[0]

        cur.execute("SELECT 1 FROM Car_Image WHERE Car_ID = %s LIMIT 1", (car_id,))
        if not cur.fetchone():
            cur.execute(
                "INSERT INTO Car_Image (Car_ID, Image_URL, Sort_Order) VALUES (%s, %s, 0)",
                (car_id, car[5]),
            )

    admin_user = os.environ.get("ADMIN_USERNAME", "admin").strip()
    admin_pass = os.environ.get("ADMIN_PASSWORD", "").strip()
    if admin_pass:
        cur.execute("SELECT 1 FROM Admin WHERE Username = %s", (admin_user,))
        if not cur.fetchone():
            cur.execute(
                "INSERT INTO Admin (Username, Password_Hash) VALUES (%s, %s)",
                (admin_user, generate_password_hash(admin_pass)),
            )
            print(f"Admin '{admin_user}' created.")
        else:
            print(f"Admin '{admin_user}' already exists.")

    conn.commit()
    cur.close()
    conn.close()
    print(f"Database '{db_name}' initialized successfully.")


if __name__ == "__main__":
    main()
