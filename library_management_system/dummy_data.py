import os
import sys

# Ensure modules can be imported
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from database.db import init_db, execute_query
from utils.helpers import hash_password, generate_id, get_current_date

def populate_dummy_data():
    init_db()
    print("Database initialized.")

    # Check if admin already exists
    admin = execute_query("SELECT id FROM users WHERE email='admin@library.com'", fetch_one=True)
    if not admin:
        execute_query("""
            INSERT INTO users (id, name, email, phone, role, membership_date, status, password_hash)
            VALUES (?, 'System Admin', 'admin@library.com', '1234567890', 'Admin', ?, 'Active', ?)
        """, (generate_id(), get_current_date(), hash_password('admin123')), commit=True)
        print("Admin user created (admin@library.com / admin123)")

    # Insert Categories
    categories = [
        ('cat1', 'Fiction'),
        ('cat2', 'Science'),
        ('cat3', 'History'),
        ('cat4', 'Technology')
    ]
    for cid, cname in categories:
        execute_query("INSERT OR IGNORE INTO categories (id, name) VALUES (?, ?)", (cid, cname), commit=True)
    print("Categories populated.")

    # Insert Books
    books = [
        (generate_id(), 'The Great Gatsby', 'F. Scott Fitzgerald', 'Scribner', '9780743273565', 'cat1', 5, 5, 'A1', 1925),
        (generate_id(), 'A Brief History of Time', 'Stephen Hawking', 'Bantam', '9780553380163', 'cat2', 3, 3, 'B2', 1988),
        (generate_id(), 'Clean Code', 'Robert C. Martin', 'Prentice Hall', '9780132350884', 'cat4', 4, 4, 'C1', 2008),
        (generate_id(), 'Sapiens', 'Yuval Noah Harari', 'Harper', '9780062316097', 'cat3', 6, 6, 'D4', 2011)
    ]
    for b in books:
        execute_query("""
            INSERT OR IGNORE INTO books 
            (id, title, author, publisher, isbn, category_id, quantity, available_copies, shelf_number, published_year)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, b, commit=True)
    print("Books populated.")

    # Insert Member
    member = execute_query("SELECT id FROM users WHERE email='member@library.com'", fetch_one=True)
    if not member:
        execute_query("""
            INSERT INTO users (id, name, email, phone, role, membership_date, status, password_hash)
            VALUES (?, 'John Doe', 'member@library.com', '0987654321', 'Member', ?, 'Active', ?)
        """, (generate_id(), get_current_date(), hash_password('member123')), commit=True)
        print("Member user created (member@library.com / member123)")

if __name__ == '__main__':
    populate_dummy_data()
    print("Dummy data population complete.")
