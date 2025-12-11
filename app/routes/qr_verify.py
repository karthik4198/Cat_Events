"""QR Code verification routes for food service"""
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import User, Verifier, FoodLog
from app.encryption import decrypt_qr_data
from app import db
from datetime import datetime
from functools import wraps

bp = Blueprint('qr_verify', __name__, url_prefix='/qr')

@bp.route('/login', methods=['GET', 'POST'])
def verifier_login():
    """Verifier login page"""
    if request.method == 'POST':
        verifier_id = request.form.get('verifier_id', '').strip()
        pin = request.form.get('pin', '').strip()
        
        if not verifier_id or not pin:
            flash('Please enter Verifier ID and PIN', 'error')
            return redirect(url_for('qr_verify.verifier_login'))
        
        # Find verifier
        verifier = Verifier.query.filter_by(verifier_id=verifier_id.upper()).first()
        
        if not verifier or verifier.pin != pin:
            flash('Invalid Verifier ID or PIN', 'error')
            return redirect(url_for('qr_verify.verifier_login'))
        
        # Store in session
        from flask import session
        session['verifier_id'] = verifier.id
        session['verifier_name'] = verifier.name
        
        flash(f'Welcome, {verifier.name}!', 'success')
        return redirect(url_for('qr_verify.scanner'))
    
    return render_template('qr/verifier_login.html')

@bp.route('/scanner')
def scanner():
    """QR scanner page for verifiers"""
    from flask import session
    
    if 'verifier_id' not in session:
        flash('Please log in as a verifier first', 'error')
        return redirect(url_for('qr_verify.verifier_login'))
    
    verifier_name = session.get('verifier_name', 'Verifier')
    return render_template('qr/scanner.html', verifier_name=verifier_name)

@bp.route('/api/verify', methods=['POST'])
def verify_qr():
    """Verify QR code and record food claim"""
    from flask import session
    
    if 'verifier_id' not in session:
        return jsonify({'error': 'Not authorized'}), 401
    
    data = request.get_json()
    qr_data = data.get('qr_data', '')
    
    if not qr_data:
        return jsonify({'error': 'No QR data provided'}), 400
    
    try:
        # Decrypt QR data
        decrypted = decrypt_qr_data(qr_data)
        
        if not decrypted:
            return jsonify({'error': 'Invalid QR code'}), 400
        
        cws_id, email, reporting_manager = decrypted
        
        # Find user
        user = User.query.filter_by(cws_id=cws_id).first()
        
        if not user:
            return jsonify({'error': f'User {cws_id} not found'}), 404
        
        # Check if user already has food
        existing_log = FoodLog.query.filter_by(user_id=user.id).first()
        
        if existing_log:
            return jsonify({
                'warning': f'User {user.cws_id} already received food plate',
                'user': user.cws_id,
                'email': user.email
            }), 409
        
        # Create food log
        verifier_id = session['verifier_id']
        food_log = FoodLog(
            user_id=user.id,
            verifier_id=verifier_id,
            plate_count=1
        )
        db.session.add(food_log)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Food verified for {user.cws_id}',
            'user': user.cws_id,
            'email': user.email,
            'reporting_manager': user.reporting_manager
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error: {str(e)}'}), 500

@bp.route('/logout')
def verifier_logout():
    """Logout verifier"""
    from flask import session
    session.pop('verifier_id', None)
    session.pop('verifier_name', None)
    flash('You have been logged out.', 'success')
    return redirect(url_for('qr_verify.verifier_login'))

