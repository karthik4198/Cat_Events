"""Routes for Things To Do activities"""
from flask import Blueprint, render_template, jsonify
from flask_login import login_required
from app.models import Activity

bp = Blueprint('activities', __name__, url_prefix='/activities')

@bp.route('/')
@login_required
def activities_page():
    """Activities/Things To Do page"""
    activities = Activity.query.order_by(Activity.order).all()
    return render_template('activities.html', activities=activities)

@bp.route('/api/activities', methods=['GET'])
@login_required
def get_activities():
    """Get all activities"""
    activities = Activity.query.order_by(Activity.order).all()
    
    data = []
    for activity in activities:
        data.append({
            'id': activity.id,
            'name': activity.name,
            'location': activity.location,
            'description': activity.description,
            'photo': f'/static/images/{activity.photo_filename}' if activity.photo_filename else '/static/images/default-activity.jpg'
        })
    
    return jsonify(data)
