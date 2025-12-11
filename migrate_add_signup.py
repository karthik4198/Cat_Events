"""Migration script to add signup fields to User model"""
from app import create_app, db
from app.models import User
import sqlite3

def migrate_database():
    """Add pin_hash and is_signup_user columns to User table if they don't exist"""
    app = create_app('development')
    
    with app.app_context():
        # Get database path
        db_path = app.config.get('SQLALCHEMY_DATABASE_URI', '').replace('sqlite:///', '')
        if not db_path:
            db_path = 'instance/anniversary_app.db'
        
        try:
            # Check if columns exist
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get table name (SQLAlchemy uses lowercase)
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%user%'")
            table_name = cursor.fetchone()
            if not table_name:
                print("⚠️  User table not found. Creating tables...")
                db.create_all()
                print("✓ Tables created")
                conn.close()
                return True
            
            table_name = table_name[0]
            print(f"Found table: {table_name}")
            
            # Get table info
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = [row[1] for row in cursor.fetchall()]
            
            # Add pin_hash if it doesn't exist
            if 'pin_hash' not in columns:
                print("Adding pin_hash column...")
                cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN pin_hash VARCHAR(255)")
                print("✓ pin_hash column added")
            else:
                print("✓ pin_hash column already exists")
            
            # Add is_signup_user if it doesn't exist
            if 'is_signup_user' not in columns:
                print("Adding is_signup_user column...")
                cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN is_signup_user BOOLEAN DEFAULT 0")
                print("✓ is_signup_user column added")
            else:
                print("✓ is_signup_user column already exists")
            
            conn.commit()
            conn.close()
            
            print("\n✓ Database migration completed successfully!")
            print("  New signup functionality is now available.")
            
        except Exception as e:
            print(f"❌ Migration error: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    return True

if __name__ == '__main__':
    print("=" * 60)
    print("Database Migration: Adding Signup Support")
    print("=" * 60)
    print()
    migrate_database()

