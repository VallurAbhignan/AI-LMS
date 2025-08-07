#!/bin/bash

# AI-Powered Learning Management System - Installation Script
# This script sets up the complete AI LMS environment

set -e

echo "🚀 AI-Powered Learning Management System - Installation Script"
echo "================================================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}$1${NC}"
}

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   print_error "This script should not be run as root"
   exit 1
fi

# Check prerequisites
print_header "Checking Prerequisites..."

# Check PHP
if command -v php &> /dev/null; then
    PHP_VERSION=$(php -r "echo PHP_VERSION;")
    print_status "PHP found: $PHP_VERSION"
    
    # Check PHP version
    if php -r "exit(version_compare(PHP_VERSION, '7.4.0', '<') ? 1 : 0);"; then
        print_status "PHP version is compatible (>= 7.4)"
    else
        print_error "PHP version must be 7.4 or higher"
        exit 1
    fi
else
    print_error "PHP is not installed. Please install PHP 7.4+"
    exit 1
fi

# Check MySQL
if command -v mysql &> /dev/null; then
    print_status "MySQL found"
else
    print_warning "MySQL not found. Please install MySQL 5.7+"
fi

# Check Python
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    print_status "Python found: $PYTHON_VERSION"
    
    # Check Python version
    if python3 -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)"; then
        print_status "Python version is compatible (>= 3.8)"
    else
        print_error "Python version must be 3.8 or higher"
        exit 1
    fi
else
    print_error "Python 3 is not installed. Please install Python 3.8+"
    exit 1
fi

# Check Node.js
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    print_status "Node.js found: $NODE_VERSION"
else
    print_warning "Node.js not found. Please install Node.js 14+"
fi

print_header "Setting up WordPress Environment..."

# Create WordPress directory structure
if [ ! -d "wordpress" ]; then
    print_status "Creating WordPress directory structure..."
    mkdir -p wordpress/wp-content/{plugins,themes,uploads}
    mkdir -p wordpress/wp-content/plugins/ai-lms-core/{includes,admin,public,assets/{css,js,images}}
    mkdir -p wordpress/wp-content/themes/ai-lms-theme
else
    print_status "WordPress directory already exists"
fi

# Create Python environment
print_header "Setting up Python Environment..."

if [ ! -d "python" ]; then
    print_status "Creating Python directory structure..."
    mkdir -p python/{ml_models,ai_services,api,data,models}
else
    print_status "Python directory already exists"
fi

# Install Python dependencies
print_header "Installing Python Dependencies..."

if [ -f "python/requirements.txt" ]; then
    print_status "Installing Python packages..."
    cd python
    python3 -m pip install --upgrade pip
    python3 -m pip install -r requirements.txt
    cd ..
    print_status "Python dependencies installed successfully"
else
    print_error "requirements.txt not found in python directory"
    exit 1
fi

# Create environment file
print_header "Creating Environment Configuration..."

if [ ! -f ".env" ]; then
    print_status "Creating .env file..."
    cat > .env << EOF
# AI LMS Environment Configuration

# Database Configuration
DB_NAME=ai_lms_db
DB_USER=root
DB_PASSWORD=
DB_HOST=localhost

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_API_URL=https://api.openai.com/v1

# ML Service Configuration
ML_SERVICE_URL=http://localhost:5000
ML_SERVICE_API_KEY=your_ml_service_key_here

# WordPress Configuration
WP_DEBUG=true
WP_MEMORY_LIMIT=256M

# Analytics Configuration
ANALYTICS_ENABLED=true
GAMIFICATION_ENABLED=true

# Security Keys (Generate these for production)
AUTH_KEY=put_your_unique_phrase_here
SECURE_AUTH_KEY=put_your_unique_phrase_here
LOGGED_IN_KEY=put_your_unique_phrase_here
NONCE_KEY=put_your_unique_phrase_here
AUTH_SALT=put_your_unique_phrase_here
SECURE_AUTH_SALT=put_your_unique_phrase_here
LOGGED_IN_SALT=put_your_unique_phrase_here
NONCE_SALT=put_your_unique_phrase_here
EOF
    print_status ".env file created successfully"
else
    print_status ".env file already exists"
fi

# Create database setup script
print_header "Creating Database Setup Script..."

cat > setup/database_setup.sql << EOF
-- AI LMS Database Setup Script

-- Create database if not exists
CREATE DATABASE IF NOT EXISTS ai_lms_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Use the database
USE ai_lms_db;

-- Create custom tables for AI LMS
-- (These will be created by the WordPress plugin activation)

