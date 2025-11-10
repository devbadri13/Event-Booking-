# Online Event Booking and Management System

## Overview
A comprehensive web-based event booking and management system built with Flask, HTML, CSS, JavaScript, and SQLite. The platform allows users to browse and book events, organizers to create and manage events, and administrators to oversee the entire system.

## Recent Changes (November 10, 2025)
- Initial project setup with complete Flask backend
- Created SQLite database with Users, Events, and Bookings tables
- Implemented user authentication system with role-based access (User, Organizer, Admin)
- Built responsive frontend with HTML5, CSS3, and JavaScript
- Created event browsing, booking, and management features
- Implemented organizer dashboard for event CRUD operations
- Built admin panel for system oversight and approval workflows
- Added session management and security features

## Project Architecture

### Technology Stack
- **Backend**: Python Flask
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Database**: SQLite (local storage)
- **Authentication**: Flask sessions with password hashing (SHA-256)

### User Roles
1. **Guest**: Can browse approved events
2. **Registered User**: Can browse and book events
3. **Organizer**: Can create, edit, and manage their own events
4. **Admin**: Full system access including event approval and user management

### Database Schema
- **Users**: id, name, email, password, role
- **Events**: id, title, description, date, location, seats, available_seats, organizer_id, status, created_at
- **Bookings**: id, user_id, event_id, ticket_id, booking_date

### Key Features
- User registration and login with role selection
- Event browsing with responsive card layout
- Event details with booking functionality
- Seat availability validation
- Unique ticket ID generation (format: TKTEventIDUserIDRandom)
- User booking history
- Organizer dashboard with event creation, editing, and deletion
- Admin approval workflow for events (pending → approved/rejected)
- Admin panel for user and booking management
- Flash messages for user feedback
- Responsive design for mobile and desktop

### File Structure
```
├── app.py                          # Main Flask application
├── database.py                     # Database operations and helpers
├── event_booking.db               # SQLite database (auto-generated)
├── static/
│   ├── css/
│   │   └── style.css              # Responsive styling
│   └── js/
│       └── main.js                # Frontend interactivity
└── templates/
    ├── base.html                   # Base template with navbar and flash messages
    ├── index.html                  # Home page with event cards
    ├── login.html                  # Login page
    ├── register.html               # Registration page
    ├── event_detail.html           # Event details and booking
    ├── my_bookings.html           # User booking history
    ├── organizer_dashboard.html   # Organizer event management
    ├── create_event.html          # Event creation form
    ├── edit_event.html            # Event editing form
    └── admin_dashboard.html       # Admin panel
```

## Admin Credentials Configuration

The system uses a configurable admin bootstrap that balances educational usability with security best practices:

### Default Credentials (Development/Demo Mode)
- **Email**: admin@eventbooking.com
- **Password**: admin123
- A prominent warning is displayed in console logs during database initialization
- **FOR EDUCATIONAL/DEMO USE ONLY**

### Custom Admin Password
To override the default password, set the `ADMIN_PASSWORD` environment variable:
```bash
export ADMIN_PASSWORD=your_secure_password
```
When set, the system will use your custom password instead and display a confirmation message in the logs.

**Security Note**: The default 'admin123' password is intended ONLY for educational and demonstration purposes. For any shared deployment or production-like environment, always set a strong ADMIN_PASSWORD via environment variable. All passwords are securely hashed using PBKDF2 with salt via Werkzeug's password hashing utilities.

## Running the Application
The application runs on port 5000 and binds to 0.0.0.0 for accessibility.
Database is automatically initialized on first run with appropriate admin credentials based on environment configuration.
C:\Users\User\Downloads\WebStackDB\WebStackDB\app.py