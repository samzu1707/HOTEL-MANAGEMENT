"""
Configuration file for Hotel Management System
Contains all configuration variables and database connection settings
"""

import os
from datetime import timedelta

# DATABASE CONFIGURATION

# MySQL Database credentials
DB_CONFIG = {
    'host': 'localhost',          # Database host (usually localhost)
    'user': 'root',               # MySQL username (change if different)
    'password': '',               # MySQL password (change if you have a password)
    'database': 'hotel_management_db',  # Database name
    'port': 3306,                 # MySQL default port
    'autocommit': False,          # Use transactions
    'use_unicode': True,
    'charset': 'utf8mb4'
}

# Fallback database settings
USE_SQLITE_FALLBACK = True
SQLITE_DB_FILENAME = 'hotel_management.db'
SQLITE_DB_PATH = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), SQLITE_DB_FILENAME)
)

# FLASK CONFIGURATION

# Secret key for session management (change this in production)
SECRET_KEY = 'your-secret-key-change-this-in-production'

# Session configuration
PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'

# API CONFIGURATION

# Enable debug mode (disable in production)
DEBUG = True

# JSON configuration
JSON_SORT_KEYS = False
JSONIFY_PRETTYPRINT_REGULAR = True

# CORS CONFIGURATION (For cross-origin requests)
CORS_ORIGINS = ['*']  # Allow all origins in development

# LOGGING CONFIGURATION
LOG_LEVEL = 'INFO'
LOG_FILE = 'hotel_management.log'

# BUSINESS RULES

# Minimum number of days before booking confirmation
BOOKING_MIN_DAYS_IN_ADVANCE = 0  # Can book from today

# Maximum number of days for future bookings
BOOKING_MAX_DAYS_IN_ADVANCE = 365  # Can book up to 1 year in advance

# Maximum guests per room (for validation)
MAX_GUESTS_PER_BOOKING = 10

# Currency for all prices
CURRENCY = 'USD'

# Tax rate (if applicable)
TAX_RATE = 0.10  # 10% 