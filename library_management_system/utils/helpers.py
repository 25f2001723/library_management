import hashlib
import uuid
from datetime import datetime, timedelta

def hash_password(password):
    """Hashes a password using SHA-256."""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def verify_password(stored_password, provided_password):
    """Verifies a stored password against one provided by user"""
    return stored_password == hash_password(provided_password)

def generate_id():
    """Generates a unique 16-character string ID."""
    return str(uuid.uuid4().hex)[:16]

def get_current_date():
    """Returns the current date as a string (YYYY-MM-DD)."""
    return datetime.now().strftime('%Y-%m-%d')

def calculate_due_date(issue_date, days_allowed=14):
    """Calculates due date given an issue date string and days allowed."""
    issue_dt = datetime.strptime(issue_date, '%Y-%m-%d')
    due_dt = issue_dt + timedelta(days=days_allowed)
    return due_dt.strftime('%Y-%m-%d')

def calculate_fine(due_date, return_date=None, rate_per_day=5.0):
    """Calculates fine amount if returned after due date. Rate is customizable."""
    if not return_date:
        return_date = get_current_date()
        
    due_dt = datetime.strptime(due_date, '%Y-%m-%d')
    return_dt = datetime.strptime(return_date, '%Y-%m-%d')
    
    if return_dt > due_dt:
        days_late = (return_dt - due_dt).days
        return float(days_late * rate_per_day)
    return 0.0
