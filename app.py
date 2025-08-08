from flask import Flask, render_template, request, redirect, url_for, flash, session
import pymysql

app = Flask(__name__)
app.secret_key = 'your_secret_key'

def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="universityhosteldb",
        cursorclass=pymysql.cursors.DictCursor
    )

from pymysql.cursors import DictCursor

@app.route('/booking-status', methods=['GET', 'POST'])
def booking_status():
    booking = None

    if request.method == 'POST':
        # ফর্ম ডেটা প্রসেস
        student_id = int(request.form['user_id'])
        room_no = request.form['room_no'].strip().upper()
        seat_no = request.form['seat_no'].strip().upper()

        print("Form Data:", student_id, room_no, seat_no)  # Debug purpose

        conn = get_db_connection()
        cur = conn.cursor()  # যদি get_db_connection() DictCursor ব্যবহার করে, এটা ঠিক থাকবে

        query = """
            SELECT b.student_id, r.room_no, b.seat_no, b.amount, b.payment_status
            FROM bookings b
            JOIN rooms r ON b.room_id = r.room_id
            WHERE b.student_id = %s AND r.room_no = %s AND b.seat_no = %s
        """
        cur.execute(query, (student_id, room_no, seat_no))
        row = cur.fetchone()

        cur.close()
        conn.close()

        if row:
            # DictCursor হলে কলাম নাম দিয়ে নিতে হবে
            booking = {
                'user_id': row['student_id'],
                'room_no': row['room_no'],
                'seat_no': row['seat_no'],
                'amount': row['amount'],
                'payment_status': row['payment_status']
            }
            flash("Booking found!", "success")
        else:
            flash("No booking found for the provided details.", "danger")

    return render_template('booking_status.html', booking=booking)



@app.route('/book_room', methods=['GET', 'POST'])
def book_room():
    if 'student_id' not in session:
        flash('Please login to book a room.', 'warning')
        return redirect(url_for('login'))

    if request.method == 'POST':
        user_id = request.form['user_id']
        room_id = request.form['room_id']
        seat_no = request.form['seat_no']
        amount = request.form['amount']
        payment_status = request.form['payment_status']
        confirmation_status = 0

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO bookings (user_id, room_id, seat_no, amount, payment_status, confirmation_status)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (user_id, room_id, seat_no, amount, payment_status, confirmation_status))

            conn.commit()
            flash("Room booked successfully!", "success")
        except Exception as e:
            flash(f"Error booking room: {e}", "danger")
        finally:
            cursor.close()
            conn.close()

        return redirect(url_for('book_room'))

    return render_template('book_room.html')

@app.route('/hostel', methods=['GET', 'POST'])
def add_hostel():
    if request.method == 'POST':
        gender = request.form['gender']
        total_rooms = request.form['total_rooms']

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO hostel_details (gender, total_rooms) VALUES (%s, %s)", (gender, total_rooms))
        conn.commit()
        cur.close()
        conn.close()
        flash("Hostel details added successfully!", "success")
        return redirect('/hostel')

    return render_template('hostel.html')

