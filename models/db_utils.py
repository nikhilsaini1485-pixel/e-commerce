# db_utils.py: Database connection helper utilities

import os
import sqlite3

# Define the absolute path to database.db
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, 'database', 'database.db')

def get_db_connection():
    """
    Establish a connection to the SQLite database.
    Enables foreign keys and sets row_factory to sqlite3.Row for dict-like access.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def query_db(query, args=(), one=False):
    """
    Query the database and return results.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(query, args)
        rv = cur.fetchall()
        conn.commit()
        return (rv[0] if rv else None) if one else rv
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def insert_db(query, args=()):
    """
    Execute an INSERT statement and return the last inserted row ID.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(query, args)
        conn.commit()
        last_id = cur.lastrowid
        return last_id
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def execute_db(query, args=()):
    """
    Execute a non-query command (UPDATE, DELETE).
    Returns the number of affected rows.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(query, args)
        conn.commit()
        rowcount = cur.rowcount
        return rowcount
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()
