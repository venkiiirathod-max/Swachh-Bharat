from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    phone = db.Column(db.String(15), nullable=True)
    ward = db.Column(db.String(100), nullable=True)
    address = db.Column(db.String(255), nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='citizen')
    is_active = db.Column(db.Boolean, default=True)
    profile_pic = db.Column(db.String(255), default='default_user.png')
    points = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)

    complaints = db.relationship('Complaint', backref='citizen', lazy=True,
                                  foreign_keys='Complaint.user_id')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_id(self):
        return f"user:{self.id}"

    @property
    def total_complaints(self):
        return len(self.complaints)

    @property
    def resolved_complaints(self):
        return sum(1 for c in self.complaints if c.status == 'Resolved')

    def __repr__(self):
        return f'<User {self.email}>'

@login_manager.user_loader
def load_user(user_id):
    if user_id.startswith('user:'):
        return User.query.get(int(user_id[5:]))
    elif user_id.startswith('admin:'):
        from app.models.admin import Admin
        return Admin.query.get(int(user_id[6:]))
    elif user_id.startswith('collector:'):
        from app.models.collector import Collector
        return Collector.query.get(int(user_id[10:]))
    return None
