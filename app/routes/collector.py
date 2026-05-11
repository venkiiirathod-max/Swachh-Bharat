from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models.complaint import Complaint
from app.utils.decorators import collector_required
from app.utils.helpers import save_file
from datetime import datetime

collector_bp = Blueprint('collector', __name__)

@collector_bp.route('/dashboard')
@login_required
@collector_required
def dashboard():
    assigned = Complaint.query.filter_by(collector_id=current_user.id, is_fake=False).all()
    total = len(assigned)
    pending = sum(1 for c in assigned if c.status == 'Pending')
    in_progress = sum(1 for c in assigned if c.status == 'In Progress')
    resolved = sum(1 for c in assigned if c.status == 'Resolved')
    recent = sorted(assigned, key=lambda x: x.created_at, reverse=True)[:8]
    return render_template('collector/dashboard.html',
                           total=total, pending=pending,
                           in_progress=in_progress, resolved=resolved,
                           recent=recent)

@collector_bp.route('/complaints')
@login_required
@collector_required
def complaints():
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '')
    query = Complaint.query.filter_by(collector_id=current_user.id, is_fake=False)
    if status:
        query = query.filter_by(status=status)
    complaints = query.order_by(Complaint.created_at.desc()).paginate(page=page, per_page=10, error_out=False)
    return render_template('collector/complaints.html',
                           complaints=complaints,
                           statuses=['Pending','In Progress','Resolved'],
                           selected_status=status)

@collector_bp.route('/complaint/<int:cid>', methods=['GET', 'POST'])
@login_required
@collector_required
def complaint_detail(cid):
    complaint = Complaint.query.filter_by(id=cid, collector_id=current_user.id).first_or_404()
    if request.method == 'POST':
        new_status = request.form.get('status')
        notes = request.form.get('notes', '').strip()
        proof_file = request.files.get('proof_photo')

        if new_status in ['Pending', 'In Progress', 'Resolved']:
            complaint.status = new_status
            if notes:
                complaint.resolution_notes = notes
            if proof_file and proof_file.filename:
                proof_fn = save_file(proof_file, 'uploads/proofs')
                if proof_fn:
                    complaint.proof_photo = proof_fn
            if new_status == 'Resolved':
                complaint.resolved_at = datetime.utcnow()
                complaint.citizen.points += 20
            complaint.updated_at = datetime.utcnow()
            db.session.commit()
            flash('Status updated successfully!', 'success')
        return redirect(url_for('collector.complaint_detail', cid=cid))

    return render_template('collector/complaint_detail.html',
                           complaint=complaint,
                           statuses=['Pending','In Progress','Resolved'])

@collector_bp.route('/profile')
@login_required
@collector_required
def profile():
    resolved = Complaint.query.filter_by(collector_id=current_user.id, status='Resolved').count()
    total = Complaint.query.filter_by(collector_id=current_user.id).count()
    return render_template('collector/profile.html', resolved=resolved, total=total)
