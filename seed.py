# Creates the first admin account. Run once:
#   venv\Scripts\python.exe seed.py admin StrongPass123
import sys
import mysql.connector
from werkzeug.security import generate_password_hash
from app import DB

username, password = sys.argv[1], sys.argv[2]
conn = mysql.connector.connect(**DB)
cur = conn.cursor()
cur.execute("INSERT INTO Admin (Username, Password_Hash) VALUES (%s, %s)",
            (username, generate_password_hash(password)))
conn.commit()
print("Admin created:", username)
