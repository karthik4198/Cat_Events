#!/usr/bin/env python
"""
Initialize bingo tables in the database
"""
from app import create_app, db
from app.models import BingoGame, BingoCard

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✓ Database tables created successfully")
        
        # Verify tables exist
        inspector = db.inspect(db.engine)
        tables = inspector.get_table_names()
        print(f"\nExisting tables: {', '.join(tables)}")
        
        if 'bingo_game' in tables:
            print("✓ BingoGame table created")
        if 'bingo_card' in tables:
            print("✓ BingoCard table created")
