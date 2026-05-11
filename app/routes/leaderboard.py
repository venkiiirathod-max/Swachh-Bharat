from flask import Blueprint, render_template
from app.models.user import User
from app.models.complaint import Complaint
from app.utils.helpers import get_ward_stats
from app import db
from sqlalchemy import func

leaderboard_bp = Blueprint('leaderboard', __name__)

@leaderboard_bp.route('/')
def index():
    # Top citizens by points
    top_citizens = User.query.filter_by(is_active=True, role='citizen')\
                             .order_by(User.points.desc()).limit(10).all()

    # Top citizens by complaints filed
    citizen_complaint_counts = db.session.query(
        User, func.count(Complaint.id).label('complaint_count')
    ).join(Complaint, Complaint.user_id == User.id)\
     .filter(Complaint.is_fake == False)\
     .group_by(User.id)\
     .order_by(func.count(Complaint.id).desc())\
     .limit(10).all()

    ward_stats = get_ward_stats()

    # Overall stats
    total_complaints = Complaint.query.filter_by(is_fake=False).count()
    total_resolved = Complaint.query.filter_by(status='Resolved', is_fake=False).count()
    overall_rate = round(total_resolved / total_complaints * 100, 1) if total_complaints > 0 else 0

    return render_template('leaderboard/index.html',
                           top_citizens=top_citizens,
                           citizen_complaint_counts=citizen_complaint_counts,
                           ward_stats=ward_stats,
                           total_complaints=total_complaints,
                           total_resolved=total_resolved,
                           overall_rate=overall_rate)
