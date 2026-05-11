from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user
from app.models.complaint import Complaint
from app.models.user import User

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    total = Complaint.query.filter_by(is_fake=False).count()
    resolved = Complaint.query.filter_by(status='Resolved', is_fake=False).count()
    pending = Complaint.query.filter_by(status='Pending', is_fake=False).count()
    citizens = User.query.filter_by(is_active=True).count()
    recent = Complaint.query.filter_by(is_fake=False).order_by(Complaint.created_at.desc()).limit(5).all()
    return render_template('index.html',
                           total=total, resolved=resolved,
                           pending=pending, citizens=citizens,
                           recent=recent)

@main_bp.route('/dashboard')
def dashboard():
    if not current_user.is_authenticated:
        return redirect(url_for('auth.login'))
    if current_user.role == 'admin':
        return redirect(url_for('admin.dashboard'))
    elif current_user.role == 'collector':
        return redirect(url_for('collector.dashboard'))
    else:
        return redirect(url_for('citizen.dashboard'))
