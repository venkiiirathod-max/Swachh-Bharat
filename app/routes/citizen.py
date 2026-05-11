from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app import db
from app.models.complaint import Complaint
from app.utils.decorators import citizen_required
from app.utils.helpers import save_file, generate_complaint_number
from config import Config
from datetime import datetime

citizen_bp = Blueprint('citizen', __name__)

@citizen_bp.route('/dashboard')
@login_required
@citizen_required
def dashboard():
    complaints = Complaint.query.filter_by(user_id=current_user.id, is_fake=False)\
                                .order_by(Complaint.created_at.desc()).all()
    total = len(complaints)
    resolved = sum(1 for c in complaints if c.status == 'Resolved')
    pending = sum(1 for c in complaints if c.status == 'Pending')
    in_progress = sum(1 for c in complaints if c.status == 'In Progress')
    return render_template('citizen/dashboard.html',
                           complaints=complaints, total=total,
                           resolved=resolved, pending=pending,
                           in_progress=in_progress)

@citizen_bp.route('/complaint/new', methods=['GET', 'POST'])
@login_required
@citizen_required
def new_complaint():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', '')
        ward = request.form.get('ward', '')
        address = request.form.get('address', '').strip()
        latitude = request.form.get('latitude', type=float)
        longitude = request.form.get('longitude', type=float)
        photo_file = request.files.get('photo')

        if not all([title, description, category, ward, address]):
            flash('Please fill all required fields.', 'danger')
            return redirect(url_for('citizen.new_complaint'))

        photo_filename = None
        if photo_file and photo_file.filename:
            photo_filename = save_file(photo_file, 'uploads/complaints')
            if not photo_filename:
                flash('Invalid image format. Use PNG, JPG, JPEG.', 'warning')

        complaint = Complaint(
            complaint_no=generate_complaint_number(),
            user_id=current_user.id,
            title=title,
            description=description,
            category=category,
            ward=ward,
            address=address,
            latitude=latitude,
            longitude=longitude,
            photo=photo_filename,
            status='Pending'
        )
        db.session.add(complaint)
        current_user.points += 10
        db.session.commit()
        flash(f'Complaint {complaint.complaint_no} filed successfully!', 'success')
        return redirect(url_for('citizen.complaint_detail', cid=complaint.id))

    return render_template('citizen/new_complaint.html',
                           wards=Config.WARDS,
                           categories=Config.WASTE_CATEGORIES)

@citizen_bp.route('/complaint/<int:cid>')
@login_required
@citizen_required
def complaint_detail(cid):
    complaint = Complaint.query.filter_by(id=cid, user_id=current_user.id).first_or_404()
    return render_template('citizen/complaint_detail.html', complaint=complaint)

@citizen_bp.route('/history')
@login_required
@citizen_required
def history():
    page = request.args.get('page', 1, type=int)
    complaints = Complaint.query.filter_by(user_id=current_user.id, is_fake=False)\
                                .order_by(Complaint.created_at.desc())\
                                .paginate(page=page, per_page=10, error_out=False)
    return render_template('citizen/history.html', complaints=complaints)

@citizen_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@citizen_required
def profile():
    if request.method == 'POST':
        current_user.name = request.form.get('name', current_user.name).strip()
        current_user.phone = request.form.get('phone', current_user.phone).strip()
        current_user.ward = request.form.get('ward', current_user.ward)
        current_user.address = request.form.get('address', current_user.address).strip()
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('citizen.profile'))
    return render_template('citizen/profile.html', wards=Config.WARDS)
