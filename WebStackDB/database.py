import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

DATABASE = 'event_booking.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            date TEXT NOT NULL,
            location TEXT NOT NULL,
            seats INTEGER NOT NULL,
            available_seats INTEGER NOT NULL,
            organizer_id INTEGER NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TEXT NOT NULL,
            FOREIGN KEY (organizer_id) REFERENCES users (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            event_id INTEGER NOT NULL,
            ticket_id TEXT UNIQUE NOT NULL,
            booking_date TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (event_id) REFERENCES events (id)
        )
    ''')
    
    admin_email = 'admin@eventbooking.com'
    admin_password_plain = os.environ.get('ADMIN_PASSWORD')
    
    if admin_password_plain:
        print(f"INFO: Using ADMIN_PASSWORD from environment variable")
    else:
        admin_password_plain = 'admin123'
        print("=" * 70)
        print("WARNING: Using default development admin credentials")
        print(f"Email: {admin_email}")
        print(f"Password: {admin_password_plain}")
        print("FOR DEVELOPMENT/DEMO ONLY - Set ADMIN_PASSWORD env var for production")
        print("=" * 70)
    
    admin_password_hash = hash_password(admin_password_plain)
    try:
        cursor.execute(
            'INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)',
            ('Admin User', admin_email, admin_password_hash, 'admin')
        )
    except sqlite3.IntegrityError:
        pass
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

def hash_password(password):
    return generate_password_hash(password)

def create_user(name, email, password, role='user'):
    conn = get_db_connection()
    hashed_password = hash_password(password)
    try:
        cursor = conn.execute(
            'INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)',
            (name, email, hashed_password, role)
        )
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return user_id
    except sqlite3.IntegrityError:
        conn.close()
        return None

def get_user_by_email(email):
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
    conn.close()
    return user

def verify_user(email, password):
    user = get_user_by_email(email)
    if user and check_password_hash(user['password'], password):
        return user
    return None

def create_event(title, description, date, location, seats, organizer_id):
    conn = get_db_connection()
    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cursor = conn.execute(
        'INSERT INTO events (title, description, date, location, seats, available_seats, organizer_id, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
        (title, description, date, location, seats, seats, organizer_id, created_at)
    )
    event_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return event_id

def get_all_events():
    conn = get_db_connection()
    events = conn.execute('SELECT * FROM events ORDER BY date ASC').fetchall()
    conn.close()
    return events

def get_approved_events():
    conn = get_db_connection()
    events = conn.execute('SELECT * FROM events WHERE status = "approved" ORDER BY date ASC').fetchall()
    conn.close()
    return events

def get_event_by_id(event_id):
    conn = get_db_connection()
    event = conn.execute('SELECT * FROM events WHERE id = ?', (event_id,)).fetchone()
    conn.close()
    return event

def get_events_by_organizer(organizer_id):
    conn = get_db_connection()
    events = conn.execute('SELECT * FROM events WHERE organizer_id = ? ORDER BY date ASC', (organizer_id,)).fetchall()
    conn.close()
    return events

def update_event(event_id, title, description, date, location, seats):
    conn = get_db_connection()
    event = get_event_by_id(event_id)
    booked_seats = event['seats'] - event['available_seats']
    new_available_seats = seats - booked_seats
    
    conn.execute(
        'UPDATE events SET title = ?, description = ?, date = ?, location = ?, seats = ?, available_seats = ? WHERE id = ?',
        (title, description, date, location, seats, new_available_seats, event_id)
    )
    conn.commit()
    conn.close()

def delete_event(event_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM bookings WHERE event_id = ?', (event_id,))
    conn.execute('DELETE FROM events WHERE id = ?', (event_id,))
    conn.commit()
    conn.close()

def create_booking(user_id, event_id):
    conn = get_db_connection()
    event = get_event_by_id(event_id)
    
    if event['available_seats'] <= 0:
        conn.close()
        return None
    
    import random
    ticket_id = f"TKT{event_id}{user_id}{random.randint(1000, 9999)}"
    booking_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    cursor = conn.execute(
        'INSERT INTO bookings (user_id, event_id, ticket_id, booking_date) VALUES (?, ?, ?, ?)',
        (user_id, event_id, ticket_id, booking_date)
    )
    
    conn.execute(
        'UPDATE events SET available_seats = available_seats - 1 WHERE id = ?',
        (event_id,)
    )
    
    booking_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return ticket_id

def get_user_bookings(user_id):
    conn = get_db_connection()
    bookings = conn.execute('''
        SELECT b.*, e.title, e.date, e.location 
        FROM bookings b
        JOIN events e ON b.event_id = e.id
        WHERE b.user_id = ?
        ORDER BY b.booking_date DESC
    ''', (user_id,)).fetchall()
    conn.close()
    return bookings

def get_all_bookings():
    conn = get_db_connection()
    bookings = conn.execute('''
        SELECT b.*, e.title, u.name as user_name, u.email
        FROM bookings b
        JOIN events e ON b.event_id = e.id
        JOIN users u ON b.user_id = u.id
        ORDER BY b.booking_date DESC
    ''').fetchall()
    conn.close()
    return bookings

def approve_event(event_id):
    conn = get_db_connection()
    conn.execute('UPDATE events SET status = "approved" WHERE id = ?', (event_id,))
    conn.commit()
    conn.close()

def reject_event(event_id):
    conn = get_db_connection()
    conn.execute('UPDATE events SET status = "rejected" WHERE id = ?', (event_id,))
    conn.commit()
    conn.close()

def get_all_users():
    conn = get_db_connection()
    users = conn.execute('SELECT id, name, email, role FROM users ORDER BY id ASC').fetchall()
    conn.close()
    return users

def delete_user(user_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM bookings WHERE user_id = ?', (user_id,))
    conn.execute('DELETE FROM events WHERE organizer_id = ?', (user_id,))
    conn.execute('DELETE FROM users WHERE id = ?', (user_id,))
    conn.commit()
    conn.close()

def update_user_role(user_id, role):
    conn = get_db_connection()
    conn.execute('UPDATE users SET role = ? WHERE id = ?', (role, user_id))
    conn.commit()
    conn.close()
