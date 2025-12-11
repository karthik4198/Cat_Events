"""
Quick Start Guide for 20-Year Anniversary Event Application

This script provides setup and testing instructions.
"""

import os
import subprocess
import sys

def print_header(text):
    print("\n" + "="*60)
    print(text.center(60))
    print("="*60)

def print_section(text):
    print(f"\n→ {text}")

def run_command(cmd, description):
    print_section(description)
    print(f"  Command: {cmd}")
    result = subprocess.run(cmd, shell=True)
    return result.returncode == 0

def main():
    print_header("🎉 20-YEAR ANNIVERSARY EVENT APPLICATION")
    print_header("Quick Start Guide")
    
    print("\n📋 SETUP STEPS:")
    print("\n1. Install Python Dependencies")
    print("-" * 60)
    
    # Check Python version
    version = sys.version_info
    print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("⚠ Warning: Python 3.7+ recommended")
    
    # Install requirements
    print("\nInstalling dependencies from requirements.txt...")
    if run_command("pip install -r requirements.txt", "Installing packages"):
        print("✓ Dependencies installed successfully")
    else:
        print("✗ Failed to install dependencies")
        return False
    
    # Initialize database
    print("\n2. Initialize Database")
    print("-" * 60)
    print("Running database initialization...")
    if run_command(f"{sys.executable} init_db.py", "Setting up database and sample data"):
        print("✓ Database initialized")
    else:
        print("⚠ Database initialization might have failed")
    
    print("\n3. Application Ready!")
    print("-" * 60)
    print("\n✓ Setup complete! Ready to run the application.\n")
    
    print("\n📌 TO START THE APPLICATION:")
    print("-" * 60)
    print(f"  Command: python run.py")
    print(f"  Access: http://localhost:5000\n")
    
    print("\n🔐 DEFAULT CREDENTIALS:")
    print("-" * 60)
    print("  Admin Account:")
    print("    CWS ID: ADMIN")
    print("    PIN: 0000")
    print("\n  Employee Accounts:")
    print("    CWS IDs: EMP001 - EMP030")
    print("    PIN: Any 4-digit number (1234, 1111, etc.)")
    print("\n  Verifier Accounts (Food Service):")
    print("    IDs: V001 - V010")
    print("    PINs: 1001 - 1010 (respectively)\n")
    
    print("\n📁 PROJECT STRUCTURE:")
    print("-" * 60)
    print("  anniversary-app/")
    print("  ├── app/                 (Flask application)")
    print("  │   ├── routes/          (Route handlers)")
    print("  │   ├── static/          (CSS, JS, Images)")
    print("  │   ├── templates/       (HTML templates)")
    print("  │   ├── models.py        (Database models)")
    print("  │   ├── encryption.py    (Encryption utilities)")
    print("  │   └── __init__.py      (App factory)")
    print("  ├── data/                (Employee CSV data)")
    print("  ├── config.py            (Configuration)")
    print("  ├── run.py               (Entry point)")
    print("  ├── init_db.py           (Database setup)")
    print("  ├── requirements.txt     (Dependencies)")
    print("  └── README.md            (Full documentation)\n")
    
    print("\n🎯 FEATURES:")
    print("-" * 60)
    print("  ✓ Secure authentication with CWS ID & PIN")
    print("  ✓ Encrypted voting system (Fernet encryption)")
    print("  ✓ Polaroid-style performance cards")
    print("  ✓ QR code generation for food verification")
    print("  ✓ Admin dashboard with percentile rankings")
    print("  ✓ Full CRUD for agenda, performances, activities")
    print("  ✓ Beautiful 20-year anniversary theme")
    print("  ✓ Responsive design (mobile-friendly)\n")
    
    print("\n⚙️  CONFIGURATION:")
    print("-" * 60)
    print("  Default .env file provided (.env.example)")
    print("  Edit as needed for production:")
    print("    - SECRET_KEY (change to secure random value)")
    print("    - ENCRYPTION_KEY (32-character key)")
    print("    - DATABASE_URL (for different DB backends)")
    print("    - FLASK_ENV (development/production)\n")
    
    print("\n🚀 TESTING THE APPLICATION:")
    print("-" * 60)
    print("  1. Start the server: python run.py")
    print("  2. Login with ADMIN/0000")
    print("  3. Go to Admin Panel → Dashboard")
    print("  4. Add sample performances, activities, agenda")
    print("  5. Toggle performance visibility to enable voting")
    print("  6. Visit Voting page and rate performances")
    print("  7. Visit QR Code page to see your verification code")
    print("  8. Login as verifier (V001/1001) to test QR scanner\n")
    
    print("\n📚 DOCUMENTATION:")
    print("-" * 60)
    print("  See README.md for detailed documentation")
    print("  Includes API endpoints, database schema, and more\n")
    
    print("\n⚠️  SECURITY NOTES:")
    print("-" * 60)
    print("  • Change SECRET_KEY before production")
    print("  • Use HTTPS in production (set SESSION_COOKIE_SECURE=True)")
    print("  • Change ADMIN_PIN and ENCRYPTION_KEY")
    print("  • Keep .env file out of version control")
    print("  • Review config.py for security settings\n")
    
    print("="*60)
    print("\n✨ Setup complete! Enjoy the anniversary celebration! 🎉\n")
    
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
