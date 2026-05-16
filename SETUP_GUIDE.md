# 🛠️ Detailed Setup Guide - Hotel Management System

This guide provides step-by-step instructions to set up and run the Hotel Management System.

---

## 📋 Prerequisites Checklist

Before starting, make sure you have:

- [ ] MySQL Server installed and running
- [ ] Python 3.7+ installed
- [ ] pip (Python package manager) installed
- [ ] Text editor or IDE (VS Code recommended)
- [ ] Internet connection to download packages
- [ ] Administrator access to install software

### Download Links

| Software | Link | Version |
|----------|------|---------|
| MySQL | https://dev.mysql.com/downloads/mysql/ | 5.7+ |
| Python | https://www.python.org/downloads/ | 3.7+ |
| VS Code | https://code.visualstudio.com/ | Latest |
| Git | https://git-scm.com/ | Latest |

---

## 🗄️ Step 1: Database Setup (MySQL)

### 1.1 Install MySQL

**Windows**:
1. Download MySQL installer from https://dev.mysql.com/downloads/mysql/
2. Run installer and follow setup wizard
3. Choose "Developer Default" setup
4. Accept default configuration
5. Configure MySQL as a service
6. Set root password (remember this!)

**macOS**:
```bash
# Using Homebrew
brew install mysql
brew services start mysql
mysql_secure_installation
```

**Linux (Ubuntu)**:
```bash
sudo apt-get update
sudo apt-get install mysql-server
sudo mysql_secure_installation
```

### 1.2 Verify MySQL Installation

```bash
# Test MySQL connection
mysql -u root -p

# If successful, type 'exit' to exit MySQL
exit
```

### 1.3 Create Database

**Option A: Using MySQL Command Line**

```bash
# Open MySQL terminal
mysql -u root -p

# Enter password when prompted

# Now you're in MySQL shell, run:
CREATE DATABASE hotel_management_db;
USE hotel_management_db;
```

**Option B: Using MySQL Workbench**

1. Open MySQL Workbench
2. Click on "MySQL Connections"
3. Double-click to open connection
4. Go to File → Open SQL Script
5. Select the `schema.sql` file from `database/` folder
6. Press Ctrl+Enter to execute

### 1.4 Import Sample Data

```bash
# Make sure you're in MySQL shell and database is selected
USE hotel_management_db;

# Run the SQL file
source /path/to/database/schema.sql
```

Or copy-paste the entire content of `schema.sql` file into MySQL Workbench.

### 1.5 Verify Database Setup

```sql
-- These commands verify your database is set up correctly

-- Show all databases
SHOW DATABASES;

-- Select our database
USE hotel_management_db;

-- Show all tables
SHOW TABLES;

-- Check if customers table exists and has data
SELECT COUNT(*) FROM customers;

-- View sample data
SELECT * FROM customers LIMIT 5;
```

---

## 🐍 Step 2: Python & Flask Setup

### 2.1 Install Python

**Windows**:
1. Download Python from https://www.python.org/downloads/
2. Run installer
3. ⚠️ **IMPORTANT**: Check "Add Python to PATH"
4. Click "Install Now"

**macOS/Linux**:
```bash
# Usually pre-installed. Check version
python3 --version
```

### 2.2 Verify Python Installation

```bash
# Check Python version (should be 3.7+)
python --version

# Check pip (package manager)
pip --version

# Check pip location
pip show pip
```

### 2.3 Navigate to Backend Folder

```bash
# Navigate to backend directory
cd "path/to/HOTEL MANAGEMENT/backend"

# Verify you're in correct folder (should see: app.py, config.py, database.py)
dir  # Windows
ls   # macOS/Linux
```

### 2.4 Create Virtual Environment

Virtual Environment isolates project dependencies.

**Windows**:
```bash
# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate

# You should see (venv) at the beginning of command line
```

