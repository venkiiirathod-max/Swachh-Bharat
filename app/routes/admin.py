from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.complaint import Complaint
from app.models.user import User
from app.models.collector import Collector
from app.utils.decorators import admin_required
from app.utils.helpers import get_ward_stats, get_category_stats
from config import Config
from datetime import datetime, timedelta
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total = Complaint.query.filter_by(is_fake=False).count()
    pending = Complaint.query.filter_by(status='Pending', is_fake=False).count()
    in_progress = Complaint.query.filter_by(status='In Progress', is_fake=False).count()
    resolved = Complaint.query.filter_by(status='Resolved', is_fake=False).count()
    citizens = User.query.filter_by(is_active=True).count()
    collectors = Collector.query.filter_by(is_active=True).count()
    recent = Complaint.query.filter_by(is_fake=False).order_by(Complaint.created_at.desc()).limit(10).all()

    # Chart data: last 7 days complaints
    days_data = []
    for i in range(6, -1, -1):
        d = datetime.utcnow() - timedelta(days=i)
        count = Complaint.query.filter(
            func.date(Complaint.created_at) == d.date(), Complaint.is_fake == False
        ).count()
        days_data.append({'date': d.strftime('%d %b'), 'count': count})

    ward_stats = get_ward_stats()
    category_stats = get_category_stats()

    return render_template('admin/dashboard.html',
                           total=total, pending=pending,
                           in_progress=in_progress, resolved=resolved,
                           citizens=citizens, collectors=collectors,
                           recent=recent, days_data=days_data,
                           ward_stats=ward_stats[:5],
                           category_stats=category_stats)

@admin_bp.route('/complaints')
@login_required
@admin_required
def complaints():
    page = request.args.get('page', 1, type=int)
    ward = request.args.get('ward', '')
    status = request.args.get('status', '')
    category = request.args.get('category', '')

    query = Complaint.query.filter_by(is_fake=False)
    if ward:
        query = query.filter_by(ward=ward)
    if status:
        query = query.filter_by(status=status)
    if category:
        query = query.filter_by(category=category)

    complaints = query.order_by(Complaint.created_at.desc()).paginate(page=page, per_page=15, error_out=False)
    return render_template('admin/complaints.html',
                           complaints=complaints,
                           wards=Config.WARDS,
                           categories=Config.WASTE_CATEGORIES,
                           statuses=['Pending','In Progress','Resolved','Rejected'],
                           selected_ward=ward, selected_status=status,
                           selected_category=category)

@admin_bp.route('/complaint/<int:cid>', methods=['GET', 'POST'])
@login_required
@admin_required
def complaint_detail(cid):
    complaint = Complaint.query.get_or_404(cid)
    collectors = Collector.query.filter_by(is_active=True).all()

    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'update_status':
            complaint.status = request.form.get('status', complaint.status)
            complaint.resolution_notes = request.form.get('resolution_notes', '')
            complaint.priority = request.form.get('priority', complaint.priority)
            collector_id = request.form.get('collector_id', type=int)
            if collector_id:
                complaint.collector_id = collector_id
            if complaint.status == 'Resolved':
                complaint.resolved_at = datetime.utcnow()
                complaint.citizen.points += 20
            complaint.updated_at = datetime.utcnow()
            db.session.commit()
            flash('Complaint updated successfully!', 'success')
        elif action == 'mark_fake':
            complaint.is_fake = True
            db.session.commit()
            flash('Complaint marked as fake/spam.', 'warning')
            return redirect(url_for('admin.complaints'))
        elif action == 'delete':
            db.session.delete(complaint)
            db.session.commit()
            flash('Complaint deleted.', 'info')
            return redirect(url_for('admin.complaints'))
        return redirect(url_for('admin.complaint_detail', cid=cid))

    return render_template('admin/complaint_detail.html',
                           complaint=complaint,
                           collectors=collectors,
                           statuses=['Pending','In Progress','Resolved','Rejected'],
                           priorities=['Low','Medium','High','Critical'])

@admin_bp.route('/collectors')
@login_required
@admin_required
def collectors():
    collectors = Collector.query.all()
    return render_template('admin/collectors.html', collectors=collectors)

@admin_bp.route('/collector/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_collector():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        ward = request.form.get('ward', '')
        emp_id = request.form.get('employee_id', '').strip()
        password = request.form.get('password', '')

        if Collector.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return redirect(url_for('admin.add_collector'))

        collector = Collector(name=name, email=email, phone=phone,
                              ward=ward, employee_id=emp_id, role='collector')
        collector.set_password(password)
        db.session.add(collector)
        db.session.commit()
        flash(f'Collector {name} added successfully!', 'success')
        return redirect(url_for('admin.collectors'))

    return render_template('admin/add_collector.html', wards=Config.WARDS)

@admin_bp.route('/analytics')
@login_required
@admin_required
def analytics():
    ward_stats = get_ward_stats()
    category_stats = get_category_stats()
    total = Complaint.query.filter_by(is_fake=False).count()
    resolved = Complaint.query.filter_by(status='Resolved', is_fake=False).count()
    avg_resolution = 0
    resolved_complaints = Complaint.query.filter_by(status='Resolved').filter(
        Complaint.resolved_at.isnot(None)).all()
    if resolved_complaints:
        total_days = sum(c.resolution_time_days or 0 for c in resolved_complaints)
        avg_resolution = round(total_days / len(resolved_complaints), 1)

    # Monthly data
    monthly_data = []
    for i in range(5, -1, -1):
        from dateutil.relativedelta import relativedelta
        try:
            d = datetime.utcnow() - relativedelta(months=i)
        except ImportError:
            d = datetime.utcnow() - timedelta(days=30*i)
        count = Complaint.query.filter(
            func.strftime('%Y-%m', Complaint.created_at) == d.strftime('%Y-%m'),
            Complaint.is_fake == False
        ).count()
        monthly_data.append({'month': d.strftime('%b %Y'), 'count': count})

    return render_template('admin/analytics.html',
                           ward_stats=ward_stats,
                           category_stats=category_stats,
                           total=total, resolved=resolved,
                           avg_resolution=avg_resolution,
                           monthly_data=monthly_data)

@admin_bp.route('/api/complaints/stats')
@login_required
@admin_required
def complaints_stats_api():
    stats = {
        'total': Complaint.query.filter_by(is_fake=False).count(),
        'pending': Complaint.query.filter_by(status='Pending', is_fake=False).count(),
        'in_progress': Complaint.query.filter_by(status='In Progress', is_fake=False).count(),
        'resolved': Complaint.query.filter_by(status='Resolved', is_fake=False).count(),
    }
    return jsonify(stats)