-- Sample data for testing
INSERT INTO wp_ai_lms_courses (title, description, instructor_id, category, difficulty_level, duration_hours, price, status, created_at) VALUES
('Introduction to Machine Learning', 'Learn the fundamentals of ML with Python', 1, 'Technology', 'Beginner', 20, 99.99, 'published', NOW()),
('Advanced Data Science', 'Deep dive into data science techniques', 1, 'Technology', 'Advanced', 30, 149.99, 'published', NOW()),
('Web Development Bootcamp', 'Complete web development course', 2, 'Programming', 'Intermediate', 40, 199.99, 'published', NOW());

INSERT INTO wp_ai_lms_users (user_id, role, preferences, learning_goals, skill_level, created_at) VALUES
(1, 'student', '{"interests": ["technology", "programming"]}', 'Learn machine learning', 'beginner', NOW()),
(2, 'instructor', '{"expertise": ["data science", "AI"]}', 'Teach advanced concepts', 'expert', NOW());

INSERT INTO wp_ai_lms_achievements (user_id, achievement_type, title, description, points, earned_at) VALUES
(1, 'course_completion', 'First Course Completed', 'Completed your first course', 100, NOW()),
(1, 'streak', '7-Day Streak', 'Maintained learning streak for 7 days', 50, NOW());
EOF

print_status "Database setup script created"

# Create startup scripts
print_header "Creating Startup Scripts..."

# WordPress startup script
cat > setup/start_wordpress.sh << 'EOF'
#!/bin/bash
echo "🚀 Starting WordPress Server..."
cd wordpress
php -S localhost:8000
EOF

# Python ML service startup script
cat > setup/start_ml_service.sh << 'EOF'
#!/bin/bash
echo "🤖 Starting Python ML Service..."
cd python
python3 api/app.py
EOF

# Combined startup script
cat > setup/start_all.sh << 'EOF'
#!/bin/bash
echo "🚀 Starting AI LMS Services..."

# Start Python ML service in background
echo "🤖 Starting ML Service..."
cd python
python3 api/app.py &
ML_PID=$!
cd ..

# Wait a moment for ML service to start
sleep 3

# Start WordPress
echo "🌐 Starting WordPress..."
cd wordpress
php -S localhost:8000 &
WP_PID=$!
cd ..

echo "✅ Services started!"
echo "📊 ML Service: http://localhost:5000"
echo "🌐 WordPress: http://localhost:8000"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for interrupt
trap "echo '🛑 Stopping services...'; kill $ML_PID $WP_PID; exit" INT
wait
EOF

# Make scripts executable
chmod +x setup/start_wordpress.sh
chmod +x setup/start_ml_service.sh
chmod +x setup/start_all.sh

print_status "Startup scripts created and made executable"

# Create configuration checker
print_header "Creating Configuration Checker..."

cat > setup/check_config.py << 'EOF'
#!/usr/bin/env python3
"""
AI LMS Configuration Checker
Verifies all required configurations are in place
"""

import os
import sys
import json
import requests
from pathlib import Path

def check_file_exists(file_path, description):
    """Check if a file exists"""
    if Path(file_path).exists():
        print(f"✅ {description}: Found")
        return True
    else:
        print(f"❌ {description}: Missing")
        return False

def check_env_variables():
    """Check environment variables"""
    print("\n🔧 Checking Environment Variables...")
    
    required_vars = [
        'OPENAI_API_KEY',
        'DB_NAME',
        'DB_USER',
        'ML_SERVICE_URL'
    ]
    
    all_good = True
    for var in required_vars:
        if os.getenv(var):
            print(f"✅ {var}: Set")
        else:
            print(f"❌ {var}: Not set")
            all_good = False
    
    return all_good

def check_python_dependencies():
    """Check Python dependencies"""
    print("\n🐍 Checking Python Dependencies...")
    
    required_packages = [
        'flask', 'numpy', 'pandas', 'scikit-learn',
        'openai', 'requests', 'sqlalchemy'
    ]
    
    all_good = True
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}: Installed")
        except ImportError:
            print(f"❌ {package}: Not installed")
            all_good = False
    
    return all_good

def check_services():
    """Check if services are running"""
    print("\n🌐 Checking Services...")
    
    # Check ML service
    try:
        response = requests.get('http://localhost:5000/health', timeout=5)
        if response.status_code == 200:
            print("✅ ML Service: Running")
        else:
            print("❌ ML Service: Not responding correctly")
    except:
        print("❌ ML Service: Not running")
    
    # Check WordPress
    try:
        response = requests.get('http://localhost:8000', timeout=5)
        if response.status_code == 200:
            print("✅ WordPress: Running")
        else:
            print("❌ WordPress: Not responding correctly")
    except:
        print("❌ WordPress: Not running")

