import os
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import current_app

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_file(file, folder):
    if file and allowed_file(file.filename):
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        upload_path = os.path.join(current_app.root_path, '..', folder)
        os.makedirs(upload_path, exist_ok=True)
        file.save(os.path.join(upload_path, filename))
        return filename
    return None

def generate_complaint_number():
    ts = datetime.utcnow().strftime('%Y%m%d%H%M%S')
    uid = uuid.uuid4().hex[:4].upper()
    return f'SBM{ts}{uid}'

def get_ward_stats():
    from app.models.complaint import Complaint
    from config import Config
    stats = []
    for ward in Config.WARDS:
        total = Complaint.query.filter_by(ward=ward, is_fake=False).count()
        resolved = Complaint.query.filter_by(ward=ward, status='Resolved', is_fake=False).count()
        pending = Complaint.query.filter_by(ward=ward, status='Pending', is_fake=False).count()
        rate = round((resolved / total * 100), 1) if total > 0 else 0
        stats.append({
            'ward': ward,
            'total': total,
            'resolved': resolved,
            'pending': pending,
            'rate': rate
        })
    stats.sort(key=lambda x: x['rate'], reverse=True)
    return stats

def get_category_stats():
    from app.models.complaint import Complaint
    from config import Config
    stats = []
    for cat in Config.WASTE_CATEGORIES:
        count = Complaint.query.filter_by(category=cat, is_fake=False).count()
        stats.append({'category': cat, 'count': count})
    return stats

def paginate_query(query, page, per_page=10):
    return query.paginate(page=page, per_page=per_page, error_out=False)
