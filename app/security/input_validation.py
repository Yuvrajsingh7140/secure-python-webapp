#!/usr/bin/env python3
"""
Input validation and sanitization module for security.
Provides functions to validate and sanitize user inputs.
"""

import re
import html
import bleach
from email_validator import validate_email as email_validate, EmailNotValidError
from urllib.parse import urlparse

def sanitize_input(input_string):
    """
    Sanitize input string to prevent XSS and injection attacks.

    Args:
        input_string (str): The input string to sanitize

    Returns:
        str: Sanitized string
    """
    if not input_string:
        return ""

    # HTML escape
    sanitized = html.escape(str(input_string).strip())

    # Remove potentially dangerous characters
    sanitized = re.sub(r'[<>"\'\']', '', sanitized)

    return sanitized

def sanitize_html_content(html_content, allowed_tags=None):
    """
    Sanitize HTML content using bleach library.

    Args:
        html_content (str): HTML content to sanitize
        allowed_tags (list): List of allowed HTML tags

    Returns:
        str: Sanitized HTML content
    """
    if allowed_tags is None:
        allowed_tags = ['p', 'br', 'strong', 'em', 'u', 'ol', 'ul', 'li']

    allowed_attributes = {
        '*': ['class'],
        'a': ['href', 'title'],
        'img': ['src', 'alt', 'width', 'height'],
    }

    return bleach.clean(
        html_content,
        tags=allowed_tags,
        attributes=allowed_attributes,
        strip=True
    )

def validate_email(email):
    """
    Validate email address format.

    Args:
        email (str): Email address to validate

    Returns:
        bool: True if email is valid, False otherwise
    """
    if not email:
        return False

    try:
        # Use email-validator library for comprehensive validation
        valid = email_validate(email)
        return True
    except EmailNotValidError:
        return False

def validate_password(password):
    """
    Validate password strength.

    Args:
        password (str): Password to validate

    Returns:
        bool: True if password meets criteria, False otherwise
    """
    if not password or len(password) < 8:
        return False

    # Check for at least one uppercase letter
    if not re.search(r'[A-Z]', password):
        return False

    # Check for at least one lowercase letter
    if not re.search(r'[a-z]', password):
        return False

    # Check for at least one digit
    if not re.search(r'\d', password):
        return False

    # Check for at least one special character
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False

    return True

def validate_username(username):
    """
    Validate username format.

    Args:
        username (str): Username to validate

    Returns:
        bool: True if username is valid, False otherwise
    """
    if not username:
        return False

    # Username should be 3-30 characters, alphanumeric and underscores only
    if not re.match(r'^[a-zA-Z0-9_]{3,30}$', username):
        return False

    # Should not start or end with underscore
    if username.startswith('_') or username.endswith('_'):
        return False

    return True

def validate_url(url):
    """
    Validate URL format and safety.

    Args:
        url (str): URL to validate

    Returns:
        bool: True if URL is valid and safe, False otherwise
    """
    if not url:
        return False

    try:
        parsed = urlparse(url)

        # Check for valid scheme
        if parsed.scheme not in ['http', 'https']:
            return False

        # Check for valid netloc
        if not parsed.netloc:
            return False

        # Block dangerous protocols
        dangerous_protocols = ['javascript', 'data', 'vbscript', 'file']
        if any(proto in url.lower() for proto in dangerous_protocols):
            return False

        return True
    except Exception:
        return False

def validate_file_upload(file, allowed_extensions=None, max_size_mb=10):
    """
    Validate file upload for security.

    Args:
        file: File object from request
        allowed_extensions (set): Set of allowed file extensions
        max_size_mb (int): Maximum file size in MB

    Returns:
        tuple: (is_valid, error_message)
    """
    if allowed_extensions is None:
        allowed_extensions = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx'}

    if not file or not file.filename:
        return False, "No file selected"

    # Check file extension
    if '.' not in file.filename:
        return False, "File must have an extension"

    extension = file.filename.rsplit('.', 1)[1].lower()
    if extension not in allowed_extensions:
        return False, f"File type not allowed. Allowed types: {', '.join(allowed_extensions)}"

    # Check file size
    file.seek(0, 2)  # Seek to end
    file_size = file.tell()
    file.seek(0)  # Reset to beginning

    max_size_bytes = max_size_mb * 1024 * 1024
    if file_size > max_size_bytes:
        return False, f"File too large. Maximum size: {max_size_mb}MB"

    # Check for dangerous file names
    dangerous_names = ['..', '/', '\\', 'con', 'prn', 'aux', 'nul']
    filename_lower = file.filename.lower()
    if any(name in filename_lower for name in dangerous_names):
        return False, "Invalid filename"

    return True, "File is valid"

def validate_json_input(json_data, required_fields=None):
    """
    Validate JSON input data.

    Args:
        json_data (dict): JSON data to validate
        required_fields (list): List of required field names

    Returns:
        tuple: (is_valid, error_message)
    """
    if not isinstance(json_data, dict):
        return False, "Invalid JSON format"

    if required_fields:
        missing_fields = [field for field in required_fields if field not in json_data]
        if missing_fields:
            return False, f"Missing required fields: {', '.join(missing_fields)}"

    # Check for potentially dangerous keys
    dangerous_keys = ['__proto__', 'constructor', 'prototype']
    for key in json_data.keys():
        if any(dangerous in str(key).lower() for dangerous in dangerous_keys):
            return False, f"Invalid field name: {key}"

    return True, "JSON is valid"

def sanitize_sql_input(input_string):
    """
    Basic SQL injection prevention (use parameterized queries instead).

    Args:
        input_string (str): Input string to sanitize

    Returns:
        str: Sanitized string
    """
    if not input_string:
        return ""

    # Remove common SQL injection patterns
    dangerous_patterns = [
        r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)\b)",
        r"(--|#|/\*|\*/)",
        r"(\b(OR|AND)\b.*=.*)",
        r"[';]"
    ]

    sanitized = str(input_string)
    for pattern in dangerous_patterns:
        sanitized = re.sub(pattern, "", sanitized, flags=re.IGNORECASE)

    return sanitized.strip()
