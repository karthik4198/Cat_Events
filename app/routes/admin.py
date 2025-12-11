"""Admin panel routes"""
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from functools import wraps
from app.models import AgendaItem, Performance, Activity, Vote, User, Verifier, FoodLog
from app.encryption import encrypt_data, decrypt_data
from app import db
import json
import os
from werkzeug.utils import secure_filename
from datetime import datetime

bp = Blueprint('admin', __name__, url_prefix='/admin')

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'app', 'static', 'images')

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def admin_required(f):
    """Decorator to require admin access"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('You do not have permission to access this page.', 'error')
            return redirect(url_for('main.home'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/')
@login_required
@admin_required
def admin_panel():
    """Admin panel home"""
    return render_template('admin/panel.html')

@bp.route('/api/updates/check', methods=['GET'])
@login_required
def check_updates():
    """Check for updates to agenda, performances, and activities"""
    agenda_items = AgendaItem.query.order_by(AgendaItem.updated_at.desc()).first()
    performances = Performance.query.order_by(Performance.updated_at.desc()).first()
    activities = Activity.query.order_by(Activity.updated_at.desc()).first()
    
    return jsonify({
        'agenda_updated': agenda_items.updated_at.isoformat() if agenda_items else None,
        'performances_updated': performances.updated_at.isoformat() if performances else None,
        'activities_updated': activities.updated_at.isoformat() if activities else None
    })

@bp.route('/api/votes/check', methods=['GET'])
@login_required
@admin_required
def check_vote_updates():
    """Check for new votes (for admin dashboard real-time updates)"""
    # Get the most recent vote timestamp
    latest_vote = Vote.query.order_by(Vote.created_at.desc()).first()
    total_votes = Vote.query.count()
    
    return jsonify({
        'latest_vote_time': latest_vote.created_at.isoformat() if latest_vote else None,
        'total_votes': total_votes
    })

@bp.route('/api/dashboard-stats', methods=['GET'])
@login_required
@admin_required
def get_dashboard_stats():
    """Get real-time dashboard statistics"""
    performances = Performance.query.all()
    
    # Calculate ranking statistics
    performance_stats = []
    
    for perf in performances:
        stats = perf.get_rating_stats()
        performance_stats.append({
            'id': perf.id,
            'title': perf.title,
            'performer_names': perf.performer_names,
            'average_rating': stats['average'],
            'vote_count': stats['count'],
            'is_visible': perf.is_visible
        })
    
    # Sort by average rating (descending)
    performance_stats.sort(key=lambda x: x['average_rating'], reverse=True)
    
    # Calculate percentiles
    if performance_stats:
        max_rating = performance_stats[0]['average_rating'] if performance_stats[0]['average_rating'] > 0 else 1
        for i, stat in enumerate(performance_stats):
            if max_rating > 0:
                percentile = (stat['average_rating'] / max_rating) * 100
            else:
                percentile = 0
            stat['percentile'] = round(percentile, 1)
            stat['rank'] = i + 1
    
    # Get user statistics
    total_users = User.query.filter_by(is_admin=False).count()
    total_votes = Vote.query.count()
    total_food_served = FoodLog.query.count()
    
    return jsonify({
        'performances': performance_stats,
        'total_users': total_users,
        'total_votes': total_votes,
        'total_food_served': total_food_served
    })

@bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin dashboard with rankings"""
    performances = Performance.query.all()
    
    # Calculate ranking statistics
    performance_stats = []
    
    for perf in performances:
        stats = perf.get_rating_stats()
        performance_stats.append({
            'id': perf.id,
            'title': perf.title,
            'performer_names': perf.performer_names,
            'average_rating': stats['average'],
            'vote_count': stats['count'],
            'is_visible': perf.is_visible
        })
    
    # Sort by average rating (descending)
    performance_stats.sort(key=lambda x: x['average_rating'], reverse=True)
    
    # Calculate percentiles
    if performance_stats:
        max_rating = performance_stats[0]['average_rating']
        for i, stat in enumerate(performance_stats):
            if max_rating > 0:
                percentile = (stat['average_rating'] / max_rating) * 100
            else:
                percentile = 0
            stat['percentile'] = round(percentile, 1)
            stat['rank'] = i + 1
    
    # Get user statistics
    total_users = User.query.filter_by(is_admin=False).count()
    total_votes = Vote.query.count()
    total_food_served = FoodLog.query.count()
    
    return render_template('admin/dashboard.html', 
                         performances=performance_stats,
                         total_users=total_users,
                         total_votes=total_votes,
                         total_food_served=total_food_served)

# ===== AGENDA MANAGEMENT =====

