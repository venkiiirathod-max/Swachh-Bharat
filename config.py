import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'sbwt-secret-key-2024-swachh-bharat')
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'instance', 'swachh.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    COMPLAINT_UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads', 'complaints')
    PROOF_UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads', 'proofs')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    WTF_CSRF_ENABLED = True

    WARDS = [
        'Ward 1 - Devaraja', 'Ward 2 - Krishnaraja', 'Ward 3 - Chamaraja',
        'Ward 4 - Narasimharaja', 'Ward 5 - Jayalakshmipuram',
        'Ward 6 - Kuvempunagar', 'Ward 7 - Vidyaranyapuram',
        'Ward 8 - Hebbal', 'Ward 9 - Rajivnagar', 'Ward 10 - Bogadi'
    ]

    WASTE_CATEGORIES = [
        'Plastic Waste', 'Organic Waste', 'Construction Debris',
        'Electronic Waste', 'Hazardous Waste', 'Mixed Waste',
        'Biomedical Waste', 'Industrial Waste'
    ]

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
