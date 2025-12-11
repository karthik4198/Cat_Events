from app import db
from flask_login import UserMixin
from datetime import datetime

class User(UserMixin, db.Model):
    """User model for authentication"""
    id = db.Column(db.Integer, primary_key=True)
    cws_id = db.Column(db.String(50), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), nullable=False)
    reporting_manager = db.Column(db.String(120), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    pin_hash = db.Column(db.String(255), nullable=True)  # Hashed PIN for signup users
    is_signup_user = db.Column(db.Boolean, default=False)  # True if user signed up (not from CSV)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    votes = db.relationship('Vote', backref='voter', lazy='dynamic', cascade='all, delete-orphan')
    food_log = db.relationship('FoodLog', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.cws_id}>'

class AgendaItem(db.Model):
    """Agenda items for the event"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    start_time = db.Column(db.String(50), nullable=False)
    end_time = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text)
    location = db.Column(db.String(200))
    order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<AgendaItem {self.title}>'

class Performance(db.Model):
    """Performance/act in the voting section"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    performer_names = db.Column(db.String(400), nullable=False)
    photo_filename = db.Column(db.String(200))
    is_visible = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    votes = db.relationship('Vote', backref='performance', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Performance {self.title}>'
    
    def get_rating_stats(self):
        """Calculate rating statistics for this performance"""
        from app.encryption import decrypt_data
        votes = self.votes.all()
        
        if not votes:
            return {
                'average': 0,
                'count': 0,
                'percentile': 0,
                'distribution': {}
            }
        
        ratings = []
        distribution = {i: 0 for i in range(1, 11)}
        
        for vote in votes:
            try:
                rating = int(decrypt_data(vote.encrypted_rating))
                ratings.append(rating)
                distribution[rating] += 1
            except:
                pass
        
        if not ratings:
            return {
                'average': 0,
                'count': len(votes),
                'percentile': 0,
                'distribution': distribution
            }
        
        average = sum(ratings) / len(ratings)
        
        return {
            'average': round(average, 2),
            'count': len(votes),
            'percentile': 0,  # Will be calculated in ranking
            'distribution': distribution
        }

class Vote(db.Model):
    """User votes on performances"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    performance_id = db.Column(db.Integer, db.ForeignKey('performance.id'), nullable=False)
    encrypted_rating = db.Column(db.String(500), nullable=False)  # Encrypted 1-10 rating
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Unique constraint: one vote per user per performance
    __table_args__ = (db.UniqueConstraint('user_id', 'performance_id', name='unique_user_performance_vote'),)
    
    def __repr__(self):
        return f'<Vote user={self.user_id} performance={self.performance_id}>'

class Activity(db.Model):
    """Things To Do - game booths and activities"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    photo_filename = db.Column(db.String(200))
    order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Activity {self.name}>'

class FoodLog(db.Model):
    """Track food verification via QR codes"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    verifier_id = db.Column(db.Integer, db.ForeignKey('verifier.id'), nullable=False)
    plate_count = db.Column(db.Integer, default=1)
    verified_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    verifier = db.relationship('Verifier', backref='food_logs')
    
    def __repr__(self):
        return f'<FoodLog user={self.user_id}>'

class Verifier(db.Model):
    """Verifier accounts for food QR scanning"""
    id = db.Column(db.Integer, primary_key=True)
    verifier_id = db.Column(db.String(50), unique=True, nullable=False)  # V001-V010
    pin = db.Column(db.String(4), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Verifier {self.verifier_id}>'

class BingoGame(db.Model):
    """Bingo game session managed by admin"""
    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    called_numbers = db.Column(db.Text, default='')  # Comma-separated numbers
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    admin = db.relationship('User', backref='bingo_games_admin')
    
    def __repr__(self):
        return f'<BingoGame {self.id}>'
    
    def get_called_numbers(self):
        """Get list of called numbers"""
        if not self.called_numbers:
            return []
        return [int(n) for n in self.called_numbers.split(',') if n.strip()]
    
    def add_number(self, number):
        """Add a called number"""
        called = self.get_called_numbers()
        if number not in called:
            called.append(number)
            self.called_numbers = ','.join(map(str, sorted(called)))
            db.session.commit()

class BingoCard(db.Model):
    """Individual bingo card for a user"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    game_id = db.Column(db.Integer, db.ForeignKey('bingo_game.id'), nullable=False)
    card_numbers = db.Column(db.Text, nullable=False)  # JSON string of 5x5 grid
    marked_numbers = db.Column(db.Text, default='')  # Comma-separated marked numbers
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='bingo_cards')
    game = db.relationship('BingoGame', backref='cards')
    
    def __repr__(self):
        return f'<BingoCard user={self.user_id} game={self.game_id}>'
