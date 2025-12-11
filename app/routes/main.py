"""Main routes - home page and agenda"""
from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from app.models import AgendaItem, Performance, BingoGame, BingoCard, User
from app import db
import json
import random

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    """Redirect to home or login"""
    if current_user.is_authenticated:
        return render_template('home.html')
    else:
        from flask import redirect, url_for
        return redirect(url_for('auth.login'))

@bp.route('/home')
@login_required
def home():
    """Home page with agenda"""
    agenda_items = AgendaItem.query.order_by(AgendaItem.order).all()
    return render_template('home.html', agenda_items=agenda_items)

@bp.route('/bingo')
@login_required
def bingo():
    """Bingo game page"""
    # Get current active game
    game = BingoGame.query.filter_by(is_active=True).first()
    
    if current_user.is_admin:
        # Admin sees control panel
        return render_template('bingo.html', game=game, is_admin=True)
    else:
        # Regular user sees player interface
        if not game:
            return render_template('bingo.html', game=None, is_admin=False)
        
        # Check if user has a card for this game
        card = BingoCard.query.filter_by(user_id=current_user.id, game_id=game.id).first()
        
        if not card:
            # Generate new card for user
            card = generate_bingo_card(current_user.id, game.id)
        
        return render_template('bingo.html', game=game, card=card, is_admin=False)

def generate_bingo_card(user_id, game_id):
    """Generate a random 5x5 bingo card"""
    # Generate random numbers for 5x5 grid
    numbers = random.sample(range(1, 76), 25)
    card_numbers = json.dumps([numbers[i*5:(i+1)*5] for i in range(5)])
    
    card = BingoCard(
        user_id=user_id,
        game_id=game_id,
        card_numbers=card_numbers
    )
    db.session.add(card)
    db.session.commit()
    return card


@bp.route('/api/agenda', methods=['GET'])
@login_required
def get_agenda():
    """API endpoint to get agenda items"""
    agenda_items = AgendaItem.query.order_by(AgendaItem.order).all()
    return jsonify([{
        'id': item.id,
        'title': item.title,
        'start_time': item.start_time,
        'end_time': item.end_time,
        'description': item.description,
        'location': item.location
    } for item in agenda_items])

# ===== BINGO API ENDPOINTS =====

@bp.route('/api/bingo/start', methods=['POST'])
@login_required
def start_bingo():
    """Admin starts a new bingo game"""
    if not current_user.is_admin:
        return jsonify({'error': 'Only admins can start bingo'}), 403
    
    # End previous active game
    BingoGame.query.filter_by(is_active=True).update({'is_active': False})
    
    # Create new game
    game = BingoGame(admin_id=current_user.id)
    db.session.add(game)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'game_id': game.id,
        'message': 'Bingo game started!'
    })

@bp.route('/api/bingo/stop', methods=['POST'])
@login_required
def stop_bingo():
    """Admin stops the current bingo game"""
    if not current_user.is_admin:
        return jsonify({'error': 'Only admins can stop bingo'}), 403
    
    game = BingoGame.query.filter_by(is_active=True).first()
    if game:
        game.is_active = False
        db.session.commit()
    
    return jsonify({'success': True, 'message': 'Bingo game stopped!'})

@bp.route('/api/bingo/call-number', methods=['POST'])
@login_required
def call_number():
    """Admin calls a new number"""
    if not current_user.is_admin:
        return jsonify({'error': 'Only admins can call numbers'}), 403
    
    data = request.get_json()
    number = data.get('number')
    
    if not number or not (1 <= int(number) <= 75):
        return jsonify({'error': 'Invalid number'}), 400
    
    game = BingoGame.query.filter_by(is_active=True).first()
    if not game:
        return jsonify({'error': 'No active game'}), 400
    
    game.add_number(int(number))
    
    return jsonify({
        'success': True,
        'called_numbers': game.get_called_numbers(),
        'message': f'Number {number} called!'
    })

@bp.route('/api/bingo/game-status', methods=['GET'])
@login_required
def game_status():
    """Get current game status"""
    game = BingoGame.query.filter_by(is_active=True).first()
    
    if not game:
        return jsonify({
            'active': False,
            'called_numbers': [],
            'active_players': [],
            'total_players': 0
        })
    
    # Get active players (users with cards in this game)
    active_cards = BingoCard.query.filter_by(game_id=game.id).all()
    active_players = []
    for card in active_cards:
        user = User.query.get(card.user_id)
        if user:
            active_players.append({
                'cws_id': user.cws_id,
                'user_id': user.id
            })
    
    # Get user's card if exists
    card_data = None
    if not current_user.is_admin:
        card = BingoCard.query.filter_by(user_id=current_user.id, game_id=game.id).first()
        if card:
            card_data = {
                'id': card.id,
                'numbers': json.loads(card.card_numbers),
                'marked': card.marked_numbers.split(',') if card.marked_numbers else []
            }
    
    return jsonify({
        'active': True,
        'game_id': game.id,
        'called_numbers': game.get_called_numbers(),
        'card': card_data,
        'active_players': active_players,
        'total_players': len(active_players)
    })

@bp.route('/api/bingo/mark-number', methods=['POST'])
@login_required
def mark_number():
    """User marks a number on their card"""
    if current_user.is_admin:
        return jsonify({'error': 'Admins cannot play'}), 403
    
    data = request.get_json()
    number = data.get('number')
    
    game = BingoGame.query.filter_by(is_active=True).first()
    if not game:
        return jsonify({'error': 'No active game'}), 400
    
    card = BingoCard.query.filter_by(user_id=current_user.id, game_id=game.id).first()
    if not card:
        return jsonify({'error': 'No card found'}), 400
    
    # Check if number was called by admin
    called_numbers = game.get_called_numbers()
    if int(number) not in called_numbers:
        return jsonify({'error': 'This number has not been called yet'}), 400
    
    # Mark the number
    marked = card.marked_numbers.split(',') if card.marked_numbers else []
    if str(number) not in marked:
        marked.append(str(number))
        card.marked_numbers = ','.join(marked)
        db.session.commit()
    
    return jsonify({'success': True, 'marked': marked})

@bp.route('/api/bingo/clear-card', methods=['POST'])
@login_required
def clear_card():
    """User clears their card"""
    if current_user.is_admin:
        return jsonify({'error': 'Admins cannot play'}), 403
    
    game = BingoGame.query.filter_by(is_active=True).first()
    if not game:
        return jsonify({'error': 'No active game'}), 400
    
    card = BingoCard.query.filter_by(user_id=current_user.id, game_id=game.id).first()
    if card:
        card.marked_numbers = ''
        db.session.commit()
    
    return jsonify({'success': True})
