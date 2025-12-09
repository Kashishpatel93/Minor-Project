import sqlite3

# Connect to the database
conn = sqlite3.connect("internship.db")
cur = conn.cursor()

# ----------------- Sample Users -----------------
users = [
    ("Alice Johnson", "alice@example.com", "alice123", "student"),
    ("Bob Smith", "bob@example.com", "bob123", "student"),
    ("Carol Lee", "carol@example.com", "carol123", "mentor"),
    ("Admin User", "admin@example.com", "admin123", "admin")
]

cur.executemany("""
INSERT OR IGNORE INTO users (name, email, password, role)
VALUES (?, ?, ?, ?)
""", users)

# ----------------- Sample Internships -----------------
internships = [
    ("Web Development Intern", "Tech Solutions", "Learn full-stack web development.", "Remote", "2025-06-01", "2025-08-31", 15000),
    ("Data Science Intern", "DataCorp", "Work on ML models and data analysis.", "Mumbai", "2025-07-01", "2025-09-30", 20000),
    ("Marketing Intern", "BrandBoost", "Assist in digital marketing campaigns.", "Delhi", "2025-05-15", "2025-08-15", 10000)
]

cur.executemany("""
INSERT OR IGNORE INTO internships (title, company, description, location, start_date, end_date, stipend)
VALUES (?, ?, ?, ?, ?, ?, ?)
""", internships)

# ----------------- Sample Applications -----------------
applications = [
    (1, 1),  # Alice applied for Web Development
    (2, 2),  # Bob applied for Data Science
    (1, 3)   # Alice applied for Marketing
]

cur.executemany("""
INSERT OR IGNORE INTO applications (user_id, internship_id)
VALUES (?, ?)
""", applications)

# Commit changes and close
conn.commit()
conn.close()

print("Sample data inserted successfully into internship.db!")