**macOS/Linux**:
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# You should see (venv) at the beginning of command line
```

### 2.5 Install Python Dependencies

```bash
# Make sure virtual environment is activated (you should see (venv) prefix)

# Install from requirements.txt
pip install -r requirements.txt

# This installs:
# - Flask (web framework)
# - Flask-CORS (cross-origin support)
# - mysql-connector-python (database driver)
# - and dependencies
```

### 2.6 Verify Installation

```bash
# List installed packages
pip list

# Should see:
# - Flask
# - flask-cors
# - mysql-connector-python
# - Others
```

---

## 🔧 Step 3: Configure Backend

### 3.1 Edit Configuration File

Open `backend/config.py` and update database credentials:

```python
DB_CONFIG = {
    'host': 'localhost',          # Change if MySQL is on different server
    'user': 'root',               # Change if using different MySQL user
    'password': '',               # Add your MySQL password here
    'database': 'hotel_management_db',  # Keep as is
    'port': 3306,                 # Keep as is (default MySQL port)
}
```

**Example with password**:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_mysql_password',  # Add your password
    'database': 'hotel_management_db',
    'port': 3306,
}
```

### 3.2 Test Database Connection

Create a test file `test_connection.py`:

```python
from database import db

if db.connection and db.connection.is_connected():
    print("✓ Database connection successful!")
else:
    print("✗ Database connection failed!")
```

Run it:
```bash
python test_connection.py
```

---

## 🚀 Step 4: Run Flask Backend

### 4.1 Start Flask Server

```bash
# Make sure:
# 1. Virtual environment is activated (you see (venv) prefix)
# 2. You're in backend directory
# 3. MySQL is running

# Run Flask application
python app.py
```

**Expected Output**:
```
╔══════════════════════════════════════════════════════════╗
║         Hotel Management System - API Server             ║
║                Starting Flask Application                ║
╚══════════════════════════════════════════════════════════╝

📍 Server running at: http://localhost:5000
📍 API Documentation: http://localhost:5000/api/*
📍 Frontend: Open 'frontend/index.html' in your browser

⚠️  Press CTRL+C to stop the server

* Running on http://0.0.0.0:5000
```

### 4.2 Test API Connection

Open browser and go to:
```
http://localhost:5000/api/health
```

You should see:
```json
{
    "status": "success",
    "message": "API is running",
    "database": "connected",
    "timestamp": "2026-05-06T..."
}
```

---

## 🌐 Step 5: Open Frontend

### 5.1 Option A: Direct File Opening

1. Navigate to `frontend/` folder
2. Right-click `index.html`
3. Select "Open with" → Your browser

### 5.2 Option B: Using Local Server (Recommended)

Running through a server is better for development.

**Using Python**:
```bash
# Navigate to frontend folder
cd ../frontend

# Python 3
python -m http.server 8000

# Then open browser: http://localhost:8000
```

**Using VS Code Live Server**:
1. Install "Live Server" extension in VS Code
2. Right-click `index.html`
3. Select "Open with Live Server"

---

## ✅ Verification Checklist

After setup, verify everything works:

### Database
- [ ] MySQL is running
- [ ] Database `hotel_management_db` exists
- [ ] All tables created (customers, rooms, bookings, payments)
- [ ] Sample data is loaded

### Backend
- [ ] Python virtual environment created and activated
- [ ] Flask is running on http://localhost:5000
- [ ] API health check returns success
- [ ] All dependencies installed

### Frontend
- [ ] Home page loads in browser
- [ ] Statistics display data
- [ ] Navigation links work
- [ ] Can navigate to all pages

---

## 🎯 Complete Workflow Test

### 1. Register a Customer
1. Go to "Register Customer" page
2. Fill in details:
   - Name: "Test Customer"
   - Phone: "5555555555"
   - Email: "test@example.com"
   - Address: "123 Test Street"
3. Click Register
4. Should see success message

