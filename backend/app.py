"""
Hotel Management System - Flask API
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime, timedelta
import json
import os
from config import (
    SECRET_KEY, DB_CONFIG, BOOKING_MAX_DAYS_IN_ADVANCE,
    BOOKING_MIN_DAYS_IN_ADVANCE, MAX_GUESTS_PER_BOOKING, CURRENCY
)
from database import db

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'frontend')

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')
app.secret_key = SECRET_KEY
CORS(app)


@app.errorhandler(404)
def not_found(error):
    return jsonify({'status': 'error', 'message': 'Endpoint not found', 'code': 404}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'status': 'error', 'message': 'Internal server error', 'code': 500}), 500


def validate_email(email):
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_phone(phone):
    import re
    pattern = r'^[0-9]{10,}$'
    return re.match(pattern, phone) is not None


def calculate_nights(check_in, check_out):
    try:
        in_date = datetime.strptime(check_in, '%Y-%m-%d')
        out_date = datetime.strptime(check_out, '%Y-%m-%d')
        return (out_date - in_date).days
    except:
        return 0


# ============ ROOT ============

@app.route('/', methods=['GET'])
def index():
    return send_from_directory(FRONTEND_DIR, 'index.html')


# ============ HEALTH CHECK ============

@app.route('/api/health', methods=['GET'])
def health_check():
    try:
        db.reconnect_if_needed()
        query = "SELECT COUNT(*) as count FROM customers"
        result = db.execute_query(query)
        db_status = "connected" if result is not None else "disconnected"

        return jsonify({
            'status': 'success',
            'message': 'API is running',
            'database': db_status,
            'timestamp': datetime.now().isoformat()
        }), 200

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ============ CUSTOMERS ============

@app.route('/api/customers', methods=['GET'])
def get_all_customers():
    try:
        db.reconnect_if_needed()

        query = """
            SELECT customer_id, full_name AS name, phone, email, address, 
                   DATE_FORMAT(created_at, '%Y-%m-%d %H:%i:%s') as created_date
            FROM customers
            ORDER BY customer_id DESC
        """

        customers = db.execute_query(query)

        return jsonify({
            'status': 'success',
            'count': len(customers) if customers else 0,
            'data': customers
        }), 200

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/customers/<int:customer_id>', methods=['GET'])
def get_customer(customer_id):
    try:
        db.reconnect_if_needed()

        query = """
            SELECT customer_id, full_name AS name, phone, email, address,
                   DATE_FORMAT(created_at, '%Y-%m-%d %H:%i:%s') as created_date
            FROM customers
            WHERE customer_id = %s
        """

        customer = db.get_single_record(query, (customer_id,))

        if customer:
            return jsonify({'status': 'success', 'data': customer}), 200
        else:
            return jsonify({'status': 'error', 'message': f'Customer with ID {customer_id} not found'}), 404

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/customers', methods=['POST'])
def add_customer():
    try:
        data = request.get_json()

        if not data:
            return jsonify({'status': 'error', 'message': 'No data provided'}), 400

        name = data.get('name', '').strip()
        phone = data.get('phone', '').strip()
        email = data.get('email', '').strip()
        address = data.get('address', '').strip()

        errors = []

        if not name or len(name) < 2:
            errors.append('Name must be at least 2 characters')

        if not phone or not validate_phone(phone):
            errors.append('Phone must be at least 10 digits')

        if not email or not validate_email(email):
            errors.append('Invalid email format')

        if not address:
            errors.append('Address is required')

        if errors:
            return jsonify({'status': 'error', 'message': errors}), 400

        db.reconnect_if_needed()

        check_email = "SELECT customer_id FROM customers WHERE email = %s"
        existing = db.get_single_record(check_email, (email,))

        if existing:
            return jsonify({'status': 'error', 'message': 'Email already registered'}), 409

        check_phone = "SELECT customer_id FROM customers WHERE phone = %s"
        existing = db.get_single_record(check_phone, (phone,))

        if existing:
            return jsonify({'status': 'error', 'message': 'Phone number already registered'}), 409

        insert_query = """
            INSERT INTO customers (full_name, phone, email, address)
            VALUES (%s, %s, %s, %s)
        """

        result = db.execute_update(insert_query, (name, phone, email, address))

        if result['success']:
            new_customer = db.get_single_record(
                "SELECT customer_id, full_name AS name, phone, email, address FROM customers WHERE customer_id = %s",
                (result['last_id'],)
            )

            return jsonify({
                'status': 'success',
                'message': 'Customer added successfully',
                'data': new_customer
            }), 201
        else:
            return jsonify({'status': 'error', 'message': result['message']}), 500

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ============ ROOMS ============

@app.route('/api/rooms', methods=['GET'])
def get_all_rooms():
    try:
        db.reconnect_if_needed()

        status = request.args.get('status')
        room_type = request.args.get('room_type')

        query = "SELECT * FROM rooms WHERE 1=1"
        params = []

        if status:
            query += " AND status = %s"
            params.append(status)

        if room_type:
            query += " AND room_type = %s"
            params.append(room_type)

        room_category = request.args.get('category')
        if room_category:
            query += " AND category = %s"
            params.append(room_category)

        query += " ORDER BY room_id"

        if params:
            rooms = db.execute_query(query, tuple(params))
        else:
            rooms = db.execute_query(query)

        return jsonify({
            'status': 'success',
            'count': len(rooms) if rooms else 0,
            'data': rooms
        }), 200

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/rooms/available', methods=['POST'])
def check_available_rooms():
    try:
        data = request.get_json()

        if not data:
            return jsonify({'status': 'error', 'message': 'No data provided'}), 400

        check_in = data.get('check_in')
        check_out = data.get('check_out')
        guests = data.get('guests', 1)

        try:
            in_date = datetime.strptime(check_in, '%Y-%m-%d')
            out_date = datetime.strptime(check_out, '%Y-%m-%d')
        except:
            return jsonify({'status': 'error', 'message': 'Invalid date format. Use YYYY-MM-DD'}), 400

        if out_date <= in_date:
            return jsonify({'status': 'error', 'message': 'Check-out date must be after check-in date'}), 400

        if guests < 1 or guests > MAX_GUESTS_PER_BOOKING:
            return jsonify({
                'status': 'error',
                'message': f'Number of guests must be between 1 and {MAX_GUESTS_PER_BOOKING}'
            }), 400

        db.reconnect_if_needed()

        query = """
            SELECT r.room_id, r.room_number, r.room_type, r.category, r.capacity, 
                   r.price, r.status, r.description, r.amenities
            FROM rooms r
            WHERE r.status != 'Maintenance'
            AND r.capacity >= %s
            AND r.room_id NOT IN (
                SELECT DISTINCT room_id FROM bookings 
                WHERE booking_status IN ('Confirmed', 'Checked-In')
                AND (check_in < %s AND check_out > %s)
            )
            ORDER BY r.price ASC
        """

        available_rooms = db.execute_query(query, (guests, check_out, check_in))

        return jsonify({
            'status': 'success',
            'check_in': check_in,
            'check_out': check_out,
            'guests': guests,
            'count': len(available_rooms) if available_rooms else 0,
            'data': available_rooms
        }), 200

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ============ BOOKINGS ============

@app.route('/api/bookings', methods=['GET'])
def get_all_bookings():
    try:
        db.reconnect_if_needed()

        status = request.args.get('status')
        customer_id = request.args.get('customer_id')

        query = """
            SELECT b.booking_id, b.customer_id, b.room_id, c.full_name as customer_name,
                   c.email, c.phone, r.room_number, r.room_type, r.price,
                   b.check_in, b.check_out, b.number_of_guests, b.total_price,
                   b.booking_status, DATE_FORMAT(b.booking_date, '%Y-%m-%d %H:%i:%s') as booking_date
            FROM bookings b
            JOIN customers c ON b.customer_id = c.customer_id
            JOIN rooms r ON b.room_id = r.room_id
            WHERE 1=1
        """
        params = []

        if status:
            query += " AND b.booking_status = %s"
            params.append(status)

        if customer_id:
            query += " AND b.customer_id = %s"
            params.append(customer_id)

        query += " ORDER BY b.booking_id DESC"

        if params:
            bookings = db.execute_query(query, tuple(params))
        else:
            bookings = db.execute_query(query)

        return jsonify({
            'status': 'success',
            'count': len(bookings) if bookings else 0,
            'data': bookings
        }), 200

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/bookings/<int:booking_id>', methods=['GET'])
def get_booking(booking_id):
    try:
        db.reconnect_if_needed()

        query = """
            SELECT b.booking_id, b.customer_id, b.room_id, c.full_name as customer_name,
                   c.email, c.phone, c.address, r.room_number, r.room_type, r.price,
                   b.check_in, b.check_out, b.number_of_guests, b.total_price,
                   b.booking_status, DATE_FORMAT(b.booking_date, '%Y-%m-%d %H:%i:%s') as booking_date
            FROM bookings b
            JOIN customers c ON b.customer_id = c.customer_id
            JOIN rooms r ON b.room_id = r.room_id
            WHERE b.booking_id = %s
        """

        booking = db.get_single_record(query, (booking_id,))

        if not booking:
            return jsonify({'status': 'error', 'message': f'Booking with ID {booking_id} not found'}), 404

        payment_query = """
            SELECT payment_id, amount, DATE_FORMAT(payment_date, '%Y-%m-%d %H:%i:%s') as payment_date,
                   payment_method, payment_status, transaction_id
            FROM payments
            WHERE booking_id = %s
        """

        payments = db.execute_query(payment_query, (booking_id,))
        booking['payments'] = payments if payments else []

        return jsonify({'status': 'success', 'data': booking}), 200

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/bookings', methods=['POST'])
def create_booking():
    try:
        data = request.get_json()

        if not data:
            return jsonify({'status': 'error', 'message': 'No data provided'}), 400

        customer_id = data.get('customer_id')
        room_id = data.get('room_id')
        check_in = data.get('check_in')
        check_out = data.get('check_out')
        number_of_guests = data.get('number_of_guests', 1)
        special_requests = data.get('special_requests', '').strip()

        errors = []

        if not customer_id:
            errors.append('Customer ID is required')

        if not room_id:
            errors.append('Room ID is required')

        if not check_in or not check_out:
            errors.append('Check-in and check-out dates are required')

        if errors:
            return jsonify({'status': 'error', 'message': errors}), 400

        try:
            in_date = datetime.strptime(check_in, '%Y-%m-%d')
            out_date = datetime.strptime(check_out, '%Y-%m-%d')
        except:
            return jsonify({'status': 'error', 'message': 'Invalid date format. Use YYYY-MM-DD'}), 400

        if out_date <= in_date:
            return jsonify({'status': 'error', 'message': 'Check-out date must be after check-in date'}), 400

        nights = (out_date - in_date).days

        if nights > BOOKING_MAX_DAYS_IN_ADVANCE:
            return jsonify({
                'status': 'error',
                'message': f'Bookings can be maximum {BOOKING_MAX_DAYS_IN_ADVANCE} days in advance'
            }), 400

        if number_of_guests < 1 or number_of_guests > MAX_GUESTS_PER_BOOKING:
            errors.append(f'Number of guests must be between 1 and {MAX_GUESTS_PER_BOOKING}')

        if errors:
            return jsonify({'status': 'error', 'message': errors}), 400

        db.reconnect_if_needed()

        customer_check = "SELECT customer_id FROM customers WHERE customer_id = %s"
        if not db.get_single_record(customer_check, (customer_id,)):
            return jsonify({'status': 'error', 'message': 'Customer not found'}), 404

        room_check = "SELECT room_id, price, capacity FROM rooms WHERE room_id = %s"
        room = db.get_single_record(room_check, (room_id,))

        if not room:
            return jsonify({'status': 'error', 'message': 'Room not found'}), 404

        if room['capacity'] < number_of_guests:
            return jsonify({
                'status': 'error',
                'message': f'Room capacity is {room["capacity"]}, cannot accommodate {number_of_guests} guests'
            }), 400

        availability_check = """
            SELECT booking_id FROM bookings 
            WHERE room_id = %s 
            AND booking_status IN ('Confirmed', 'Checked-In')
            AND (check_in < %s AND check_out > %s)
        """

        if db.get_single_record(availability_check, (room_id, check_out, check_in)):
            return jsonify({'status': 'error', 'message': 'Room is not available for selected dates'}), 409

        procedure_params = [customer_id, room_id, check_in, check_out, number_of_guests, special_requests, 0]
        result_params = db.call_procedure('sp_create_booking', procedure_params)

        if not result_params or not result_params[-1]:
            return jsonify({'status': 'error', 'message': 'Unable to create booking at this time'}), 500

        booking_id = result_params[-1]
        new_booking = db.get_single_record(
            "SELECT booking_id, customer_id, room_id, check_in, check_out, number_of_guests, subtotal AS total_price FROM bookings WHERE booking_id = %s",
            (booking_id,)
        )

        if new_booking:
            return jsonify({
                'status': 'success',
                'message': 'Booking created successfully',
                'data': new_booking
            }), 201
        else:
            return jsonify({'status': 'error', 'message': 'Booking created but could not be retrieved'}), 500

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/bookings/history', methods=['GET'])
def get_booking_history():
    try:
        db.reconnect_if_needed()

        query = """
            SELECT b.booking_id, b.customer_id, b.room_id, c.full_name as customer_name,
                   c.email, c.phone, r.room_number, r.room_type, r.category,
                   b.check_in, b.check_out, b.number_of_guests, b.subtotal, b.tax_amount,
                   b.total_price, b.special_requests, b.booking_status,
                   DATE_FORMAT(b.created_at, '%Y-%m-%d %H:%i:%s') as created_at,
                   DATE_FORMAT(b.updated_at, '%Y-%m-%d %H:%i:%s') as updated_at
            FROM bookings b
            JOIN customers c ON b.customer_id = c.customer_id
            JOIN rooms r ON b.room_id = r.room_id
            ORDER BY b.booking_id DESC
        """

        bookings = db.execute_query(query)
        return jsonify({'status': 'success', 'count': len(bookings) if bookings else 0, 'data': bookings}), 200

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/bookings/<int:booking_id>/checkout', methods=['POST'])
def checkout_booking(booking_id):
    try:
        db.reconnect_if_needed()
        procedure_params = [booking_id, 0]
        result_params = db.call_procedure('sp_checkout_booking', procedure_params)

        if not result_params or result_params[-1] != 1:
            return jsonify({'status': 'error', 'message': 'Unable to check out booking'}), 400

        return jsonify({'status': 'success', 'message': 'Booking checked out successfully'}), 200

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/bookings/<int:booking_id>/cancel', methods=['POST'])
def cancel_booking(booking_id):
    try:
        db.reconnect_if_needed()
        procedure_params = [booking_id, 0]
        result_params = db.call_procedure('sp_cancel_booking', procedure_params)

        if not result_params or result_params[-1] != 1:
            return jsonify({'status': 'error', 'message': 'Unable to cancel booking'}), 400

        return jsonify({'status': 'success', 'message': 'Booking cancelled successfully'}), 200

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ============ PAYMENTS ============

@app.route('/api/payments', methods=['POST'])
def create_payment():
    try:
        data = request.get_json()

        if not data:
            return jsonify({'status': 'error', 'message': 'No data provided'}), 400

        booking_id = data.get('booking_id')
        amount = data.get('amount')
        payment_method = data.get('payment_method')
        transaction_id = data.get('transaction_id', '')
        notes = data.get('notes', '')

        errors = []

        if not booking_id:
            errors.append('Booking ID is required')

        if not amount or amount <= 0:
            errors.append('Valid amount is required')

        if not payment_method or payment_method not in ['Credit Card', 'Debit Card', 'Cash', 'Online Transfer']:
            errors.append('Valid payment method is required')

        if errors:
            return jsonify({'status': 'error', 'message': errors}), 400

        db.reconnect_if_needed()

        booking_check = "SELECT booking_id, total_price FROM bookings WHERE booking_id = %s"
        booking = db.get_single_record(booking_check, (booking_id,))

        if not booking:
            return jsonify({'status': 'error', 'message': 'Booking not found'}), 404

        payment_check = "SELECT SUM(amount) as total_paid FROM payments WHERE booking_id = %s AND payment_status != 'Failed'"
        result = db.get_single_record(payment_check, (booking_id,))

        total_paid = result['total_paid'] if result and result['total_paid'] else 0

        if total_paid >= booking['total_price']:
            return jsonify({'status': 'error', 'message': 'Booking is already fully paid'}), 409

        if total_paid + amount > booking['total_price']:
            return jsonify({
                'status': 'error',
                'message': f'Payment amount exceeds booking total. Remaining: ${booking["total_price"] - total_paid:.2f}'
            }), 400

        insert_query = """
            INSERT INTO payments (booking_id, amount, payment_method, payment_status, transaction_id, notes)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        result = db.execute_update(insert_query, (
            booking_id, amount, payment_method, 'Completed', transaction_id, notes
        ))

        if result['success']:
            new_payment = db.get_single_record(
                "SELECT payment_id, booking_id, amount, payment_method, payment_status FROM payments WHERE payment_id = %s",
                (result['last_id'],)
            )

            return jsonify({
                'status': 'success',
                'message': 'Payment processed successfully',
                'data': new_payment
            }), 201
        else:
            return jsonify({'status': 'error', 'message': result['message']}), 500

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/payments/booking/<int:booking_id>', methods=['GET'])
def get_booking_payments(booking_id):
    try:
        db.reconnect_if_needed()

        query = """
            SELECT payment_id, amount, 
                   DATE_FORMAT(payment_date, '%Y-%m-%d %H:%i:%s') as payment_date,
                   payment_method, payment_status, transaction_id
            FROM payments
            WHERE booking_id = %s
            ORDER BY payment_date DESC
        """

        payments = db.execute_query(query, (booking_id,))

        booking_query = "SELECT total_price FROM bookings WHERE booking_id = %s"
        booking = db.get_single_record(booking_query, (booking_id,))

        if not booking:
            return jsonify({'status': 'error', 'message': 'Booking not found'}), 404

        total_paid = sum([p['amount'] for p in (payments if payments else [])])

        return jsonify({
            'status': 'success',
            'booking_id': booking_id,
            'total_amount': booking['total_price'],
            'total_paid': total_paid,
            'remaining': max(0, booking['total_price'] - total_paid),
            'payment_count': len(payments) if payments else 0,
            'data': payments
        }), 200

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500



