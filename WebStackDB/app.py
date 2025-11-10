from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import datetime
import database as db
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')
app.config['DB_INITIALIZED'] = False

@app.before_request
def initialize_database():
    if not app.config['DB_INITIALIZED']:
        db.init_db()
        app.config['DB_INITIALIZED'] = True

@app.route('/')
def index():
    events = db.get_approved_events()
    return render_template('index.html', events=events)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form.get('role', 'user')
        
        user_id = db.create_user(name, email, password, role)
        if user_id:
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Email already exists. Please use a different email.', 'error')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = db.verify_user(email, password)
        if user:
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_role'] = user['role']
            flash(f'Welcome back, {user["name"]}!', 'success')
            
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user['role'] == 'organizer':
                return redirect(url_for('organizer_dashboard'))
            else:
                return redirect(url_for('index'))
        else:
            flash('Invalid email or password.', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('index'))

@app.route('/event/<int:event_id>')
def event_detail(event_id):
    event = db.get_event_by_id(event_id)
    if not event:
        flash('Event not found.', 'error')
        return redirect(url_for('index'))
    return render_template('event_detail.html', event=event)

@app.route('/book/<int:event_id>', methods=['POST'])
def book_event(event_id):
    if 'user_id' not in session:
        flash('Please login to book an event.', 'error')
        return redirect(url_for('login'))
    
    event = db.get_event_by_id(event_id)
    if not event:
        flash('Event not found.', 'error')
        return redirect(url_for('index'))
    
    if event['available_seats'] <= 0:
        flash('Sorry, this event is fully booked.', 'error')
        return redirect(url_for('event_detail', event_id=event_id))
    
    ticket_id = db.create_booking(session['user_id'], event_id)
    if ticket_id:
        flash(f'Booking confirmed! Your ticket ID is: {ticket_id}', 'success')
        return redirect(url_for('my_bookings'))
    else:
        flash('Booking failed. Please try again.', 'error')
        return redirect(url_for('event_detail', event_id=event_id))

@app.route('/my-bookings')
def my_bookings():
    if 'user_id' not in session:
        flash('Please login to view your bookings.', 'error')
        return redirect(url_for('login'))
    
    bookings = db.get_user_bookings(session['user_id'])
    return render_template('my_bookings.html', bookings=bookings)

@app.route('/organizer/dashboard')
def organizer_dashboard():
    if 'user_id' not in session or session.get('user_role') not in ['organizer', 'admin']:
        flash('Access denied. Organizer privileges required.', 'error')
        return redirect(url_for('login'))
    
    events = db.get_events_by_organizer(session['user_id'])
    return render_template('organizer_dashboard.html', events=events)

@app.route('/organizer/create-event', methods=['GET', 'POST'])
def create_event():
    if 'user_id' not in session or session.get('user_role') not in ['organizer', 'admin']:
        flash('Access denied. Organizer privileges required.', 'error')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        date = request.form['date']
        location = request.form['location']
        seats = int(request.form['seats'])
        
        event_id = db.create_event(title, description, date, location, seats, session['user_id'])
        flash('Event created successfully! Waiting for admin approval.', 'success')
        return redirect(url_for('organizer_dashboard'))
    
    return render_template('create_event.html')

@app.route('/organizer/edit-event/<int:event_id>', methods=['GET', 'POST'])
def edit_event(event_id):
    if 'user_id' not in session or session.get('user_role') not in ['organizer', 'admin']:
        flash('Access denied. Organizer privileges required.', 'error')
        return redirect(url_for('login'))
    
    event = db.get_event_by_id(event_id)
    if not event:
        flash('Event not found.', 'error')
        return redirect(url_for('organizer_dashboard'))
    
    if event['organizer_id'] != session['user_id'] and session.get('user_role') != 'admin':
        flash('You can only edit your own events.', 'error')
        return redirect(url_for('organizer_dashboard'))
    
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        date = request.form['date']
        location = request.form['location']
        seats = int(request.form['seats'])
        
        db.update_event(event_id, title, description, date, location, seats)
        flash('Event updated successfully!', 'success')
        return redirect(url_for('organizer_dashboard'))
    
    return render_template('edit_event.html', event=event)

@app.route('/organizer/delete-event/<int:event_id>', methods=['POST'])
def delete_event(event_id):
    if 'user_id' not in session or session.get('user_role') not in ['organizer', 'admin']:
        flash('Access denied. Organizer privileges required.', 'error')
        return redirect(url_for('login'))
    
    event = db.get_event_by_id(event_id)
    if not event:
        flash('Event not found.', 'error')
        return redirect(url_for('organizer_dashboard'))
    
    if event['organizer_id'] != session['user_id'] and session.get('user_role') != 'admin':
        flash('You can only delete your own events.', 'error')
        return redirect(url_for('organizer_dashboard'))
    
    db.delete_event(event_id)
    flash('Event deleted successfully!', 'success')
    return redirect(url_for('organizer_dashboard'))

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'user_id' not in session or session.get('user_role') != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('login'))
    
    events = db.get_all_events()
    bookings = db.get_all_bookings()
    users = db.get_all_users()
    return render_template('admin_dashboard.html', events=events, bookings=bookings, users=users)

@app.route('/admin/approve-event/<int:event_id>', methods=['POST'])
def approve_event(event_id):
    if 'user_id' not in session or session.get('user_role') != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('login'))
    
    db.approve_event(event_id)
    flash('Event approved successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/reject-event/<int:event_id>', methods=['POST'])
def reject_event(event_id):
    if 'user_id' not in session or session.get('user_role') != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('login'))
    
    db.reject_event(event_id)
    flash('Event rejected successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete-user/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    if 'user_id' not in session or session.get('user_role') != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('login'))
    
    if user_id == session['user_id']:
        flash('You cannot delete your own account.', 'error')
        return redirect(url_for('admin_dashboard'))
    
    db.delete_user(user_id)
    flash('User deleted successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/update-role/<int:user_id>', methods=['POST'])
def update_user_role(user_id):
    if 'user_id' not in session or session.get('user_role') != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('login'))
    
    new_role = request.form['role']
    db.update_user_role(user_id, new_role)
    flash('User role updated successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.context_processor
def utility_processor():
    return dict(now=datetime.now())

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