### 2. Check Available Rooms
1. Go to "Available Rooms" page
2. Select any future dates
3. Click "Search Available Rooms"
4. Should see available rooms

### 3. Make Booking
1. Go to "Book Room" page
2. Select the registered customer
3. Select dates and number of guests
4. Click "Find Available Rooms"
5. Select a room
6. Complete booking
7. Should see confirmation

---

## 🐛 Common Issues & Solutions

### Issue: "Cannot find module 'flask'"

**Solution**:
```bash
# Make sure virtual environment is activated
# You should see (venv) prefix in terminal

# If not activated, run:
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# Then reinstall
pip install -r requirements.txt
```

### Issue: "Connection refused" when accessing API

**Solution**:
1. Check if Flask is running (you should see server output)
2. If not, start Flask: `python app.py`
3. Check if it's running on correct port (5000)
4. Try accessing health check: http://localhost:5000/api/health

### Issue: "MySQL connection error"

**Solution**:
1. Check MySQL is running
2. Open terminal and try: `mysql -u root -p`
3. Verify credentials in `config.py`
4. Check database name: `hotel_management_db`

### Issue: "Frontend not showing data"

**Solution**:
1. Open browser DevTools (F12)
2. Check Console tab for errors
3. Check Network tab to see API calls
4. Verify Flask backend is running
5. Check if API endpoints return data

### Issue: "CORS error in browser"

**Solution**:
- CORS is already configured in Flask
- Make sure Flask is running
- Clear browser cache (Ctrl+Shift+Delete)
- Try different browser

---

## 📚 File Organization

```
HOTEL MANAGEMENT/
├── database/
│   └── schema.sql              # Run this first to create database
├── backend/                    # Run Python Flask from here
│   ├── venv/                   # Virtual environment (created locally)
│   ├── app.py                  # Start this with: python app.py
│   ├── config.py               # Update database credentials here
│   ├── database.py             # Database helper functions
│   └── requirements.txt        # Install with: pip install -r requirements.txt
└── frontend/                   # Open index.html in browser
    ├── index.html
    ├── rooms.html
    ├── booking.html
    ├── customer.html
    ├── css/style.css
    └── js/
        ├── main.js
        ├── booking.js
        └── customer.js
```

---

## 🔄 Typical Workflow for Development

1. **Start MySQL**
   ```bash
   # Already running as service, or
   mysql -u root -p
   ```

2. **Start Flask Backend**
   ```bash
   cd backend
   venv\Scripts\activate  # or source venv/bin/activate
   python app.py
   ```

3. **Open Frontend**
   - Use Live Server in VS Code, or
   - Open `frontend/index.html` in browser

4. **Test Features**
   - Register customers
   - Search rooms
   - Make bookings
   - Check database

5. **Stop Server**
   - Press Ctrl+C in terminal running Flask

---

## 🎓 Learning Resources

- **Flask**: https://flask.palletsprojects.com/
- **MySQL**: https://dev.mysql.com/doc/
- **Python**: https://docs.python.org/3/
- **JavaScript**: https://developer.mozilla.org/en-US/docs/Web/JavaScript/

---

## 📞 Quick Reference

### Database Connection
```bash
mysql -u root -p
mysql -u root -p < database/schema.sql
```

### Start Backend
```bash
cd backend
venv\Scripts\activate
python app.py
```

### Stop Server
```
Press Ctrl+C
```

### Deactivate Virtual Environment
```bash
deactivate
```

### Clear Python Cache
```bash
rm -r __pycache__  # macOS/Linux
rmdir /s __pycache__  # Windows
```

---

## ✨ You're All Set!

If you've followed all steps:
- ✅ Database is running
- ✅ Flask backend is running
- ✅ Frontend is accessible
- ✅ Sample data is loaded

**Now you can start using the Hotel Management System!**

For any issues, refer back to the "Common Issues & Solutions" section.

---

**Last Updated**: May 2026
