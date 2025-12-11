"""Authentication routes"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug.security import check_password_hash, generate_password_hash
import csv
import os
from app import db, login_manager
from app.models import User

bp = Blueprint('auth', __name__, url_prefix='/auth')

def load_employees_from_csv(csv_path):
    """Load employee data from CSV file"""
    employees = {}
    
    if not os.path.exists(csv_path):
        return employees
    
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get('CWS_ID'):
                    employees[row['CWS_ID'].upper().strip()] = {
                        'email': row.get('Email', '').strip(),
                        'reporting_manager': row.get('Reporting_Manager', '').strip()
                    }
    except Exception as e:
        print(f"Error loading CSV: {e}")
    
    return employees

def validate_cws_id_and_pin(cws_id, pin):
    """Validate CWS ID and verify PIN (4 digits)"""
    from flask import current_app
    
    # Validate PIN format
    if not pin.isdigit() or len(pin) != 4:
        return False, None
    
    cws_id_upper = cws_id.upper().strip()
    
    # Check if user exists in database (signup user)
    user = User.query.filter_by(cws_id=cws_id_upper).first()
    if user and user.is_signup_user:
        # For signup users, verify PIN from database
        if user.pin_hash and check_password_hash(user.pin_hash, pin):
            return True, {
                'is_admin': False,
                'email': user.email,
                'reporting_manager': user.reporting_manager,
                'is_signup_user': True
            }
        else:
            return False, None
    
    # Special admin account
    admin_cws_id = current_app.config.get('ADMIN_CWS_ID', 'ADMIN')
    admin_pin = current_app.config.get('ADMIN_PIN', '0000')
    
    if cws_id_upper == admin_cws_id and pin == admin_pin:
        return True, {'is_admin': True, 'email': 'admin@event.com', 'reporting_manager': 'Event Admin'}
    
    # Load employees from CSV (existing users)
    csv_path = current_app.config.get('EMPLOYEES_CSV_PATH', 'data/employees.csv')
    employees = load_employees_from_csv(csv_path)
    
    if cws_id_upper not in employees:
        return False, None
    
    # For CSV users, PIN can be any 4 digits (backward compatibility)
    return True, {
        'is_admin': False,
        'email': employees[cws_id_upper]['email'],
        'reporting_manager': employees[cws_id_upper]['reporting_manager'],
        'is_signup_user': False
    }

@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for Flask-Login"""
    return User.query.get(int(user_id))

@bp.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    if request.method == 'POST':
        cws_id = request.form.get('cws_id', '').strip()
        pin = request.form.get('pin', '').strip()
        
        if not cws_id or not pin:
            flash('Please enter both CWS ID and PIN', 'error')
            return redirect(url_for('auth.login'))
        
        # Validate credentials
        is_valid, user_data = validate_cws_id_and_pin(cws_id, pin)
        
        if not is_valid:
            flash('Invalid CWS ID or PIN', 'error')
            return redirect(url_for('auth.login'))
        
        # Get or create user in database
        user = User.query.filter_by(cws_id=cws_id.upper()).first()
        
        if user is None:
            # Create new user from CSV (existing employees)
            user = User(
                cws_id=cws_id.upper(),
                email=user_data['email'],
                reporting_manager=user_data['reporting_manager'],
                is_admin=user_data.get('is_admin', False),
                is_signup_user=False,  # CSV user
                pin_hash=None  # CSV users don't have stored PINs
            )
            db.session.add(user)
            db.session.commit()
        else:
            # Update admin status in case it changed
            if user_data.get('is_admin'):
                user.is_admin = True
                db.session.commit()
        
        # Login user with remember-me option
        remember = request.form.get('remember', False)
        login_user(user, remember=bool(remember))
        
        flash(f'Welcome, {user.cws_id}!', 'success')
        
        next_page = request.args.get('next')
        if next_page and next_page.startswith('/'):
            return redirect(next_page)
        
        return redirect(url_for('main.home'))
    
    return render_template('auth/login.html')

@bp.route('/signup', methods=['GET', 'POST'])
def signup():
    """Signup page for new users"""
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    if request.method == 'POST':
        cws_id = request.form.get('cws_id', '').strip().upper()
        email = request.form.get('email', '').strip()
        reporting_manager = request.form.get('reporting_manager', '').strip()
        pin = request.form.get('pin', '').strip()
        confirm_pin = request.form.get('confirm_pin', '').strip()
        
        # Validate UserID format: 6 characters, starts with EMP, alphanumeric
        if not cws_id:
            flash('UserID is required', 'error')
            return redirect(url_for('auth.signup'))
        
        if len(cws_id) != 6:
            flash('UserID must be exactly 6 characters', 'error')
            return redirect(url_for('auth.signup'))
        
        if not cws_id.startswith('EMP'):
            flash('UserID must start with EMP', 'error')
            return redirect(url_for('auth.signup'))
        
        # Check if remaining 3 characters are alphanumeric
        remaining = cws_id[3:]
        if not remaining.isalnum():
            flash('UserID must be alphanumeric (last 3 characters)', 'error')
            return redirect(url_for('auth.signup'))
        
        # Validate email
        if not email or '@' not in email:
            flash('Valid email address is required', 'error')
            return redirect(url_for('auth.signup'))
        
        # Validate manager name
        if not reporting_manager:
            flash('Reporting Manager name is required', 'error')
            return redirect(url_for('auth.signup'))
        
        # Validate PIN
        if not pin.isdigit() or len(pin) != 4:
            flash('PIN must be exactly 4 digits', 'error')
            return redirect(url_for('auth.signup'))
        
        if pin != confirm_pin:
            flash('PINs do not match', 'error')
            return redirect(url_for('auth.signup'))
        
        # Check if UserID already exists
        existing_user = User.query.filter_by(cws_id=cws_id).first()
        if existing_user:
            flash('This UserID is already registered. Please login instead.', 'error')
            return redirect(url_for('auth.login'))
        
        # Check if UserID exists in CSV (existing users shouldn't signup)
        from flask import current_app
        csv_path = current_app.config.get('EMPLOYEES_CSV_PATH', 'data/employees.csv')
        employees = load_employees_from_csv(csv_path)
        if cws_id in employees:
            flash('This UserID already exists in the system. Please login instead.', 'error')
            return redirect(url_for('auth.login'))
        
        # Create new user
        try:
            user = User(
                cws_id=cws_id,
                email=email,
                reporting_manager=reporting_manager,
                pin_hash=generate_password_hash(pin),
                is_signup_user=True,
                is_admin=False
            )
            db.session.add(user)
            db.session.commit()
            
            flash('Account created successfully! Please login with your UserID and PIN.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating account: {str(e)}', 'error')
            return redirect(url_for('auth.signup'))
    
    return render_template('auth/signup.html')

@bp.route('/logout')
@login_required
def logout():
    """Logout user"""
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('auth.login'))
