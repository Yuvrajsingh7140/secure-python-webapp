#!/usr/bin/env python3
"""
Secure Python Web Application with DevOps Integration
A production-ready Flask application with comprehensive security features.
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_required, current_user
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_talisman import Talisman
from flask_wtf.csrf import CSRFProtect
import os
import logging
from datetime import datetime
import secrets

from .config import Config
from .auth import auth_bp
from .models import db, User
from .security.logging_security import setup_security_logging
from .security.rate_limiting import setup_rate_limiting
from .security.csrf_protection import setup_csrf_protection
from .security.input_validation import sanitize_input

def create_app(config_class=Config):
    """Application factory pattern for creating Flask app instances."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)

    # Security configurations
    csrf = CSRFProtect(app)

    # Content Security Policy and HTTPS enforcement
    Talisman(app, 
             force_https=True,
             strict_transport_security=True,
             content_security_policy={
                'default-src': "'self'",
                'script-src': "'self' 'unsafe-inline'",
                'style-src': "'self' 'unsafe-inline'",
                'img-src': "'self' data: https:",
             })

    # Rate Limiting
    limiter = Limiter(
        app,
        key_func=get_remote_address,
        default_limits=["1000 per day", "100 per hour"]
    )

    # Login Manager
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Security logging
    setup_security_logging(app)

    # Register blueprints
    from .auth import auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    # Main routes
    @app.route('/')
    def index():
        """Home page with security headers and CSRF protection."""
        return render_template('index.html')

    @app.route('/dashboard')
    @login_required
    @limiter.limit("10 per minute")
    def dashboard():
        """Protected dashboard route with rate limiting."""
        app.logger.info(f"User {current_user.username} accessed dashboard")
        return render_template('dashboard.html', user=current_user)

    @app.route('/api/health')
    @limiter.limit("5 per minute")
    def health_check():
        """Health check endpoint for monitoring."""
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'version': app.config.get('VERSION', '1.0.0')
        })

    @app.route('/api/secure-data')
    @login_required
    @limiter.limit("20 per minute")
    def secure_data():
        """Secure API endpoint with authentication and rate limiting."""
        try:
            # Simulate secure data processing
            data = {
                'user_id': current_user.id,
                'timestamp': datetime.utcnow().isoformat(),
                'secure_value': secrets.token_hex(16)
            }
            app.logger.info(f"Secure data accessed by user {current_user.id}")
            return jsonify(data)
        except Exception as e:
            app.logger.error(f"Error in secure_data endpoint: {str(e)}")
            return jsonify({'error': 'Internal server error'}), 500

    @app.errorhandler(404)
    def not_found(error):
        return render_template('error.html', error_code=404, 
                             error_message="Page not found"), 404

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f"Internal server error: {str(error)}")
        return render_template('error.html', error_code=500, 
                             error_message="Internal server error"), 500

    @app.errorhandler(429)
    def rate_limit_exceeded(error):
        return jsonify({'error': 'Rate limit exceeded. Please try again later.'}), 429

    # Create database tables
    with app.app_context():
        db.create_all()

        # Create admin user if it doesn't exist
        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            admin_user = User(
                username='admin',
                email='admin@example.com'
            )
            admin_user.set_password('admin123')  # Change in production!
            db.session.add(admin_user)
            db.session.commit()
            app.logger.info("Created default admin user")

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=False, host='0.0.0.0', port=5000)
