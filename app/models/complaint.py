from app import db
from datetime import datetime

class Complaint(db.Model):
    __tablename__ = 'complaints'

    id = db.Column(db.Integer, primary_key=True)
    complaint_no = db.Column(db.String(20), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    collector_id = db.Column(db.Integer, db.ForeignKey('collectors.id'), nullable=True)

    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(100), nullable=False)
    ward = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)

    photo = db.Column(db.String(255), nullable=True)
    proof_photo = db.Column(db.String(255), nullable=True)

    status = db.Column(db.String(50), default='Pending')
    priority = db.Column(db.String(20), default='Medium')
    resolution_notes = db.Column(db.Text, nullable=True)
    is_fake = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = db.Column(db.DateTime, nullable=True)

    STATUS_PENDING = 'Pending'
    STATUS_IN_PROGRESS = 'In Progress'
    STATUS_RESOLVED = 'Resolved'
    STATUS_REJECTED = 'Rejected'

    @property
    def status_color(self):
        colors = {
            'Pending': 'warning',
            'In Progress': 'info',
            'Resolved': 'success',
            'Rejected': 'danger'
        }
        return colors.get(self.status, 'secondary')

    @property
    def map_pin_color(self):
        colors = {
            'Pending': 'red',
            'In Progress': 'orange',
            'Resolved': 'green',
            'Rejected': 'gray'
        }
        return colors.get(self.status, 'blue')

    @property
    def resolution_time_days(self):
        if self.resolved_at:
            delta = self.resolved_at - self.created_at
            return delta.days
        return None

    def generate_complaint_no(self):
        from datetime import datetime
        ts = datetime.utcnow().strftime('%Y%m%d%H%M%S')
        self.complaint_no = f'SBM{ts}{self.id or 0:04d}'

    def __repr__(self):
        return f'<Complaint {self.complaint_no}>'
