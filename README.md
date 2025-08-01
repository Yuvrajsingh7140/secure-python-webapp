# 🔒 Secure Python Web Application

A production-ready Flask web application with comprehensive security features, DevOps integration, and modern deployment practices.

## ✨ Features

### 🛡️ Security Features
- **Authentication & Authorization**: Secure user authentication with password hashing and session management
- **Account Protection**: Account lockout mechanism to prevent brute force attacks
- **Rate Limiting**: DDoS protection with intelligent rate limiting for different endpoints
- **Input Validation**: Comprehensive input sanitization and validation to prevent XSS and injection attacks
- **CSRF Protection**: Cross-Site Request Forgery protection on all forms
- **Security Headers**: HTTP security headers including CSP, HSTS, and X-Frame-Options
- **Security Logging**: Comprehensive logging of security events and user activities

### 🚀 DevOps Features
- **Containerization**: Docker containers with multi-stage builds for optimal security and performance
- **Orchestration**: Production-ready Kubernetes deployments with health checks and auto-scaling
- **CI/CD Pipeline**: Automated testing, security scanning, and deployment with GitHub Actions
- **Monitoring**: Health check endpoints and application monitoring
- **Configuration Management**: Environment-based configuration with secrets management

### 🏗️ Architecture
- **Flask Framework**: Lightweight and secure web framework
- **PostgreSQL Database**: Robust relational database with connection pooling
- **Redis Caching**: High-performance caching and session storage
- **Gunicorn WSGI**: Production-grade WSGI server with worker processes
- **Nginx Reverse Proxy**: Load balancing and SSL termination

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Docker and Docker Compose
- Git

### 1. Clone the Repository
```bash
git clone https://github.com/yourorg/secure-python-webapp.git
cd secure-python-webapp
```

### 2. Environment Setup
```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your configurations
nano .env
```

### 3. Development Setup
```bash
# Install dependencies
make install-dev

# Run tests
make test

# Start development server
make dev
```

### 4. Docker Development
```bash
# Build and run with Docker Compose
make docker-run

# Access the application at http://localhost:5000
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file with the following variables:

```bash
# Flask Configuration
SECRET_KEY=your-secret-key-here
FLASK_ENV=development

# Database Configuration
DATABASE_URL=postgresql://user:password@localhost:5432/webapp_db

# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# Security Configuration
SESSION_TIMEOUT=3600
MAX_LOGIN_ATTEMPTS=5

# Email Configuration (Optional)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
```

## 🐳 Docker Deployment

### Build and Run
```bash
# Build Docker image
docker build -f deployment/docker/Dockerfile -t secure-python-webapp:latest .

# Run with Docker Compose
cd deployment/docker
docker-compose up -d
```

### Multi-stage Build
The Dockerfile uses multi-stage builds to:
- Minimize final image size
- Improve security by removing build tools
- Optimize for production deployment

## ☸️ Kubernetes Deployment

### Prerequisites
- Kubernetes cluster
- kubectl configured
- Docker registry access

### Deploy to Kubernetes
```bash
# Apply Kubernetes manifests
kubectl apply -f deployment/kubernetes/

# Check deployment status
kubectl rollout status deployment/secure-python-webapp

# Get service information
kubectl get services
```

### Update Secrets
```bash
# Update database URL secret
kubectl create secret generic webapp-secrets \
  --from-literal=database-url="postgresql://user:pass@host:5432/db" \
  --dry-run=client -o yaml | kubectl apply -f -
```

## 🔄 CI/CD Pipeline

The GitHub Actions pipeline includes:

### 1. Testing & Quality Assurance
- Unit tests with pytest
- Code coverage reporting
- Linting with flake8, black, and isort
- Type checking with mypy

### 2. Security Scanning
- Dependency vulnerability scanning with safety
- Code security analysis with bandit
- Container image scanning with Trivy

### 3. Build & Deploy
- Multi-platform Docker image building
- Automated deployment to staging/production
- Rollback capabilities

### Pipeline Configuration
The pipeline is configured in `.github/workflows/ci-cd.yml` and includes:
- Parallel testing across Python versions
- Security scans and vulnerability checks
- Automated deployment to Kubernetes
- Slack notifications for deployment status

## 🧪 Testing

### Run Tests
```bash
# Run all tests
make test

