from app import db
from datetime import datetime

class Report(db.Model):
    __tablename__ = 'reports'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    report_type = db.Column(db.String(50), nullable=False)  # daily, monthly, ward
    ward = db.Column(db.String(100), nullable=True)
    generated_by = db.Column(db.Integer, db.ForeignKey('admins.id'), nullable=True)
    file_path = db.Column(db.String(255), nullable=True)
    total_complaints = db.Column(db.Integer, default=0)
    resolved_count = db.Column(db.Integer, default=0)
    pending_count = db.Column(db.Integer, default=0)
    in_progress_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    period_start = db.Column(db.DateTime, nullable=True)
    period_end = db.Column(db.DateTime, nullable=True)

    def __repr__(self):
        return f'<Report {self.title}>'