@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    try:
        db.reconnect_if_needed()

        stats = {}

        customers_query = "SELECT COUNT(*) as count FROM customers"
        result = db.get_single_record(customers_query)
        stats['total_customers'] = result['count'] if result else 0

        rooms_query = "SELECT COUNT(*) as count FROM rooms"
        result = db.get_single_record(rooms_query)
        stats['total_rooms'] = result['count'] if result else 0

        available_query = "SELECT COUNT(*) as count FROM rooms WHERE status = 'Available'"
        result = db.get_single_record(available_query)
        stats['available_rooms'] = result['count'] if result else 0

        occupied_query = "SELECT COUNT(*) as count FROM rooms WHERE status = 'Occupied'"
        result = db.get_single_record(occupied_query)
        stats['occupied_rooms'] = result['count'] if result else 0

        bookings_query = "SELECT COUNT(*) as count FROM bookings"
        result = db.get_single_record(bookings_query)
        stats['total_bookings'] = result['count'] if result else 0

        confirmed_query = "SELECT COUNT(*) as count FROM bookings WHERE booking_status = 'Confirmed'"
        result = db.get_single_record(confirmed_query)
        stats['confirmed_bookings'] = result['count'] if result else 0

        revenue_query = "SELECT SUM(amount) as total FROM payments WHERE payment_status = 'Completed'"
        result = db.get_single_record(revenue_query)
        stats['total_revenue'] = float(result['total']) if result and result['total'] else 0.0

        avg_price_query = "SELECT AVG(price) as avg_price FROM rooms"
        result = db.get_single_record(avg_price_query)
        stats['average_room_price'] = float(result['avg_price']) if result and result['avg_price'] else 0.0

        return jsonify({'status': 'success', 'data': stats}), 200

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


if __name__ == '__main__':

    print("Server running at: http://localhost:5000")
    print("API Documentation: http://localhost:5000/api/*")
    print("Frontend: Open 'frontend/index.html' in your browser")
    print("Press CTRL+C to stop the server")

    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=True    )