# Run with coverage
make test-coverage

# Run specific test file
pytest tests/test_auth.py -v
```

### Test Structure
```
tests/
├── __init__.py
├── test_app.py          # Application tests
├── test_auth.py         # Authentication tests
├── test_security.py     # Security feature tests
└── conftest.py          # Pytest configuration
```

## 🔍 Security Best Practices

### Implemented Security Measures
1. **Input Validation**: All user inputs are validated and sanitized
2. **SQL Injection Prevention**: Parameterized queries and ORM usage
3. **XSS Protection**: Output encoding and CSP headers
4. **CSRF Protection**: Token-based CSRF protection on all forms
5. **Authentication Security**: Secure password hashing and session management
6. **Rate Limiting**: API and form submission rate limiting
7. **Security Headers**: Comprehensive HTTP security headers
8. **Audit Logging**: Security event logging and monitoring

### Security Configuration
```python
# Content Security Policy
CSP = {
    'default-src': "'self'",
    'script-src': "'self' 'unsafe-inline'",
    'style-src': "'self' 'unsafe-inline'",
    'img-src': "'self' data: https:",
}

# Rate Limiting
RATE_LIMITS = {
    'login': '5 per 5 minutes',
    'register': '3 per hour',
    'api': '100 per hour'
}
```

## 📊 Monitoring & Logging

### Health Checks
- Application health endpoint: `/api/health`
- Database connectivity check
- Redis connectivity check
- Custom health metrics

### Logging
- Security event logging
- Application performance logging
- Error tracking and alerting
- Audit trail for user actions

### Monitoring Integration
- Prometheus metrics export
- Grafana dashboards
- Alert manager integration
- Log aggregation with ELK stack

## 🛠️ Development

### Project Structure
```
secure-python-webapp/
├── app/                    # Application code
│   ├── __init__.py
│   ├── main.py            # Flask application factory
│   ├── auth.py            # Authentication blueprint
│   ├── models.py          # Database models
│   ├── config.py          # Configuration settings
│   ├── security/          # Security modules
│   ├── static/            # Static files (CSS, JS)
│   └── templates/         # HTML templates
├── tests/                 # Test files
├── deployment/            # Deployment configurations
│   ├── docker/           # Docker files
│   └── kubernetes/       # Kubernetes manifests
├── .github/workflows/    # CI/CD pipeline
├── requirements.txt      # Production dependencies
├── requirements-dev.txt  # Development dependencies
└── Makefile             # Development commands
```

### Code Quality
- PEP 8 compliance with black formatter
- Import sorting with isort
- Linting with flake8
- Type hints with mypy
- Pre-commit hooks for code quality

### Development Commands
```bash
# Setup development environment
make setup-dev

# Format code
make format

# Run linting
make lint

# Security checks
make security-check

# Update dependencies
make update-deps
```

## 📈 Performance

### Optimization Features
- Database connection pooling
- Redis caching for sessions and data
- Static file optimization
- Gzip compression
- CDN-ready static assets

### Scaling Considerations
- Horizontal scaling with multiple workers
- Database read replicas support
- Redis clustering for high availability
- Load balancing with Nginx
- Kubernetes auto-scaling

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 style guidelines
- Write tests for new features
- Update documentation for changes
- Use conventional commit messages
- Ensure security best practices

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the security guidelines
- Contact the development team

## 🔄 Changelog

### v1.0.0 (2024-01-01)
- Initial release with core security features
- Docker and Kubernetes deployment support
- CI/CD pipeline with GitHub Actions
- Comprehensive test suite
- Production-ready configuration

---

**⚠️ Security Notice**: This application includes security features for demonstration purposes. Always review and adapt security measures for your specific production environment.
