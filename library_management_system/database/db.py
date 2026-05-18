import sqlite3
import os
import pandas as pd

DB_PATH = os.path.join(os.path.dirname(__file__), 'library.db')
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), 'schema.sql')

def get_connection():
    """Returns a SQLite connection with row factory set to sqlite3.Row"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database by running the schema.sql script if the DB doesn't exist."""
    conn = get_connection()
    with open(SCHEMA_PATH, 'r') as f:
        schema_script = f.read()
    conn.executescript(schema_script)
    conn.commit()
    conn.close()

def execute_query(query, params=(), fetch_one=False, fetch_all=False, commit=False):
    """Utility to execute query and optionally fetch results or commit changes."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(query, params)
        if commit:
            conn.commit()
        if fetch_one:
            return cursor.fetchone()
        if fetch_all:
            return cursor.fetchall()
        return cursor.rowcount
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return None
    finally:
        conn.close()

def fetch_dataframe(query, params=()):
    """Executes a query and returns the results as a pandas DataFrame."""
    conn = get_connection()
    try:
        df = pd.read_sql_query(query, conn, params=params)
        return df
    except Exception as e:
        print(f"Pandas SQL error: {e}")
        return pd.DataFrame()
    finally:
        conn.close()
