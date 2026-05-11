from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class Collector(UserMixin, db.Model):
    __tablename__ = 'collectors'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    phone = db.Column(db.String(15), nullable=True)
    ward = db.Column(db.String(100), nullable=True)
    employee_id = db.Column(db.String(50), unique=True, nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='collector')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)

    assigned_complaints = db.relationship('Complaint', backref='assigned_collector',
                                           lazy=True, foreign_keys='Complaint.collector_id')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_id(self):
        return f"collector:{self.id}"

    @property
    def total_assigned(self):
        return len(self.assigned_complaints)

    @property
    def total_resolved(self):
        return sum(1 for c in self.assigned_complaints if c.status == 'Resolved')

    def __repr__(self):
        return f'<Collector {self.employee_id}>'
