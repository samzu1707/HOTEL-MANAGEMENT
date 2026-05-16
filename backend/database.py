"""
Database connection module for Hotel Management System
Handles all database operations and connection management
"""

import os
import sqlite3
import mysql.connector
from mysql.connector import Error as MySQLError
from datetime import datetime
from config import DB_CONFIG, USE_SQLITE_FALLBACK, SQLITE_DB_PATH, TAX_RATE

SCHEMA_FILE_PATH = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'database', 'schema.sql')
)

SQLITE_SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    phone TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    address TEXT NOT NULL,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS rooms (
    room_id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_number TEXT NOT NULL UNIQUE,
    room_type TEXT NOT NULL DEFAULT 'Standard',
    category TEXT NOT NULL DEFAULT 'Standard',
    capacity INTEGER NOT NULL DEFAULT 2,
    price REAL NOT NULL DEFAULT 0.00,
    status TEXT NOT NULL DEFAULT 'Available',
    description TEXT,
    amenities TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS bookings (
    booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    room_id INTEGER NOT NULL,
    check_in TEXT NOT NULL,
    check_out TEXT NOT NULL,
    number_of_guests INTEGER NOT NULL DEFAULT 1,
    subtotal REAL NOT NULL DEFAULT 0.00,
    tax_amount REAL NOT NULL DEFAULT 0.00,
    total_price REAL NOT NULL DEFAULT 0.00,
    special_requests TEXT,
    booking_status TEXT NOT NULL DEFAULT 'Confirmed',
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    payment_method TEXT NOT NULL,
    payment_status TEXT NOT NULL DEFAULT 'Completed',
    transaction_id TEXT,
    notes TEXT,
    payment_date TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_customers_email ON customers(email);
CREATE INDEX IF NOT EXISTS idx_customers_phone ON customers(phone);
CREATE INDEX IF NOT EXISTS idx_rooms_status ON rooms(status);
CREATE INDEX IF NOT EXISTS idx_rooms_category ON rooms(category);
CREATE INDEX IF NOT EXISTS idx_bookings_dates ON bookings(check_in, check_out);
CREATE INDEX IF NOT EXISTS idx_bookings_status ON bookings(booking_status);
CREATE INDEX IF NOT EXISTS idx_payments_status ON payments(payment_status);
"""

SQLITE_SAMPLE_DATA = """
INSERT OR IGNORE INTO customers (customer_id, full_name, phone, email, address) VALUES
(1, 'John Smith', '1234567890', 'john.smith@email.com', '123 Main Street, New York, NY'),
(2, 'Emma Johnson', '9876543210', 'emma.johnson@email.com', '456 Oak Avenue, Los Angeles, CA'),
(3, 'Michael Brown', '5555555555', 'michael.brown@email.com', '789 Pine Road, Chicago, IL');

INSERT OR IGNORE INTO rooms (room_id, room_number, room_type, category, capacity, price, status, description, amenities) VALUES
(1, '101', 'Single', 'Standard', 1, 80.00, 'Available', 'Comfortable single room with city view', 'WiFi, AC, TV, Bathroom'),
(2, '102', 'Double', 'Standard', 2, 120.00, 'Available', 'Spacious double room', 'WiFi, AC, TV, Double Bed, Bathroom'),
(3, '103', 'Suite', 'Suite', 4, 200.00, 'Available', 'Luxury suite with living area', 'WiFi, AC, TV, Kitchen, Bathroom, Sitting Area');
"""

class DatabaseConnection:
    """
    Class to manage database connections for Hotel Management System
    Supports MySQL and SQLite fallback.
    """
    
    def __init__(self):
        """Initialize database connection"""
        self.connection = None
        self.cursor = None
        self.db_type = None
        self.connect()
    
    def connect(self):
        """
        Establish connection to MySQL, then optionally SQLite if MySQL is unavailable.
        """
        if self.connection and self._is_connected():
            return True

        # Try MySQL first
        if self._connect_mysql():
            return True

        # Fallback to SQLite when enabled
        if USE_SQLITE_FALLBACK:
            print("WARNING: MySQL unavailable. Falling back to local SQLite database.")
            return self.connect_sqlite()

        return False

    def _connect_mysql(self):
        try:
            self.connection = mysql.connector.connect(
                host=DB_CONFIG['host'],
                user=DB_CONFIG['user'],
                password=DB_CONFIG['password'],
                database=DB_CONFIG['database'],
                port=DB_CONFIG['port'],
                autocommit=DB_CONFIG['autocommit'],
                use_unicode=DB_CONFIG['use_unicode'],
                charset=DB_CONFIG['charset']
            )
            self.cursor = self.connection.cursor(dictionary=True)
            self.db_type = 'mysql'
            print("OK: MySQL database connection established successfully")
            return True

        except MySQLError as err:
            if err.errno == 1049:
                print(f"ERROR: Database '{DB_CONFIG['database']}' not found")
                print("Attempting to create the database automatically...")
                if self.create_database():
                    connected = self._connect_mysql()
                    if connected:
                        self.execute_sql_script(SCHEMA_FILE_PATH)
                    return connected
                return False
            elif err.errno == 1045:
                print(f"ERROR: Access denied for user '{DB_CONFIG['user']}'")
                print("  Please update your MySQL credentials in config.py")
            else:
                print(f"ERROR: MySQL Connection Error: {err}")
                if USE_SQLITE_FALLBACK:
                    print("  Will continue with SQLite fallback.")
            return False

    def connect_sqlite(self):
        try:
            sqlite_dir = os.path.dirname(SQLITE_DB_PATH)
            if sqlite_dir and not os.path.exists(sqlite_dir):
                os.makedirs(sqlite_dir, exist_ok=True)

            self.connection = sqlite3.connect(SQLITE_DB_PATH, check_same_thread=False)
            self.connection.row_factory = sqlite3.Row
            self.cursor = self.connection.cursor()
            self.db_type = 'sqlite'
            self.create_sqlite_schema()
            print(f"OK: SQLite database connection established at {SQLITE_DB_PATH}")
            return True
        except sqlite3.Error as err:
            print(f"ERROR: SQLite Connection Error: {err}")
            return False

    def create_sqlite_schema(self):
        try:
            self.cursor.executescript(SQLITE_SCHEMA)
            self.connection.commit()
            self.cursor.executescript(SQLITE_SAMPLE_DATA)
            self.connection.commit()
            print(f"OK: SQLite schema initialized")
            return True
        except sqlite3.Error as err:
            print(f"ERROR: Failed to initialize SQLite schema: {err}")
            return False

    def create_database(self):
        """
        Create the configured MySQL database if it does not exist.
        """
        try:
            temp_connection = mysql.connector.connect(
                host=DB_CONFIG['host'],
                user=DB_CONFIG['user'],
                password=DB_CONFIG['password'],
                port=DB_CONFIG['port'],
                autocommit=True,
                use_unicode=DB_CONFIG['use_unicode'],
                charset=DB_CONFIG['charset']
            )
            temp_cursor = temp_connection.cursor()
            temp_cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{DB_CONFIG['database']}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            temp_cursor.close()
            temp_connection.close()
            print(f"OK: Database '{DB_CONFIG['database']}' created or already exists")
            return True
        except MySQLError as err:
            print(f"ERROR: Failed to create database: {err}")
            return False

    def execute_sql_script(self, file_path):
        """
        Execute a SQL script file, handling DELIMITER definitions.
        """
        if not os.path.exists(file_path):
            print(f"ERROR: SQL schema file not found: {file_path}")
            return False

        if not self.ensure_connection():
            return False

        try:
            statement = ''
            delimiter = ';'
            with open(file_path, 'r', encoding='utf-8') as schema_file:
                for raw_line in schema_file:
                    line = raw_line.strip()
                    if not line or line.startswith('--') or line.startswith('/*'):
                        continue

                    if line.upper().startswith('DELIMITER '):
                        delimiter = line.split(' ', 1)[1].strip()
                        continue

                    statement += raw_line
                    if statement.rstrip().endswith(delimiter):
                        executable = statement[: -len(delimiter)].strip()
                        if executable:
                            self.cursor.execute(executable)
                        statement = ''

            if statement.strip():
                self.cursor.execute(statement.strip())

            self.connection.commit()
            print(f"OK: SQL schema loaded from {file_path}")
            return True
        except MySQLError as err:
            print(f"ERROR: Failed to execute SQL script: {err}")
            return False
        except sqlite3.Error as err:
            print(f"ERROR: Failed to execute SQL script on SQLite: {err}")
            return False
    
    def _is_connected(self):
        if self.db_type == 'mysql':
            return self.connection and self.connection.is_connected()
        if self.db_type == 'sqlite':
            return self.connection is not None
        return False

    def _adapt_query(self, query):
        if self.db_type == 'sqlite':
            return query.replace('%s', '?')
        return query

    def ensure_connection(self):
        """
        Ensure the database connection and cursor are available.
        Returns:
            bool: True if connection is ready, otherwise False.
        """
        if not self.connection or not self._is_connected():
            if not self.connect():
                return False
        if not self.cursor and self.connection:
            if self.db_type == 'mysql':
                self.cursor = self.connection.cursor(dictionary=True)
            else:
                self.cursor = self.connection.cursor()
        return bool(self.cursor)

    def execute_query(self, query, params=None):
        """
        Execute a SELECT query and return results
        
        Args:
            query (str): SQL query to execute
            params (tuple): Query parameters for parameterized queries
        
        Returns:
            list: List of dictionaries containing query results
        """
        if not self.ensure_connection():
            print("ERROR: Query Execution Error: No database connection available")
            return None

        sql = self._adapt_query(query)
        try:
            if params:
                self.cursor.execute(sql, params)
            else:
                self.cursor.execute(sql)
            
            rows = self.cursor.fetchall()
            if self.db_type == 'sqlite':
                return [dict(row) for row in rows]
            return rows
            
        except (MySQLError, sqlite3.Error) as err:
            print(f"ERROR: Query Execution Error: {err}")
            print(f"  Query: {sql}")
            return None
    
    def execute_update(self, query, params=None):
        """
        Execute INSERT, UPDATE, or DELETE query
        
        Args:
            query (str): SQL query to execute
            params (tuple): Query parameters for parameterized queries
        
        Returns:
            dict: Dictionary with success status and affected rows
        """
        if not self.ensure_connection():
            return {
                'success': False,
                'affected_rows': 0,
                'last_id': None,
                'message': 'No database connection available'
            }

        sql = self._adapt_query(query)
        try:
            if params:
                self.cursor.execute(sql, params)
            else:
                self.cursor.execute(sql)
            
            self.connection.commit()
            
            affected_rows = self.cursor.rowcount
            last_id = self.cursor.lastrowid
            
            return {
                'success': True,
                'affected_rows': affected_rows,
                'last_id': last_id,
                'message': f'Query executed successfully ({affected_rows} rows affected)'
            }
            
        except (MySQLError, sqlite3.Error) as err:
            if self.connection:
                try:
                    self.connection.rollback()
                except Exception:
                    pass
            print(f"ERROR: Update Query Error: {err}")
            print(f"  Query: {sql}")
            
            return {
                'success': False,
                'affected_rows': 0,
                'message': f'Query failed: {err}'
            }
    
    def call_procedure(self, proc_name, params=None):
        """
        Execute a stored procedure and return updated parameters.
        Args:
            proc_name (str): Procedure name
            params (tuple|list): Procedure parameters, including OUT params
        Returns:
            list: Updated parameter values after procedure execution
        """
        if not self.ensure_connection():
            print("ERROR: Procedure Execution Error: No database connection available")
            return None

        if self.db_type == 'sqlite':
            return self._execute_sqlite_procedure(proc_name, params)

        try:
            proc_params = list(params) if params else []
            self.cursor.callproc(proc_name, proc_params)
            self.connection.commit()
            return proc_params
        except MySQLError as err:
            self.connection.rollback()
            print(f"ERROR: Procedure Execution Error: {err}")
            print(f"  Procedure: {proc_name}")
            return None

    def _execute_sqlite_procedure(self, proc_name, params):
        if proc_name == 'sp_create_booking':
            return self._sqlite_create_booking(params)
        if proc_name == 'sp_checkout_booking':
            return self._sqlite_modify_booking_status(params, 'Checked-Out')
        if proc_name == 'sp_cancel_booking':
            return self._sqlite_modify_booking_status(params, 'Cancelled')

        print(f"ERROR: SQLite procedure '{proc_name}' is not supported")
        return None

    def _sqlite_create_booking(self, params):
        try:
            customer_id, room_id, check_in, check_out, number_of_guests, special_requests, _ = params
            customer = self.get_single_record(
                "SELECT customer_id FROM customers WHERE customer_id = %s",
                (customer_id,)
            )
            if not customer:
                print("ERROR: SQLite booking error: customer not found")
                return None

            room = self.get_single_record(
                "SELECT room_id, price, capacity, status FROM rooms WHERE room_id = %s",
                (room_id,)
            )
            if not room:
                print("ERROR: SQLite booking error: room not found")
                return None
            if room['capacity'] < number_of_guests:
                print("ERROR: SQLite booking error: room capacity exceeded")
                return None
            if room['status'] == 'Maintenance':
                print("ERROR: SQLite booking error: room under maintenance")
                return None

            conflict = self.get_single_record(
                "SELECT COUNT(*) as count FROM bookings WHERE room_id = %s AND booking_status IN ('Confirmed','Checked-In') AND check_in < %s AND check_out > %s",
                (room_id, check_out, check_in)
            )
            if conflict and conflict.get('count', 0) > 0:
                print("ERROR: SQLite booking error: room not available")
                return None

            nights = max((datetime.strptime(check_out, '%Y-%m-%d') - datetime.strptime(check_in, '%Y-%m-%d')).days, 0)
            subtotal = round(room['price'] * nights, 2)
            tax_amount = round(subtotal * TAX_RATE, 2)
            total_price = round(subtotal + tax_amount, 2)

            insert_query = """
                INSERT INTO bookings (
                    customer_id, room_id, check_in, check_out, number_of_guests,
                    subtotal, tax_amount, total_price, special_requests, booking_status
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'Confirmed')
            """
            result = self.execute_update(insert_query, (
                customer_id, room_id, check_in, check_out, number_of_guests,
                subtotal, tax_amount, total_price, special_requests
            ))
            if not result['success']:
                return None

            booking_id = result['last_id']
            update_room = "UPDATE rooms SET status = 'Occupied' WHERE room_id = %s"
            self.execute_update(update_room, (room_id,))
            return [customer_id, room_id, check_in, check_out, number_of_guests, special_requests, booking_id]
        except Exception as err:
            print(f"ERROR: SQLite create booking failed: {err}")
            return None

    def _sqlite_modify_booking_status(self, params, new_status):
        try:
            booking_id, _ = params
            booking = self.get_single_record(
                "SELECT booking_id, room_id, booking_status FROM bookings WHERE booking_id = %s",
                (booking_id,)
            )
            if not booking:
                print("ERROR: SQLite booking status update failed: booking not found")
                return None
            if booking['booking_status'] not in ('Confirmed', 'Checked-In'):
                print("ERROR: SQLite booking status update failed: invalid booking state")
                return None

            update_booking = "UPDATE bookings SET booking_status = %s WHERE booking_id = %s"
            self.execute_update(update_booking, (new_status, booking_id))

            room_status_query = "SELECT COUNT(*) AS count FROM bookings WHERE room_id = %s AND booking_status IN ('Confirmed','Checked-In') AND booking_id != %s AND check_out > date('now')"
            active = self.get_single_record(room_status_query, (booking['room_id'], booking_id))
            if not active or active.get('count', 0) == 0:
                self.execute_update("UPDATE rooms SET status = 'Available' WHERE room_id = %s", (booking['room_id'],))

            return [booking_id, 1]
        except Exception as err:
            print(f"ERROR: SQLite booking status update failed: {err}")
            return None

    def close(self):
        """Close database connection"""
        if self.cursor:
            self.cursor.close()
        
        if self.connection:
            try:
                if self.db_type == 'mysql':
                    if self.connection.is_connected():
                        self.connection.close()
                else:
                    self.connection.close()
            except Exception:
                pass
            print("OK: Database connection closed")

    def get_single_record(self, query, params=None):
        """
        Execute query and return only the first record
        
        Args:
            query (str): SQL query to execute
            params (tuple): Query parameters
        
        Returns:
            dict: Single record as dictionary or None
        """
        if not self.ensure_connection():
            return None

        sql = self._adapt_query(query)
        try:
            if params:
                self.cursor.execute(sql, params)
            else:
                self.cursor.execute(sql)
            
            result = self.cursor.fetchone()
            if self.db_type == 'sqlite' and result is not None:
                return dict(result)
            return result
            
        except (MySQLError, sqlite3.Error) as err:
            print(f"ERROR: Query Error: {err}")
            return None
    
    def reconnect_if_needed(self):
        """Reconnect to database if connection is lost"""
        if not self.connection or not self._is_connected():
            print("WARNING: Connection lost. Reconnecting...")
            self.connect()


# Global database instance
db = DatabaseConnection()

# Ensure database is connected on module import
if not db.connection or not db._is_connected():
    print("ERROR: Failed to connect to database")
    print("Please ensure MySQL is running or SQLite fallback is available")
