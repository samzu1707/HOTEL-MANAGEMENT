# 🏨 Hotel Management System

A complete hotel management system built with **MySQL** database, **Flask** backend API, and **HTML/CSS/JavaScript** frontend.

## 📋 Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Setup Instructions](#setup-instructions)
- [Database Setup](#database-setup)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Frontend Pages](#frontend-pages)
- [Code Explanation](#code-explanation)
- [Troubleshooting](#troubleshooting)

---

## ✨ Features

### 🗄️ Database Features
- **Customers Management**: Store and manage customer information
- **Room Management**: Manage hotel rooms with types and pricing
- **Bookings System**: Create and track room bookings
- **Payment Processing**: Record and track payments

### 🖥️ Backend Features (Flask API)
- RESTful API endpoints for all operations
- Customer registration and retrieval
- Room availability checking
- Booking creation and management
- Payment processing
- Comprehensive error handling
- CORS support for frontend integration

### 🎨 Frontend Features
- **Home Page**: Display hotel statistics and overview
- **Available Rooms**: Search and browse rooms
- **Booking Page**: Multi-step booking process
- **Customer Registration**: Register new customers
- **Responsive Design**: Works on desktop and mobile
- **Real-time Data**: Live updates from database

---

## 📁 Project Structure

```
HOTEL MANAGEMENT/
│
├── database/
│   └── schema.sql           # Complete database schema with sample data
│
├── backend/
│   ├── app.py               # Main Flask application
│   ├── config.py            # Configuration file
│   ├── database.py          # Database connection handler
│   └── requirements.txt     # Python dependencies
│
├── frontend/
│   ├── index.html           # Home page
│   ├── rooms.html           # Available rooms page
│   ├── booking.html         # Booking form page
│   ├── customer.html        # Customer registration page
│   ├── css/
│   │   └── style.css        # Main stylesheet
│   └── js/
│       ├── main.js          # Common functions
│       ├── booking.js       # Booking logic
│       └── customer.js      # Customer functions
│
├── README.md                # This file
└── SETUP_GUIDE.md           # Detailed setup instructions
```

---

## 🛠️ Prerequisites

Before you begin, ensure you have installed:

1. **MySQL Server** (v5.7 or higher)
   - Download: https://dev.mysql.com/downloads/mysql/
   
2. **Python** (v3.7 or higher)
   - Download: https://www.python.org/downloads/
   - ✅ Check "Add Python to PATH" during installation

3. **Git** (Optional, for cloning repository)
   - Download: https://git-scm.com/

4. **Code Editor** (VS Code recommended)
   - Download: https://code.visualstudio.com/

### Verify Installation

```bash
# Check Python version
python --version

# Check MySQL
mysql --version

# Check pip (Python package manager)
pip --version
```

---

## 🚀 Setup Instructions

### Step 1: Create Database

1. **Open MySQL Command Line** or MySQL Workbench

2. **Run the SQL Schema**:
   ```bash
   # Open MySQL
   mysql -u root -p
   
   # If you have a password, enter it when prompted
   # Then run the schema file
   source path/to/database/schema.sql
   ```
   
   Or in MySQL Workbench:
   - File → Open SQL Script → Select `schema.sql`
   - Execute (Ctrl+Enter or Cmd+Enter)

3. **Verify Database Creation**:
   ```sql
   SHOW DATABASES;
   USE hotel_management_db;
   SHOW TABLES;
   ```

### Step 2: Set Up Backend (Flask)

1. **Navigate to Backend Directory**:
   ```bash
   cd path/to/HOTEL MANAGEMENT/backend
   ```

2. **Create Virtual Environment**:
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate
   
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify Installation**:
   ```bash
   pip list
   ```

### Step 3: Configure Database Connection

1. **Edit `config.py`** in the backend folder:
   ```python
   DB_CONFIG = {
       'host': 'localhost',
       'user': 'root',           # Your MySQL username
       'password': '',           # Your MySQL password (if any)
       'database': 'hotel_management_db',
       'port': 3306,
   }
   ```

2. **Update credentials** if your MySQL has a password or different username

---

## 📊 Database Setup

### Database Schema Overview

**CUSTOMERS Table**
- Stores customer information
- Fields: customer_id, name, phone, email, address

**ROOMS Table**
- Stores room information
- Fields: room_id, room_number, room_type, price, status, capacity

**BOOKINGS Table**
- Stores booking information
- Fields: booking_id, customer_id, room_id, check_in, check_out, total_price

**PAYMENTS Table**
- Stores payment information
- Fields: payment_id, booking_id, amount, payment_method, payment_status

### Sample Data Included
The schema includes:
- 5 sample customers
- 8 sample rooms (various types)
- 5 sample bookings
- 5 sample payments

---

## ▶️ Running the Application

### Start the Flask Backend

```bash
# Navigate to backend directory
cd path/to/HOTEL MANAGEMENT/backend

# Activate virtual environment (if not already activated)
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# Run Flask app
python app.py
```

**Expected Output**:
```
 * Serving Flask app 'app'
 * Running on http://localhost:5000
 * Press CTRL+C to stop the server
```

### Open Frontend

1. **Navigate to Frontend Folder**:
   ```bash
   cd path/to/HOTEL MANAGEMENT/frontend
   ```

2. **Open `index.html`** in your browser:
   - Right-click `index.html` → Open with → Browser
   - Or use a local server:
     ```bash
     # Python 3
     python -m http.server 8000
     
     # Then open: http://localhost:8000
     ```

---

## 📚 API Documentation

### Base URL
```
http://localhost:5000/api
```

### Health Check
```
GET /api/health
```

### Customers Endpoints

**Get All Customers**
```
GET /api/customers

Response:
{
    "status": "success",
    "count": 5,
    "data": [
        {
            "customer_id": 1,
            "name": "John Smith",
            "phone": "1234567890",
            "email": "john@email.com",
            "address": "123 Main St"
        }
    ]
}
```

**Get Single Customer**
```
GET /api/customers/<customer_id>
```

**Add New Customer**
```
POST /api/customers

Request Body:
{
    "name": "Customer Name",
    "phone": "1234567890",
    "email": "email@example.com",
    "address": "Address"
}
```

### Rooms Endpoints

**Get All Rooms**
```
GET /api/rooms
GET /api/rooms?status=Available&room_type=Double
```

**Check Available Rooms**
```
POST /api/rooms/available

Request Body:
{
    "check_in": "2026-05-10",
    "check_out": "2026-05-12",
    "guests": 2
}
```

### Bookings Endpoints

**Get All Bookings**
```
GET /api/bookings
```

**Create Booking**
```
POST /api/bookings

Request Body:
{
    "customer_id": 1,
    "room_id": 101,
    "check_in": "2026-05-10",
    "check_out": "2026-05-12",
    "number_of_guests": 2
}
```

### Payments Endpoints

**Create Payment**
```
POST /api/payments

Request Body:
{
    "booking_id": 1,
    "amount": 240.00,
    "payment_method": "Credit Card"
}
```

---

## 🎨 Frontend Pages

### Home Page (index.html)
- Statistics dashboard
- Quick access buttons
- Service features overview

### Available Rooms (rooms.html)
- Search rooms by date and guests
- Filter by room type
- View all rooms with details
- Book room button

### Book Room (booking.html)
- 4-step booking process
- Customer selection/registration
- Room selection
- Booking confirmation
- Payment information

### Register Customer (customer.html)
- Customer registration form
- View registered customers
- Customer information display

---

## 💡 Code Explanation

### Backend Structure (Flask)

**app.py** - Main Application
```python
@app.route('/api/customers', methods=['GET'])
def get_all_customers():
    # Queries database for all customers
    # Returns JSON response
```

Each endpoint:
1. Receives request from frontend
2. Validates input data
3. Queries database
4. Returns JSON response

**database.py** - Database Handler
```python
class DatabaseConnection:
    def execute_query(self, query, params=None):
        # Executes SELECT queries
        # Returns list of results
    
    def execute_update(self, query, params=None):
        # Executes INSERT/UPDATE/DELETE
        # Commits changes to database
```

### Frontend Structure

**index.html** - Page Structure
```html
<nav>Navigation</nav>
<main>Page Content</main>
<footer>Footer</footer>
```

**main.js** - Common Functions
```javascript
// API calls
async function apiGet(endpoint)
async function apiPost(endpoint, payload)

// Utilities
function formatCurrency(amount)
function calculateNights(checkIn, checkOut)
function formatDate(dateString)
```

**booking.js** - Booking Logic
```javascript
// Room selection
function selectRoom(room)

// Step navigation
function nextStep(stepNumber)
function previousStep(stepNumber)

// Create booking
function confirmBooking()
```

---

## 🐛 Troubleshooting

### Problem: "Cannot connect to database"
**Solution**:
- Verify MySQL is running
- Check username and password in `config.py`
- Ensure database name matches in schema

### Problem: "Module not found" error
**Solution**:
- Activate virtual environment
- Reinstall requirements: `pip install -r requirements.txt`

### Problem: "Port 5000 already in use"
**Solution**:
```bash
# Find process using port 5000
netstat -ano | findstr :5000

# Kill process (Windows)
taskkill /PID <PID> /F

# Or change port in app.py:
app.run(port=5001)
```

### Problem: Frontend not loading data
**Solution**:
- Check if Flask backend is running
- Check browser console for errors (F12)
- Verify API endpoint URLs in JavaScript

### Problem: CORS errors
**Solution**:
- Flask-CORS is already enabled in app.py
- Make sure backend is running on http://localhost:5000

---

## 📝 Example Workflows

### 1. Register Customer and Book Room

1. Go to "Register Customer" page
2. Fill in customer details and submit
3. Customer gets registered with ID
4. Go to "Book Room" page
5. Select the newly registered customer
6. Choose check-in and check-out dates
7. Find available rooms
8. Select room and confirm booking

### 2. Check Room Availability

1. Go to "Available Rooms" page
2. Select dates and number of guests
3. Click "Search Available Rooms"
4. View available rooms for those dates
5. Click "Book This Room" to proceed

### 3. Process Payment

1. After booking is created
2. Go to bookings endpoint
3. Create payment record
4. Payment gets recorded in database

---

## 🔐 Security Notes

**For Production Use**:
- Change `SECRET_KEY` in `config.py`
- Use environment variables for credentials
- Enable HTTPS
- Add authentication/authorization
- Validate all inputs
- Use parameterized queries (already implemented)

---

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review API documentation
3. Check browser console (F12)
4. Check Flask terminal output

---

## 📄 License

This project is created for educational purposes.

---

## ✅ Checklist

- [x] Database schema created
- [x] Flask backend with API endpoints
- [x] Frontend HTML pages
- [x] CSS styling
- [x] JavaScript functionality
- [x] Sample data included
- [x] Error handling
- [x] CORS support
- [x] Responsive design
- [x] Documentation

---

**Happy Booking! 🎉**
