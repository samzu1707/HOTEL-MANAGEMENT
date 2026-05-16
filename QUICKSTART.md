# ⚡ Quick Start Guide - 5 Minutes

Get the Hotel Management System running in **5 minutes**!

---

## Prerequisites (Already Installed?)

- [x] **MySQL** - Running as service
- [x] **Python 3.7+** - Installed
- [x] **pip** - Installed with Python

---

## 5-Minute Setup

### Step 1: Create Database (1 min)
```bash
# Open MySQL
mysql -u root -p

# Paste all content from: database/schema.sql
# Or run this command in MySQL console:
source path/to/database/schema.sql

# Exit
exit
```

### Step 2: Setup Backend (2 min)
```bash
# Go to backend folder
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### Step 3: Start Flask (1 min)
```bash
# From backend folder with virtual environment activated
python app.py
```

✅ **Server running at: http://localhost:5000**

### Step 4: Open Frontend (1 min)
```bash
# Open this file in your browser:
frontend/index.html
```

---

## ✅ Done!

You should see:
- ✓ Home page with statistics
- ✓ Navigation to all pages
- ✓ Ability to register customers
- ✓ Ability to book rooms

---

## Common Commands

| Task | Command |
|------|---------|
| **Activate Environment** | `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Mac/Linux) |
| **Install Dependencies** | `pip install -r requirements.txt` |
| **Start Backend** | `python app.py` |
| **Stop Backend** | `Ctrl+C` |
| **Deactivate Environment** | `deactivate` |
| **Check MySQL Status** | `mysql -u root -p` |

---

## API Endpoints (All Working!)

```
GET  /api/health               - Check API status
GET  /api/customers            - Get all customers
POST /api/customers            - Add new customer
GET  /api/rooms                - Get all rooms
POST /api/rooms/available      - Find available rooms
GET  /api/bookings             - Get all bookings
POST /api/bookings             - Create booking
POST /api/payments             - Process payment
GET  /api/statistics           - Get statistics
```

---

## Next Steps

1. **Register a Customer**: Go to "Register Customer" page
2. **Search Rooms**: Go to "Available Rooms" page
3. **Make Booking**: Go to "Book Room" page
4. **Check Database**: Use MySQL to verify data

---

## Troubleshooting (30 seconds)

| Problem | Solution |
|---------|----------|
| **API Error** | Make sure Flask is running (`python app.py`) |
| **Database Error** | Check MySQL is running and credentials in `config.py` |
| **Frontend Blank** | Check browser console (F12) for errors |
| **Port 5000 in use** | Kill process or change port in `app.py` |

---

## File Structure

```
HOTEL MANAGEMENT/
├── database/schema.sql        ← Run this first
├── backend/
│   ├── app.py                ← Run this
│   ├── config.py             ← Update credentials here
│   └── requirements.txt       ← Install from this
└── frontend/
    └── index.html            ← Open this in browser
```

---

## Database Included!

Sample data already loaded:
- **5 Customers** ready to book
- **8 Rooms** with different types
- **5 Sample Bookings**
- **Payment Records**

---

## 🎉 You're Ready!

Start using the Hotel Management System now!

**Questions?** See README.md or SETUP_GUIDE.md for detailed information.

---

**Remember**: Keep Flask running while using the application!
