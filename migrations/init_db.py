#!/usr/bin/env python3
"""
Database initialization script
"""
import sqlite3
import os
from config import DB_PATH

def init_database():
    """Initialize database with sample data"""
    
    # Remove existing database if exists
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print("🗑️  Old database removed")
    
    # Import db to create tables
    from db import Database
    db = Database()
    print("✅ Database tables created")
    
    # Add sample subjects
    sample_subjects = [
        ("Matematika", "Asosiy matematik amallar va formulalar", 1),
        ("Fizika", "Fizika qonunlari va masalalar", 1),
        ("Ingliz tili", "Grammar va vocabulary", 1),
        ("Rus tili", "Grammatika i leksika", 1),
    ]
    
    with db.get_connection() as conn:
        cursor = conn.cursor()
        for subject in sample_subjects:
            cursor.execute(
                "INSERT INTO subjects (name, description, created_by) VALUES (?, ?, ?)",
                subject
            )
        conn.commit()
    
    print(f"✅ {len(sample_subjects)} sample subjects added")
    print("🎉 Database initialization completed!")

if __name__ == "__main__":
    init_database()