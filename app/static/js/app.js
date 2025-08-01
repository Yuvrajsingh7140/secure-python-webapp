// Custom JavaScript for Secure Python WebApp

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Auto-hide alerts after 5 seconds
    setTimeout(function() {
        var alerts = document.querySelectorAll('.alert');
        alerts.forEach(function(alert) {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);

    // Security monitoring - detect suspicious activity
    monitorSecurityEvents();

    // Initialize API status check
    if (document.querySelector('#api-status')) {
        checkAPIStatus();
    }
});

// Security event monitoring
function monitorSecurityEvents() {
    // Monitor for suspicious patterns
    let rapidClicks = 0;
    let lastClickTime = 0;

    document.addEventListener('click', function(e) {
        const currentTime = Date.now();

        if (currentTime - lastClickTime < 100) {
            rapidClicks++;
            if (rapidClicks > 10) {
                console.warn('Suspicious rapid clicking detected');
                // Could send alert to server
            }
        } else {
            rapidClicks = 0;
        }

        lastClickTime = currentTime;
    });

    // Monitor for form tampering
    document.addEventListener('submit', function(e) {
        const form = e.target;
        const hiddenInputs = form.querySelectorAll('input[type="hidden"]');

        hiddenInputs.forEach(function(input) {
            if (input.name === 'csrf_token' && !input.value) {
                console.error('CSRF token missing or tampered');
                e.preventDefault();
                alert('Security error: Form validation failed');
            }
        });
    });
}

// API status check
function checkAPIStatus() {
    fetch('/api/health', {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json',
        },
        credentials: 'same-origin'
    })
    .then(response => response.json())
    .then(data => {
        updateAPIStatus(data.status === 'healthy');
    })
    .catch(error => {
        console.error('API health check failed:', error);
        updateAPIStatus(false);
    });
}

function updateAPIStatus(isHealthy) {
    const statusElement = document.querySelector('#api-status');
    if (statusElement) {
        statusElement.className = isHealthy ? 'security-indicator secure' : 'security-indicator danger';
        statusElement.title = isHealthy ? 'API is healthy' : 'API is unavailable';
    }
}

// Secure form submission
function submitFormSecurely(formId, callback) {
    const form = document.getElementById(formId);
    if (!form) return;

    const formData = new FormData(form);
    const csrfToken = form.querySelector('input[name="csrf_token"]');

    if (!csrfToken || !csrfToken.value) {
        alert('Security error: CSRF token missing');
        return;
    }

    // Show loading state
    const submitButton = form.querySelector('button[type="submit"]');
    const originalText = submitButton.textContent;
    submitButton.disabled = true;
    submitButton.innerHTML = '<span class="spinner"></span> Processing...';

    fetch(form.action, {
        method: form.method,
        body: formData,
        credentials: 'same-origin'
    })
    .then(response => {
        if (response.ok) {
            return response.json();
        }
        throw new Error('Network response was not ok');
    })
    .then(data => {
        if (callback) callback(data);
    })
    .catch(error => {
        console.error('Form submission error:', error);
        alert('Form submission failed. Please try again.');
    })
    .finally(() => {
        // Restore button state
        submitButton.disabled = false;
        submitButton.textContent = originalText;
    });
}

// Password strength checker
function checkPasswordStrength(password) {
    let strength = 0;
    const requirements = {
        length: password.length >= 8,
        uppercase: /[A-Z]/.test(password),
        lowercase: /[a-z]/.test(password),
        numbers: /\d/.test(password),
        special: /[!@#$%^&*(),.?":{}|<>]/.test(password)
    };

    Object.values(requirements).forEach(req => {
        if (req) strength++;
    });

    return {
        score: strength,
        requirements: requirements,
        level: strength < 3 ? 'weak' : strength < 5 ? 'medium' : 'strong'
    };
}

// Input sanitization helper
function sanitizeInput(input) {
    const div = document.createElement('div');
    div.textContent = input;
    return div.innerHTML;
}

// Rate limiting helper
const rateLimiter = {
    requests: new Map(),

    isAllowed: function(key, limit = 5, windowMs = 60000) {
        const now = Date.now();
        const windowStart = now - windowMs;

        if (!this.requests.has(key)) {
            this.requests.set(key, []);
        }

        const requests = this.requests.get(key);

        // Remove old requests outside the window
        const validRequests = requests.filter(time => time > windowStart);
        this.requests.set(key, validRequests);

        if (validRequests.length >= limit) {
            return false;
        }

        validRequests.push(now);
        return true;
    }
};

// Export functions for global use
window.SecureApp = {
    submitFormSecurely: submitFormSecurely,
    checkPasswordStrength: checkPasswordStrength,
    sanitizeInput: sanitizeInput,
    rateLimiter: rateLimiter
};
