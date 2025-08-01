#!/usr/bin/env python3
"""
Authentication blueprint for secure user management.
Includes login, logout, registration with security features.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.urls import url_parse
from datetime import datetime
import re

from .models import db, User, SecurityLog
from .security.input_validation import sanitize_input, validate_email, validate_password
from .security.rate_limiting import check_rate_limit

auth_bp = Blueprint('auth', __name__)

def get_client_ip():
    """Get client IP address from request."""
    if request.environ.get('HTTP_X_FORWARDED_FOR') is None:
        return request.environ['REMOTE_ADDR']
    else:
        return request.environ['HTTP_X_FORWARDED_FOR']

def is_safe_url(target):
    """Check if the target URL is safe for redirects."""
    ref_url = url_parse(request.host_url)
    test_url = url_parse(target)
    return test_url.scheme in ('http', 'https') and ref_url.netloc == test_url.netloc

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Secure login with rate limiting and account lockout protection."""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        # Rate limiting check
        client_ip = get_client_ip()
        if not check_rate_limit(f"login:{client_ip}", limit=5, window=300):  # 5 attempts per 5 minutes
            SecurityLog.log_event(
                'LOGIN_RATE_LIMIT_EXCEEDED',
                f'Rate limit exceeded for IP: {client_ip}',
                ip_address=client_ip,
                user_agent=request.headers.get('User-Agent'),
                severity='WARNING'
            )
            flash('Too many login attempts. Please try again later.', 'error')
            return render_template('login.html'), 429

        # Input validation and sanitization
        username = sanitize_input(request.form.get('username', '').strip())
        password = request.form.get('password', '')

        if not username or not password:
            flash('Username and password are required.', 'error')
            return render_template('login.html')

        # Find user
        user = User.query.filter_by(username=username).first()

        if user and user.is_account_locked():
            SecurityLog.log_event(
                'LOGIN_ATTEMPT_LOCKED_ACCOUNT',
                f'Login attempt on locked account: {username}',
                user_id=user.id,
                ip_address=client_ip,
                user_agent=request.headers.get('User-Agent'),
                severity='WARNING'
            )
            flash('Account is temporarily locked. Please try again later.', 'error')
            return render_template('login.html')

        if user and user.check_password(password) and user.is_active:
            # Successful login
            user.update_login_info(client_ip)
            login_user(user, remember=request.form.get('remember_me'))

            SecurityLog.log_event(
                'LOGIN_SUCCESS',
                f'Successful login for user: {username}',
                user_id=user.id,
                ip_address=client_ip,
                user_agent=request.headers.get('User-Agent'),
                severity='INFO'
            )

            current_app.logger.info(f"User {username} logged in successfully from {client_ip}")

            # Redirect to next page or dashboard
            next_page = request.args.get('next')
            if not next_page or not is_safe_url(next_page):
                next_page = url_for('dashboard')
            return redirect(next_page)
        else:
            # Failed login
            if user:
                user.increment_failed_login()
                user_id = user.id
            else:
                user_id = None

            SecurityLog.log_event(
                'LOGIN_FAILURE',
                f'Failed login attempt for username: {username}',
                user_id=user_id,
                ip_address=client_ip,
                user_agent=request.headers.get('User-Agent'),
                severity='WARNING'
            )

            current_app.logger.warning(f"Failed login attempt for {username} from {client_ip}")
            flash('Invalid username or password.', 'error')

    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    """Secure logout with session cleanup."""
    username = current_user.username
    user_id = current_user.id
    client_ip = get_client_ip()

    logout_user()

    SecurityLog.log_event(
        'LOGOUT',
        f'User logged out: {username}',
        user_id=user_id,
        ip_address=client_ip,
        user_agent=request.headers.get('User-Agent'),
        severity='INFO'
    )

    current_app.logger.info(f"User {username} logged out from {client_ip}")
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Secure user registration with input validation."""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        # Rate limiting for registration
        client_ip = get_client_ip()
        if not check_rate_limit(f"register:{client_ip}", limit=3, window=3600):  # 3 registrations per hour
            SecurityLog.log_event(
                'REGISTRATION_RATE_LIMIT_EXCEEDED',
                f'Registration rate limit exceeded for IP: {client_ip}',
                ip_address=client_ip,
                user_agent=request.headers.get('User-Agent'),
                severity='WARNING'
            )
            flash('Registration rate limit exceeded. Please try again later.', 'error')
            return render_template('register.html'), 429

        # Input validation
        username = sanitize_input(request.form.get('username', '').strip())
        email = sanitize_input(request.form.get('email', '').strip().lower())
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Validation checks
        errors = []

        if not username or len(username) < 3:
            errors.append('Username must be at least 3 characters long.')
        elif not re.match(r'^[a-zA-Z0-9_]+$', username):
            errors.append('Username can only contain letters, numbers, and underscores.')

        if not validate_email(email):
            errors.append('Please enter a valid email address.')

        if not validate_password(password):
            errors.append('Password must be at least 8 characters with uppercase, lowercase, number, and special character.')

        if password != confirm_password:
            errors.append('Passwords do not match.')

        # Check for existing users
        if User.query.filter_by(username=username).first():
            errors.append('Username already exists.')

        if User.query.filter_by(email=email).first():
            errors.append('Email already registered.')

        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('register.html')

        # Create new user
        try:
            user = User(username=username, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()

            SecurityLog.log_event(
                'USER_REGISTRATION',
                f'New user registered: {username}',
                user_id=user.id,
                ip_address=client_ip,
                user_agent=request.headers.get('User-Agent'),
                severity='INFO'
            )

            current_app.logger.info(f"New user registered: {username} from {client_ip}")
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('auth.login'))

        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Registration error: {str(e)}")
            flash('Registration failed. Please try again.', 'error')

    return render_template('register.html')

@auth_bp.route('/profile')
@login_required
def profile():
    """User profile page."""
    return render_template('profile.html', user=current_user)

@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Secure password change functionality."""
    if request.method == 'POST':
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Validate current password
        if not current_user.check_password(current_password):
            flash('Current password is incorrect.', 'error')
            return render_template('change_password.html')

        # Validate new password
        if not validate_password(new_password):
            flash('New password must be at least 8 characters with uppercase, lowercase, number, and special character.', 'error')
            return render_template('change_password.html')

        if new_password != confirm_password:
            flash('New passwords do not match.', 'error')
            return render_template('change_password.html')

        if new_password == current_password:
            flash('New password must be different from current password.', 'error')
            return render_template('change_password.html')

        # Update password
        try:
            current_user.set_password(new_password)
            db.session.commit()

            SecurityLog.log_event(
                'PASSWORD_CHANGE',
                f'Password changed for user: {current_user.username}',
                user_id=current_user.id,
                ip_address=get_client_ip(),
                user_agent=request.headers.get('User-Agent'),
                severity='INFO'
            )

            current_app.logger.info(f"Password changed for user {current_user.username}")
            flash('Password changed successfully!', 'success')
            return redirect(url_for('auth.profile'))

        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Password change error: {str(e)}")
            flash('Password change failed. Please try again.', 'error')

    return render_template('change_password.html')
