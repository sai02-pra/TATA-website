import os
import sqlite3
import mysql.connector
from mysql.connector import Error as MySQLError


DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_USER = os.environ.get("DB_USER", "root")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
DB_NAME = os.environ.get("DB_NAME", "tata_employee_portal")
SQLITE_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "tata_employee_portal.db"
)

_active_backend = None


class DuplicateEmployeeError(Exception):
    """Raised when an employee email or employee ID already exists."""


class DatabaseError(Exception):
    """Raised when a database operation fails unexpectedly."""


def _mysql_connect(database=None):
    """Create a MySQL connection with a short timeout."""
    kwargs = {
        "host": DB_HOST,
        "user": DB_USER,
        "password": DB_PASSWORD,
        "connection_timeout": 3,
    }
    if database:
        kwargs["database"] = database
    return mysql.connector.connect(**kwargs)


def _sqlite_connect():
    """Create a SQLite connection returning dict-accessible rows."""
    connection = sqlite3.connect(SQLITE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    """Initialize MySQL database/table, falling back to SQLite if MySQL is unavailable."""
    global _active_backend

    try:
        connection = _mysql_connect()
        cursor = connection.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}`")
        cursor.close()
        connection.close()

        connection = _mysql_connect(database=DB_NAME)
        cursor = connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                email VARCHAR(150) NOT NULL UNIQUE,
                employee_id VARCHAR(50) NOT NULL UNIQUE,
                department VARCHAR(100) NOT NULL,
                password VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.commit()
        cursor.close()
        connection.close()

        _active_backend = "mysql"
        print("MySQL database and employees table are ready.")
        return _active_backend

    except MySQLError as error:
        print(f"MySQL unavailable ({error}). Falling back to SQLite at {SQLITE_PATH}.")
        connection = _sqlite_connect()
        try:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS employees (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    employee_id TEXT NOT NULL UNIQUE,
                    department TEXT NOT NULL,
                    password TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            connection.commit()
        finally:
            connection.close()

        _active_backend = "sqlite"
        print("SQLite database and employees table are ready.")
        return _active_backend


def get_active_backend():
    """Return the active database backend, initializing on first use."""
    if _active_backend is None:
        initialize_database()
    return _active_backend


def create_employee(full_name, email, employee_code, department, hashed_password):
    """Insert a new employee record into the active database backend."""
    backend = get_active_backend()

    if backend == "mysql":
        connection = _mysql_connect(database=DB_NAME)
        cursor = connection.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO employees
                (full_name, email, employee_id, department, password)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (full_name, email, employee_code, department, hashed_password)
            )
            connection.commit()
        except mysql.connector.IntegrityError as error:
            connection.rollback()
            raise DuplicateEmployeeError(str(error)) from error
        except MySQLError as error:
            connection.rollback()
            raise DatabaseError(str(error)) from error
        finally:
            cursor.close()
            connection.close()
    else:
        connection = _sqlite_connect()
        try:
            connection.execute(
                """
                INSERT INTO employees
                (full_name, email, employee_id, department, password)
                VALUES (?, ?, ?, ?, ?)
                """,
                (full_name, email, employee_code, department, hashed_password)
            )
            connection.commit()
        except sqlite3.IntegrityError as error:
            connection.rollback()
            raise DuplicateEmployeeError(str(error)) from error
        except sqlite3.Error as error:
            connection.rollback()
            raise DatabaseError(str(error)) from error
        finally:
            connection.close()


def find_employee_by_email(email):
    """Fetch an employee record by email address, or None if not found."""
    backend = get_active_backend()

    if backend == "mysql":
        connection = _mysql_connect(database=DB_NAME)
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT * FROM employees WHERE email = %s",
                (email,)
            )
            return cursor.fetchone()
        except MySQLError as error:
            raise DatabaseError(str(error)) from error
        finally:
            cursor.close()
            connection.close()
    else:
        connection = _sqlite_connect()
        try:
            row = connection.execute(
                "SELECT * FROM employees WHERE email = ?",
                (email,)
            ).fetchone()
            return dict(row) if row is not None else None
        except sqlite3.Error as error:
            raise DatabaseError(str(error)) from error
        finally:
            connection.close()
