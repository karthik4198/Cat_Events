"""Voting routes for performances"""
from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from app.models import Performance, Vote
from app.encryption import encrypt_data, decrypt_data
from app import db

bp = Blueprint('voting', __name__, url_prefix='/voting')

@bp.route('/')
@login_required
def voting_page():
    """Voting page with Polaroid-style cards (non-admin only)"""
    if current_user.is_admin:
        from flask import flash, redirect, url_for
        flash('Admins cannot vote. Use the Admin Dashboard to view results.', 'error')
        return redirect(url_for('admin.dashboard'))
    
    performances = Performance.query.filter_by(is_visible=True).all()
    
    # Get current user's votes
    user_votes = {}
    for vote in current_user.votes.all():
        user_votes[vote.performance_id] = decrypt_data(vote.encrypted_rating)
    
    return render_template('voting.html', performances=performances, user_votes=user_votes)

@bp.route('/api/performances', methods=['GET'])
@login_required
def get_performances():
    """Get visible performances"""
    performances = Performance.query.filter_by(is_visible=True).all()
    
    user_votes = {v.performance_id: decrypt_data(v.encrypted_rating) 
                  for v in current_user.votes.all()}
    
    data = []
    for perf in performances:
        user_vote = user_votes.get(perf.id)
        data.append({
            'id': perf.id,
            'title': perf.title,
            'performer_names': perf.performer_names,
            'photo': f'/static/images/{perf.photo_filename}' if perf.photo_filename else '/static/images/default-performance.jpg',
            'current_rating': user_vote
        })
    
    return jsonify(data)

@bp.route('/api/vote', methods=['POST'])
@login_required
def submit_vote():
    """Submit a vote for a performance (one vote per user per performance)"""
    data = request.get_json()
    
    if not data or 'performance_id' not in data or 'rating' not in data:
        return jsonify({'error': 'Missing required fields'}), 400
    
    try:
        performance_id = int(data['performance_id'])
        rating = int(data['rating'])
        
        # Validate rating is 1-10
        if rating < 1 or rating > 10:
            return jsonify({'error': 'Rating must be between 1 and 10'}), 400
        
        # Check performance exists and is visible
        performance = Performance.query.get(performance_id)
        if not performance or not performance.is_visible:
            return jsonify({'error': 'Performance not found or not available for voting'}), 404
        
        # Check if user has already voted for this performance
        existing_vote = Vote.query.filter_by(
            user_id=current_user.id,
            performance_id=performance_id
        ).first()
        
        if existing_vote:
            # User has already voted - prevent update
            existing_rating = decrypt_data(existing_vote.encrypted_rating)
            return jsonify({
                'error': f'You have already voted for this performance ({existing_rating}/10). Each user can only vote once per performance.',
                'already_voted': True,
                'existing_rating': existing_rating
            }), 400
        
        # Create new vote (only if user hasn't voted before)
        vote = Vote(
            user_id=current_user.id,
            performance_id=performance_id,
            encrypted_rating=encrypt_data(str(rating))
        )
        db.session.add(vote)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Vote submitted: {rating}/10'
        })
    
    except ValueError:
        return jsonify({'error': 'Invalid data format'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
