"""
Configuration and startup validation script
Checks that everything is set up correctly before running the app
"""

import os
import sys

def check_python_version():
    """Check Python version compatibility"""
    version = sys.version_info
    print(f"✓ Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("✗ ERROR: Python 3.7+ is required")
        return False
    return True

def check_required_files():
    """Check that all required files exist"""
    required_files = [
        'requirements.txt',
        'config.py',
        'run.py',
        'init_db.py',
        'app/__init__.py',
        'app/models.py',
        'app/encryption.py',
        'app/routes/__init__.py',
        'app/routes/auth.py',
        'app/routes/main.py',
        'app/routes/voting.py',
        'app/routes/activities.py',
        'app/routes/admin.py',
        'app/routes/qr_verify.py',
        'app/templates/base.html',
        'app/templates/home.html',
        'app/templates/auth/login.html',
        'data/employees.csv',
    ]
    
    missing = []
    for file in required_files:
        if not os.path.exists(file):
            missing.append(file)
    
    if missing:
        print(f"✗ Missing {len(missing)} files:")
        for file in missing:
            print(f"  - {file}")
        return False
    
    print(f"✓ All {len(required_files)} required files found")
    return True

def check_directories():
    """Check that all required directories exist"""
    required_dirs = [
        'app',
        'app/static',
        'app/static/css',
        'app/static/js',
        'app/static/images',
        'app/templates',
        'app/templates/auth',
        'app/templates/qr',
        'app/templates/admin',
        'app/routes',
        'data',
    ]
    
    missing = []
    for dir in required_dirs:
        if not os.path.isdir(dir):
            missing.append(dir)
    
    if missing:
        print(f"✗ Missing {len(missing)} directories:")
        for dir in missing:
            print(f"  - {dir}")
        return False
    
    print(f"✓ All {len(required_dirs)} required directories found")
    return True

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        'flask',
        'flask_sqlalchemy',
        'flask_login',
        'cryptography',
        'qrcode',
        'PIL',
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"✗ Missing {len(missing)} packages:")
        for pkg in missing:
            print(f"  - {pkg}")
        print("\nRun: pip install -r requirements.txt")
        return False
    
    print(f"✓ All {len(required_packages)} required packages installed")
    return True

def check_database():
    """Check if database exists and is accessible"""
    db_file = 'anniversary_app.db'
    
    if os.path.exists(db_file):
        size = os.path.getsize(db_file)
        print(f"✓ Database found: {db_file} ({size} bytes)")
        return True
    else:
        print(f"⚠ Database not found: {db_file}")
        print("  Run: python init_db.py")
        return False

def check_employees_csv():
    """Check employees CSV file"""
    csv_file = 'data/employees.csv'
    
    if not os.path.exists(csv_file):
        print(f"✗ {csv_file} not found")
        return False
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        if len(lines) < 2:
            print(f"⚠ {csv_file} has no employee data")
            return False
        
        print(f"✓ Employees CSV found: {len(lines)-1} employees")
        return True
    except Exception as e:
        print(f"✗ Error reading {csv_file}: {e}")
        return False

def check_permissions():
    """Check file permissions"""
    required_write_dirs = [
        'app/static',
        'app/static/images',
        'data',
    ]
    
    for dir in required_write_dirs:
        if not os.access(dir, os.W_OK):
            print(f"✗ No write permission for: {dir}")
            return False
    
    print(f"✓ Write permissions OK for all directories")
    return True

def check_config():
    """Check configuration file"""
    try:
        from config import Config
        
        # Check important settings
        checks = [
            ('SECRET_KEY', Config.SECRET_KEY),
            ('ENCRYPTION_KEY', Config.ENCRYPTION_KEY),
            ('ADMIN_CWS_ID', Config.ADMIN_CWS_ID),
            ('ADMIN_PIN', Config.ADMIN_PIN),
        ]
        
        for name, value in checks:
            if value:
                print(f"✓ {name} configured")
            else:
                print(f"✗ {name} not configured")
                return False
        
        return True
    except Exception as e:
        print(f"✗ Error loading config: {e}")
        return False

def print_summary(results):
    """Print test summary"""
    total = len(results)
    passed = sum(1 for r in results if r)
    
    print("\n" + "="*60)
    print(f"Configuration Check: {passed}/{total} passed")
    print("="*60)
    
    if passed == total:
        print("\n✓ All checks passed! You can start the application.")
        print("\nStart application with: python run.py")
        print("Then visit: http://localhost:5000")
    else:
        print(f"\n✗ {total - passed} check(s) failed. Please fix the issues above.")
    
    return passed == total

def main():
    print("="*60)
    print("Configuration & Dependency Check")
    print("="*60 + "\n")
    
    results = []
    
    print("1. Python Version")
    results.append(check_python_version())
    
    print("\n2. Required Files")
    results.append(check_required_files())
    
    print("\n3. Required Directories")
    results.append(check_directories())
    
    print("\n4. File Permissions")
    results.append(check_permissions())
    
    print("\n5. Configuration")
    results.append(check_config())
    
    print("\n6. Dependencies")
    results.append(check_dependencies())
    
    print("\n7. Employees CSV")
    results.append(check_employees_csv())
    
    print("\n8. Database")
    results.append(check_database())
    
    return print_summary(results)

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