@bp.route('/api/agenda', methods=['GET'])
@login_required
@admin_required
def get_agenda_admin():
    """Get all agenda items"""
    items = AgendaItem.query.order_by(AgendaItem.order).all()
    return jsonify([{
        'id': item.id,
        'title': item.title,
        'start_time': item.start_time,
        'end_time': item.end_time,
        'description': item.description,
        'location': item.location,
        'order': item.order
    } for item in items])

@bp.route('/api/agenda', methods=['POST'])
@login_required
@admin_required
def add_agenda_item():
    """Add a new agenda item"""
    data = request.get_json()
    
    try:
        # Get max order
        max_order = db.session.query(db.func.max(AgendaItem.order)).scalar() or 0
        
        item = AgendaItem(
            title=data.get('title', ''),
            start_time=data.get('start_time', ''),
            end_time=data.get('end_time', ''),
            description=data.get('description', ''),
            location=data.get('location', ''),
            order=max_order + 1
        )
        db.session.add(item)
        db.session.commit()
        
        return jsonify({'id': item.id, 'success': True}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@bp.route('/api/agenda/<int:item_id>', methods=['PUT'])
@login_required
@admin_required
def update_agenda_item(item_id):
    """Update an agenda item"""
    item = AgendaItem.query.get(item_id)
    if not item:
        return jsonify({'error': 'Agenda item not found'}), 404
    
    data = request.get_json()
    
    try:
        item.title = data.get('title', item.title)
        item.start_time = data.get('start_time', item.start_time)
        item.end_time = data.get('end_time', item.end_time)
        item.description = data.get('description', item.description)
        item.location = data.get('location', item.location)
        
        if 'order' in data:
            item.order = data['order']
        
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@bp.route('/api/agenda/<int:item_id>', methods=['DELETE'])
@login_required
@admin_required
def delete_agenda_item(item_id):
    """Delete an agenda item"""
    item = AgendaItem.query.get(item_id)
    if not item:
        return jsonify({'error': 'Agenda item not found'}), 404
    
    try:
        db.session.delete(item)
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

# ===== PERFORMANCE/VOTING MANAGEMENT =====

@bp.route('/api/performances', methods=['GET'])
@login_required
@admin_required
def get_performances_admin():
    """Get all performances with vote counts"""
    perfs = Performance.query.all()
    result = []
    for perf in perfs:
        stats = perf.get_rating_stats()
        result.append({
            'id': perf.id,
            'title': perf.title,
            'performer_names': perf.performer_names,
            'photo_filename': perf.photo_filename,
            'is_visible': perf.is_visible,
            'vote_count': stats['count'],
            'average_rating': stats['average']
        })
    return jsonify(result)

@bp.route('/api/performances', methods=['POST'])
@login_required
@admin_required
def add_performance():
    """Add a new performance with optional photo upload"""
    # Check if this is a multipart form (file upload) or JSON
    if 'photo' in request.files:
        # Handle file upload
        file = request.files['photo']
        photo_filename = None
        
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Add timestamp to make filename unique
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            name, ext = os.path.splitext(filename)
            filename = f"{name}_{timestamp}{ext}"
            photo_filename = filename
            
            # Ensure upload directory exists
            os.makedirs(UPLOAD_FOLDER, exist_ok=True)
            file.save(os.path.join(UPLOAD_FOLDER, filename))
        
        title = request.form.get('title', '')
        performer_names = request.form.get('performer_names', '')
        is_visible = request.form.get('is_visible', 'false').lower() == 'true'
    else:
        # Handle JSON request (backward compatibility)
        data = request.get_json() or {}
        title = data.get('title', '')
        performer_names = data.get('performer_names', '')
        photo_filename = data.get('photo_filename', '')
        is_visible = False
    
    try:
        perf = Performance(
            title=title,
            performer_names=performer_names,
            photo_filename=photo_filename,
            is_visible=is_visible
        )
        db.session.add(perf)
        db.session.commit()
        
        return jsonify({'id': perf.id, 'success': True, 'photo_filename': photo_filename}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@bp.route('/api/performances/<int:perf_id>', methods=['PUT'])
@login_required
@admin_required
def update_performance(perf_id):
    """Update a performance with optional photo upload"""
    perf = Performance.query.get(perf_id)
    if not perf:
        return jsonify({'error': 'Performance not found'}), 404
    
    # Check if this is a multipart form (file upload) or JSON
    if 'photo' in request.files:
        # Handle file upload
        file = request.files['photo']
        
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Add timestamp to make filename unique
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            name, ext = os.path.splitext(filename)
            filename = f"{name}_{timestamp}{ext}"
            
            # Ensure upload directory exists
            os.makedirs(UPLOAD_FOLDER, exist_ok=True)
            file.save(os.path.join(UPLOAD_FOLDER, filename))
            perf.photo_filename = filename
        
        perf.title = request.form.get('title', perf.title)
        perf.performer_names = request.form.get('performer_names', perf.performer_names)
        is_visible = request.form.get('is_visible')
        if is_visible is not None:
            perf.is_visible = is_visible.lower() == 'true'
    else:
        # Handle JSON request (backward compatibility)
        data = request.get_json() or {}
        perf.title = data.get('title', perf.title)
        perf.performer_names = data.get('performer_names', perf.performer_names)
        
        if 'photo_filename' in data:
            perf.photo_filename = data['photo_filename']
        
        if 'is_visible' in data:
            perf.is_visible = data['is_visible']
    
    try:
        db.session.commit()
        return jsonify({'success': True, 'photo_filename': perf.photo_filename})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@bp.route('/api/performances/<int:perf_id>', methods=['DELETE'])
@login_required
@admin_required
def delete_performance(perf_id):
    """Delete a performance"""
    perf = Performance.query.get(perf_id)
    if not perf:
        return jsonify({'error': 'Performance not found'}), 404
    
    try:
        db.session.delete(perf)
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

# ===== ACTIVITIES MANAGEMENT =====

@bp.route('/api/activities', methods=['GET'])
@login_required
@admin_required
def get_activities_admin():
    """Get all activities"""
    acts = Activity.query.order_by(Activity.order).all()
    return jsonify([{
        'id': act.id,
        'name': act.name,
        'location': act.location,
        'description': act.description,
        'photo_filename': act.photo_filename,
        'order': act.order
    } for act in acts])

@bp.route('/api/activities', methods=['POST'])
@login_required
@admin_required
def add_activity():
    """Add a new activity with optional photo upload"""
    # Check if this is a multipart form (file upload) or JSON
    if 'photo' in request.files:
        # Handle file upload
        file = request.files['photo']
        photo_filename = None
        
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Add timestamp to make filename unique
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            name, ext = os.path.splitext(filename)
            filename = f"{name}_{timestamp}{ext}"
            photo_filename = filename
            
            # Ensure upload directory exists
            os.makedirs(UPLOAD_FOLDER, exist_ok=True)
            file.save(os.path.join(UPLOAD_FOLDER, filename))
        
        name = request.form.get('name', '')
        location = request.form.get('location', '')
        description = request.form.get('description', '')
    else:
        # Handle JSON request (backward compatibility)
        data = request.get_json() or {}
        name = data.get('name', '')
        location = data.get('location', '')
        description = data.get('description', '')
        photo_filename = data.get('photo_filename', '')
    
    try:
        max_order = db.session.query(db.func.max(Activity.order)).scalar() or 0
        
        act = Activity(
            name=name,
            location=location,
            description=description,
            photo_filename=photo_filename,
            order=max_order + 1
        )
        db.session.add(act)
        db.session.commit()
        
        return jsonify({'id': act.id, 'success': True, 'photo_filename': photo_filename}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@bp.route('/api/activities/<int:act_id>', methods=['PUT'])
@login_required
@admin_required
def update_activity(act_id):
    """Update an activity with optional photo upload"""
    act = Activity.query.get(act_id)
    if not act:
        return jsonify({'error': 'Activity not found'}), 404
    
    # Check if this is a multipart form (file upload) or JSON
    if 'photo' in request.files:
        # Handle file upload
        file = request.files['photo']
        
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Add timestamp to make filename unique
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            name, ext = os.path.splitext(filename)
            filename = f"{name}_{timestamp}{ext}"
            
            # Ensure upload directory exists
            os.makedirs(UPLOAD_FOLDER, exist_ok=True)
            file.save(os.path.join(UPLOAD_FOLDER, filename))
            act.photo_filename = filename
        
        act.name = request.form.get('name', act.name)
        act.location = request.form.get('location', act.location)
        act.description = request.form.get('description', act.description)
        
        order = request.form.get('order')
        if order is not None:
            act.order = int(order)
    else:
        # Handle JSON request (backward compatibility)
        data = request.get_json() or {}
        act.name = data.get('name', act.name)
        act.location = data.get('location', act.location)
        act.description = data.get('description', act.description)
        
        if 'photo_filename' in data:
            act.photo_filename = data['photo_filename']
        
        if 'order' in data:
            act.order = data['order']
    
    try:
        db.session.commit()
        return jsonify({'success': True, 'photo_filename': act.photo_filename})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@bp.route('/api/activities/<int:act_id>', methods=['DELETE'])
@login_required
@admin_required
def delete_activity(act_id):
    """Delete an activity"""
    act = Activity.query.get(act_id)
    if not act:
        return jsonify({'error': 'Activity not found'}), 404
    
    try:
        db.session.delete(act)
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
