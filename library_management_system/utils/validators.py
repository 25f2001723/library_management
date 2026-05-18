import re

def is_valid_email(email):
    """Validates an email address using a regular expression."""
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return bool(re.match(pattern, email))

def is_valid_phone(phone):
    """Validates a phone number (digits, optional plus, spaces or dashes)."""
    pattern = r'^\+?[\d\s-]{7,15}$'
    return bool(re.match(pattern, phone))

def is_valid_isbn(isbn):
    """Basic validation for ISBN (10 or 13 digits, optional hyphens)."""
    # Remove hyphens
    cleaned = isbn.replace('-', '')
    if not cleaned.isdigit() and not (len(cleaned) == 10 and cleaned[:-1].isdigit() and cleaned[-1].upper() == 'X'):
        return False
    return len(cleaned) in (10, 13)

def is_strong_password(password):
    """Checks if password is at least 6 characters."""
    return len(password) >= 6