def main():
    """Main configuration check"""
    print("🔍 AI LMS Configuration Checker")
    print("=" * 40)
    
    # Check files
    print("\n📁 Checking Required Files...")
    files_to_check = [
        ('wordpress/wp-config.php', 'WordPress Configuration'),
        ('python/requirements.txt', 'Python Requirements'),
        ('python/api/app.py', 'ML Service App'),
        ('wp-content/plugins/ai-lms-core/ai-lms-core.php', 'Core Plugin'),
        ('.env', 'Environment File')
    ]
    
    all_files_good = True
    for file_path, description in files_to_check:
        if not check_file_exists(file_path, description):
            all_files_good = False
    
    # Check environment
    env_good = check_env_variables()
    
    # Check Python dependencies
    python_good = check_python_dependencies()
    
    # Check services
    check_services()
    
    # Summary
    print("\n" + "=" * 40)
    print("📊 Configuration Summary:")
    
    if all_files_good and env_good and python_good:
        print("✅ All configurations are correct!")
        print("🚀 You can start the services with: ./setup/start_all.sh")
    else:
        print("❌ Some configurations need attention")
        print("Please fix the issues above before starting the services")

if __name__ == "__main__":
    main()
EOF

chmod +x setup/check_config.py

print_status "Configuration checker created"

# Create documentation
print_header "Creating Documentation..."

cat > docs/INSTALLATION.md << 'EOF'
# AI LMS Installation Guide

## Quick Start

1. **Run the installation script:**
   ```bash
   chmod +x setup/install.sh
   ./setup/install.sh
   ```

2. **Configure your environment:**
   - Edit `.env` file with your API keys
   - Set up your database credentials

3. **Start the services:**
   ```bash
   ./setup/start_all.sh
   ```

4. **Access the system:**
   - WordPress: http://localhost:8000
   - ML Service: http://localhost:5000

## Manual Setup

### Prerequisites
- PHP 7.4+
- MySQL 5.7+
- Python 3.8+
- Node.js 14+
- OpenAI API Key

### Database Setup
```sql
CREATE DATABASE ai_lms_db;
```

### Python Setup
```bash
cd python
pip install -r requirements.txt
```

### WordPress Setup
1. Configure `wordpress/wp-config.php`
2. Activate the AI LMS plugin
3. Set up custom user roles

## Configuration

### Environment Variables
- `OPENAI_API_KEY`: Your OpenAI API key
- `DB_NAME`: Database name
- `DB_USER`: Database username
- `DB_PASSWORD`: Database password
- `ML_SERVICE_URL`: ML service URL

### API Endpoints

#### ML Service Endpoints
- `GET /health`: Service health check
- `POST /api/recommendations`: Get course recommendations
- `GET /api/analytics/user/<user_id>`: Get user analytics
- `POST /api/predictions/performance`: Performance predictions
- `POST /api/content/analyze`: Analyze content quality
- `POST /api/learning-path/generate`: Generate learning paths
- `POST /api/assessment/auto-grade`: Auto-grade assessments

#### WordPress Endpoints
- `POST /wp-admin/admin-ajax.php`: AJAX requests
- `GET /wp-json/ai-lms/v1/`: REST API endpoints

## Troubleshooting

### Common Issues

1. **ML Service not starting:**
   - Check Python dependencies: `pip install -r requirements.txt`
   - Verify port 5000 is available

2. **WordPress not loading:**
   - Check PHP version: `php --version`
   - Verify database connection

3. **OpenAI API errors:**
   - Verify API key in `.env` file
   - Check API quota and billing

### Debug Mode
Enable debug mode in `.env`:
```
WP_DEBUG=true
```

## Support

For issues and questions:
1. Check the logs in `wordpress/wp-content/debug.log`
2. Run the configuration checker: `python3 setup/check_config.py`
3. Review the documentation in `docs/`
EOF

print_status "Documentation created"

# Final setup
print_header "Final Setup Steps..."

print_status "Setting up sample data..."
if [ -f "setup/database_setup.sql" ]; then
    print_warning "Please run the database setup script manually:"
    echo "mysql -u root -p < setup/database_setup.sql"
fi

print_header "🎉 Installation Complete!"

echo ""
echo "📋 Next Steps:"
echo "1. Configure your .env file with your API keys"
echo "2. Set up your database: mysql -u root -p < setup/database_setup.sql"
echo "3. Run configuration check: python3 setup/check_config.py"
echo "4. Start the services: ./setup/start_all.sh"
echo ""
echo "📚 Documentation: docs/INSTALLATION.md"
echo "🔧 Configuration: .env"
echo ""
echo "🚀 Your AI-Powered Learning Management System is ready!"

# Make the script executable
chmod +x setup/install.sh

print_status "Installation script completed successfully!" 