@app.route('/leave', methods=['GET', 'POST'])
def leave_request():
    if request.method == 'POST':
        user_id = request.form['user_id']
        from_date = request.form['from_date']
        to_date = request.form['to_date']
        application = request.form['application']

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO leave_requests (user_id, from_date, to_date, application, confirmation_status)
            VALUES (%s, %s, %s, %s, %s)
        """, (user_id, from_date, to_date, application, False))
        conn.commit()
        cur.close()
        conn.close()
        flash('Leave request submitted successfully!', 'success')
        return redirect('/leave')

    return render_template('leave.html')

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        student_id = request.form['student_id']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute("SELECT * FROM users WHERE student_id = %s AND password = %s", (student_id, password))
        user = cursor.fetchone()

        if user:
            session['user_id'] = user['user_id']
            session['student_id'] = user['student_id']
            flash('Login successful!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Invalid Student ID or Password', 'danger')

        cursor.close()
        conn.close()

    return render_template('login.html')

@app.route('/home')
def home():
    if 'user_id' in session:
        return render_template('home.html')
    else:
        flash('Please login first!', 'warning')
        return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/payment', methods=['GET', 'POST'])
def payment():
    if request.method == 'POST':
        user_id = request.form['user_id']
        advance_pay = request.form['advance_pay']
        cost_per_month = request.form['cost_per_month']
        due_amount = request.form['due_amount']
        pay_due = request.form['pay_due']

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO payments (user_id, advance_pay, cost_per_month, due_amount, pay_due)
            VALUES (%s, %s, %s, %s, %s)
        """, (user_id, advance_pay, cost_per_month, due_amount, pay_due))
        conn.commit()
        cur.close()
        conn.close()

        flash('Payment saved successfully!', 'success')
        return redirect('/payment')

    return render_template('payment.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        student_id = request.form['student_id']
        department = request.form['department']
        address = request.form['address']
        gender = request.form['gender']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE student_id = %s", (student_id,))
        account = cursor.fetchone()

        if account:
            flash('Account already exists for this Student ID!', 'danger')
        else:
            cursor.execute(
                "INSERT INTO users (name, student_id, department, address, gender, password) VALUES (%s, %s, %s, %s, %s, %s)", 
                (name, student_id, department, address, gender, password)
            )
            conn.commit()
            flash('You have successfully registered!', 'success')
            return redirect(url_for('login'))

        cursor.close()
        conn.close()

    return render_template('register.html')

@app.route('/room', methods=['GET', 'POST'])
def add_room():
    if request.method == 'POST':
        room_no = request.form['room_no']
        gender = request.form['gender']
        is_available = request.form['is_available']

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO rooms (room_no, gender, is_available) VALUES (%s, %s, %s)",
                    (room_no, gender, is_available))
        conn.commit()
        cur.close()
        conn.close()
        flash("Room added successfully!", "success")
        return redirect(url_for('add_room'))

    return render_template('room.html')


@app.route('/visitor', methods=['GET', 'POST'])
def visitor():
    if request.method == 'POST':
        user_id = request.form['user_id']
        visitor_name = request.form['visitor_name']
        relation = request.form['relation_with_student']
        student_id = request.form['student_id']

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO visitors (user_id, visitor_name, relation_with_student, student_id)
            VALUES (%s, %s, %s, %s)
        """, (user_id, visitor_name, relation, student_id))
        conn.commit()
        cur.close()
        conn.close()

        flash('Visitor entry submitted successfully!', 'success')
        return redirect('/visitor')

    return render_template('visitor.html')

@app.route('/booking', methods=['GET', 'POST'])
def booking():
    conn = get_db_connection()
    cur = conn.cursor(pymysql.cursors.DictCursor)

    # শুধু available rooms আনবে
    cur.execute("SELECT room_id, room_no FROM rooms WHERE is_available = 1")
    rooms = cur.fetchall()

    if request.method == 'POST':
        student_id = session.get('student_id')  # ধরলাম login করা আছে
        room_id = request.form.get('room_id')
        seat_no = request.form.get('seat_no')
        amount = request.form.get('amount')
        payment_status = request.form.get('payment_status')

        # যদি room select না করে
        if not room_id:
            flash("Please select a room!", "danger")
            return render_template('bookings.html', rooms=rooms)

        # booking insert
        cur.execute("""
            INSERT INTO bookings (student_id, room_id, seat_no, amount, payment_status)
            VALUES (%s, %s, %s, %s, %s)
        """, (student_id, room_id, seat_no, amount, payment_status))

        # booked হলে available flag 0 করে দেবে
        cur.execute("UPDATE rooms SET is_available = 0 WHERE room_id = %s", (room_id,))
        conn.commit()

        flash("Room booked successfully!", "success")
        return redirect(url_for('booking'))

    cur.close()
    conn.close()
    return render_template('bookings.html', rooms=rooms)


@app.route('/test-db')
def test_db():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        cursor.close()
        conn.close()
        return f"Connected! Tables: {tables}"
    except Exception as e:
        return f"DB Connection Failed: {str(e)}"

if __name__ == '__main__':
    app.run(debug=True)