@bp.route('/generate', methods=['GET', 'POST'])
@login_required
def generate_qr_page():
    """Generate QR code for logged-in user (non-admin only)"""
    if current_user.is_admin:
        flash('Admins cannot generate QR codes. Use Scan QR Code instead.', 'error')
        return redirect(url_for('admin.admin_panel'))
    
    from app.encryption import encrypt_qr_data
    from flask import send_file
    import qrcode
    from io import BytesIO
    
    user = current_user
    
    # Generate encrypted QR data (contains CWS ID, email, and manager)
    encrypted_data = encrypt_qr_data(user.cws_id, user.email, user.reporting_manager)
    
    # Create QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(encrypted_data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # If POST, return image
    if request.method == 'POST':
        img_io = BytesIO()
        img.save(img_io, 'PNG')
        img_io.seek(0)
        return send_file(img_io, mimetype='image/png', as_attachment=True, 
                        download_name=f'qr_{user.cws_id}.png')
    
    # For GET, show page with QR code
    # Convert image to base64 for inline display
    import base64
    img_io = BytesIO()
    img.save(img_io, 'PNG')
    img_io.seek(0)
    img_base64 = base64.b64encode(img_io.getvalue()).decode()
    
    return render_template('qr/my_qr.html', qr_image=f'data:image/png;base64,{img_base64}')

@bp.route('/admin/scanner')
@login_required
def admin_scanner():
    """Admin QR scanner page with list of scanned users"""
    if not current_user.is_admin:
        flash('Admin access required', 'error')
        return redirect(url_for('main.home'))
    
    # Get all food logs with user info
    food_logs = FoodLog.query.order_by(FoodLog.verified_at.desc()).all()
    scanned_users = []
    for log in food_logs:
        user = User.query.get(log.user_id)
        if user:
            scanned_users.append({
                'cws_id': user.cws_id,
                'email': user.email,
                'verified_at': log.verified_at.strftime('%Y-%m-%d %H:%M:%S'),
                'verifier_name': log.verifier.name if log.verifier else 'Unknown'
            })
    
    return render_template('qr/admin_scanner.html', scanned_users=scanned_users)

@bp.route('/admin/api/verify', methods=['POST'])
@login_required
def admin_verify_qr():
    """Admin QR verification endpoint"""
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    qr_data = data.get('qr_data', '')
    
    if not qr_data:
        return jsonify({'error': 'No QR data provided'}), 400
    
    try:
        # Decrypt QR data
        decrypted = decrypt_qr_data(qr_data)
        
        if not decrypted:
            return jsonify({'error': 'Invalid QR code'}), 400
        
        cws_id, email, reporting_manager = decrypted
        
        # Find user
        user = User.query.filter_by(cws_id=cws_id).first()
        
        if not user:
            return jsonify({'error': f'User {cws_id} not found'}), 404
        
        # Check if user already has food
        existing_log = FoodLog.query.filter_by(user_id=user.id).first()
        
        if existing_log:
            return jsonify({
                'warning': f'User {user.cws_id} already received food plate',
                'user': user.cws_id,
                'email': user.email,
                'already_scanned': True
            }), 409
        
        # Create food log (use admin as verifier or create a system verifier)
        # For admin, we'll use a special verifier or the admin user
        admin_verifier = Verifier.query.filter_by(verifier_id='ADMIN').first()
        if not admin_verifier:
            admin_verifier = Verifier(
                verifier_id='ADMIN',
                pin='0000',
                name='Admin'
            )
            db.session.add(admin_verifier)
            db.session.commit()
        
        food_log = FoodLog(
            user_id=user.id,
            verifier_id=admin_verifier.id,
            plate_count=1
        )
        db.session.add(food_log)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Food verified for {user.cws_id}',
            'user': user.cws_id,
            'email': user.email,
            'reporting_manager': user.reporting_manager
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error: {str(e)}'}), 500

@bp.route('/admin/api/scanned-users', methods=['GET'])
@login_required
def get_scanned_users():
    """Get list of users who have scanned for food tokens"""
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    food_logs = FoodLog.query.order_by(FoodLog.verified_at.desc()).all()
    scanned_users = []
    for log in food_logs:
        user = User.query.get(log.user_id)
        if user:
            scanned_users.append({
                'cws_id': user.cws_id,
                'email': user.email,
                'verified_at': log.verified_at.isoformat() if log.verified_at else None,
                'verifier_name': log.verifier.name if log.verifier else 'Unknown'
            })
    
    return jsonify(scanned_users)
