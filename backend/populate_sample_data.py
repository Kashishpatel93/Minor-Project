"""
Sample Data Populator
Inserts realistic sample users, internships, and applications into the database.
"""

import sqlite3
import os
import sys
from database_connection import _get_db_path, create_tables

DB_PATH = _get_db_path()

# Sample users
SAMPLE_USERS = [
    ("Alice Johnson", "alice@example.com", "pass123"),
    ("Bob Smith", "bob@example.com", "pass123"),
    ("Charlie Brown", "charlie@example.com", "pass123"),
    ("Diana Prince", "diana@example.com", "pass123"),
    ("Eve Wilson", "eve@example.com", "pass123"),
    ("Frank Miller", "frank@example.com", "pass123"),
    ("Grace Lee", "grace@example.com", "pass123"),
    ("Henry Davis", "henry@example.com", "pass123"),
]

# Sample internships
SAMPLE_INTERNSHIPS = [
    ("Python Backend Developer", "Tech Startup A", "₹15,000/month", "3 months", "Build REST APIs using Django and FastAPI"),
    ("Frontend Engineer", "Tech Startup B", "₹12,000/month", "2 months", "React and Vue.js development"),
    ("Data Scientist", "DataCorp Inc", "₹20,000/month", "4 months", "Machine learning and data analysis"),
    ("DevOps Engineer", "CloudSys Ltd", "₹18,000/month", "3 months", "Docker, Kubernetes, AWS deployment"),
    ("Full Stack Developer", "WebAgency Co", "₹14,000/month", "3 months", "MERN stack development"),
    ("Mobile App Developer", "AppStudio Inc", "₹16,000/month", "3 months", "React Native and Flutter development"),
    ("QA Engineer", "TestFlow Systems", "₹10,000/month", "2 months", "Manual and automation testing"),
    ("Cloud Architect", "Enterprise Cloud", "₹25,000/month", "4 months", "AWS and GCP architecture design"),
    ("Security Analyst", "SecureNet Inc", "₹17,000/month", "3 months", "Cybersecurity and penetration testing"),
    ("Product Manager", "InnovateLabs", "₹19,000/month", "3 months", "Product strategy and development"),
]


def populate_data():
    """Insert sample data into database."""
    print("\n" + "="*60)
    print("SAMPLE DATA POPULATION")
    print("="*60 + "\n")
    
    print(f"📂 Using database: {DB_PATH}\n")
    
    create_tables()  # Ensure tables exist
    
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    # Insert users
    print("👥 Inserting sample users...\n")
    user_count = 0
    for name, email, password in SAMPLE_USERS:
        try:
            cur.execute(
                "INSERT INTO users(name, email, password) VALUES (?, ?, ?)",
                (name, email, password)
            )
            user_count += 1
            print(f"   ✅ {name}")
        except sqlite3.IntegrityError:
            print(f"   ⏭️  {name} (already exists)")
    
    # Insert internships
    print("\n💼 Inserting sample internships...\n")
    internship_count = 0
    for title, company, stipend, duration, description in SAMPLE_INTERNSHIPS:
        try:
            cur.execute(
                """INSERT INTO internships(title, company, stipend, duration, description)
                   VALUES (?, ?, ?, ?, ?)""",
                (title, company, stipend, duration, description)
            )
            internship_count += 1
            print(f"   ✅ {title}")
        except sqlite3.IntegrityError:
            print(f"   ⏭️  {title} (already exists)")
    
    # Create some applications (interactions)
    print("\n📝 Inserting sample applications...\n")
    users = cur.execute("SELECT id FROM users LIMIT 8").fetchall()
    internships = cur.execute("SELECT id FROM internships LIMIT 10").fetchall()
    
    app_count = 0
    if users and internships:
        # Simple pairings: user i applies to internship i
        for i in range(min(len(users), len(internships))):
            try:
                cur.execute(
                    "INSERT INTO applications(user_id, internship_id) VALUES (?, ?)",
                    (users[i][0], internships[i][0])
                )
                app_count += 1
            except sqlite3.IntegrityError:
                pass
    
    conn.commit()
    conn.close()
    
    print(f"   ✅ Created {app_count} applications")
    
    print("\n" + "="*60)
    print("✅ DATA POPULATION COMPLETE!")
    print("="*60)
    print("\nNext step: Train the ML model")
    print("   python train_ml_model.py\n")


if __name__ == "__main__":
    populate_data()
