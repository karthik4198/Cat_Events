"""
Initialize the application with sample data and placeholder images
Run this once to set up the database with initial content
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont
from app import create_app, db
from app.models import AgendaItem, Performance, Activity, Verifier

def create_placeholder_image(filename, text, width=400, height=300):
    """Create a placeholder image with text"""
    img = Image.new('RGB', (width, height), color=(100, 150, 200))
    draw = ImageDraw.Draw(img)
    
    # Simple text drawing (no font file, uses default)
    text_bbox = draw.textbbox((0, 0), text)
    text_width = text_bbox[2] - text_bbox[0]
    text_height = text_bbox[3] - text_bbox[1]
    
    x = (width - text_width) // 2
    y = (height - text_height) // 2
    
    draw.text((x, y), text, fill=(255, 255, 255))
    
    img_path = f'app/static/images/{filename}'
    img.save(img_path)
    print(f"Created: {img_path}")

def init_database():
    """Initialize database with sample data"""
    app = create_app('development')
    
    with app.app_context():
        # Create tables
        db.create_all()
        print("Database tables created")
        
        # Create placeholder images
        create_placeholder_image('default-performance.jpg', 'Performance Photo', 400, 300)
        create_placeholder_image('default-activity.jpg', 'Activity Photo', 400, 300)
        
        # Add sample agenda items
        if not AgendaItem.query.first():
            agenda_items = [
                AgendaItem(
                    title='Welcome & Opening Remarks',
                    start_time='09:00',
                    end_time='09:30',
                    location='Main Hall',
                    description='Welcome address from company leadership',
                    order=1
                ),
                AgendaItem(
                    title='Coffee & Networking',
                    start_time='09:30',
                    end_time='10:00',
                    location='Lobby',
                    description='Enjoy coffee and connect with colleagues',
                    order=2
                ),
                AgendaItem(
                    title='Performance Show',
                    start_time='10:00',
                    end_time='11:30',
                    location='Main Hall',
                    description='Enjoy amazing performances from our talented colleagues',
                    order=3
                ),
                AgendaItem(
                    title='Games & Activities',
                    start_time='11:30',
                    end_time='12:30',
                    location='Activity Rooms',
                    description='Play games and enjoy various activities',
                    order=4
                ),
                AgendaItem(
                    title='Lunch Buffet',
                    start_time='12:30',
                    end_time='13:30',
                    location='Dining Hall',
                    description='Enjoy a delicious catered lunch',
                    order=5
                ),
                AgendaItem(
                    title='Closing Ceremony & Awards',
                    start_time='13:30',
                    end_time='14:30',
                    location='Main Hall',
                    description='Closing remarks and recognition of achievements',
                    order=6
                ),
            ]
            
            for item in agenda_items:
                db.session.add(item)
            
            db.session.commit()
            print(f"Added {len(agenda_items)} agenda items")
        
        # Add sample performances
        if not Performance.query.first():
            performances = [
                Performance(
                    title='Musical Medley',
                    performer_names='The Company Singers',
                    photo_filename='default-performance.jpg',
                    is_visible=False
                ),
                Performance(
                    title='Comedy Hour',
                    performer_names='Marketing Team',
                    photo_filename='default-performance.jpg',
                    is_visible=False
                ),
                Performance(
                    title='Dance Performance',
                    performer_names='HR & Finance Crew',
                    photo_filename='default-performance.jpg',
                    is_visible=False
                ),
                Performance(
                    title='Talent Show Finale',
                    performer_names='Special Guests',
                    photo_filename='default-performance.jpg',
                    is_visible=False
                ),
            ]
            
            for perf in performances:
                db.session.add(perf)
            
            db.session.commit()
            print(f"Added {len(performances)} performances")
        
        # Add sample activities
        if not Activity.query.first():
            activities = [
                Activity(
                    name='Ring Toss Game',
                    location='Room 101',
                    description='Test your aim with our ring toss challenge!',
                    photo_filename='default-activity.jpg',
                    order=1
                ),
                Activity(
                    name='Trivia Challenge',
                    location='Room 102',
                    description='Answer questions about company history and win prizes!',
                    photo_filename='default-activity.jpg',
                    order=2
                ),
                Activity(
                    name='Photo Booth',
                    location='Lobby',
                    description='Take fun photos with props and get instant prints!',
                    photo_filename='default-activity.jpg',
                    order=3
                ),
                Activity(
                    name='Raffle Drawing',
                    location='Main Hall',
                    description='Enter for a chance to win amazing prizes!',
                    photo_filename='default-activity.jpg',
                    order=4
                ),
                Activity(
                    name='Cornhole Tournament',
                    location='Outdoor Area',
                    description='Compete in our cornhole tournament!',
                    photo_filename='default-activity.jpg',
                    order=5
                ),
            ]
            
            for act in activities:
                db.session.add(act)
            
            db.session.commit()
            print(f"Added {len(activities)} activities")
        
        # Add verifier accounts (already added in run.py, but ensure they exist)
        if not Verifier.query.first():
            for i in range(1, 11):
                verifier = Verifier(
                    verifier_id=f'V{i:03d}',
                    pin=f'{1000 + i}',
                    name=f'Food Verifier {i}'
                )
                db.session.add(verifier)
            
            db.session.commit()
            print("Added 10 verifier accounts")
        
        print("\n✓ Database initialization complete!")
        print("\nDefault Accounts:")
        print("Admin: ADMIN / 0000")
        print("Employees: EMP001-EMP030 (any 4-digit PIN)")
        print("Verifiers: V001-V010 (PINs: 1001-1010)")

if __name__ == '__main__':
    init_database()
