from app import create_app, db
from app.models.user import User
from app.models.admin import Admin
from app.models.collector import Collector
from app.models.complaint import Complaint
from app.models.report import Report
from app.utils.helpers import generate_complaint_number
from datetime import datetime, timedelta
import random

app = create_app()

def seed_database():
    """Seed the database with demo data."""
    # Check if already seeded
    if Admin.query.first():
        return

    print("🌱 Seeding database with demo data...")

    # --- Admin ---
    admin = Admin(
        name='Suresh Kumar',
        email='admin@sbwt.in',
        designation='Municipal Commissioner',
        department='Mysuru City Corporation',
        role='admin',
        is_active=True
    )
    admin.set_password('admin123')
    db.session.add(admin)

    # --- Collectors ---
    collectors_data = [
        ('Ramesh Naik', 'collector@sbwt.in', '9876543210', 'Ward 1 - Devaraja', 'MMC2024001'),
        ('Sumalatha', 'sumalatha@sbwt.in', '9876543211', 'Ward 2 - Krishnaraja', 'MMC2024002'),
        ('Basavaraj', 'basavaraj@sbwt.in', '9876543212', 'Ward 3 - Chamaraja', 'MMC2024003'),
    ]
    collectors = []
    for name, email, phone, ward, empid in collectors_data:
        c = Collector(name=name, email=email, phone=phone, ward=ward,
                      employee_id=empid, role='collector', is_active=True)
        c.set_password('collector123')
        db.session.add(c)
        collectors.append(c)

    # --- Citizens ---
    citizens_data = [
        ('Priya Sharma', 'citizen@sbwt.in', '9845001234', 'Ward 1 - Devaraja', 'MG Road, Mysuru'),
        ('Ajay Patel', 'ajay@sbwt.in', '9845001235', 'Ward 2 - Krishnaraja', 'Saraswathipuram, Mysuru'),
        ('Kavitha Reddy', 'kavitha@sbwt.in', '9845001236', 'Ward 3 - Chamaraja', 'Jayanagar, Mysuru'),
        ('Mohammed Irfan', 'irfan@sbwt.in', '9845001237', 'Ward 4 - Narasimharaja', 'Nazarbad, Mysuru'),
        ('Sunita Gowda', 'sunita@sbwt.in', '9845001238', 'Ward 5 - Jayalakshmipuram', 'Vijayanagar, Mysuru'),
    ]
    citizens = []
    for name, email, phone, ward, address in citizens_data:
        u = User(name=name, email=email, phone=phone, ward=ward,
                 address=address, role='citizen', is_active=True,
                 points=random.randint(20, 200))
        u.set_password('citizen123')
        db.session.add(u)
        citizens.append(u)

    db.session.flush()

    # --- Complaints ---
    categories = [
        'Plastic Waste', 'Organic Waste', 'Construction Debris',
        'Electronic Waste', 'Hazardous Waste', 'Mixed Waste'
    ]
    wards = [
        'Ward 1 - Devaraja', 'Ward 2 - Krishnaraja', 'Ward 3 - Chamaraja',
        'Ward 4 - Narasimharaja', 'Ward 5 - Jayalakshmipuram',
        'Ward 6 - Kuvempunagar', 'Ward 7 - Vidyaranyapuram',
    ]
    statuses = ['Pending', 'Pending', 'In Progress', 'Resolved', 'Resolved']
    priorities = ['Low', 'Medium', 'Medium', 'High', 'Critical']
    locations = [
        (12.2958, 76.6394), (12.3051, 76.6551), (12.2871, 76.6219),
        (12.3122, 76.6478), (12.2789, 76.6312), (12.2934, 76.6123),
        (12.3201, 76.6589), (12.2654, 76.6445), (12.3089, 76.6267),
        (12.2812, 76.6534), (12.3167, 76.6198), (12.2978, 76.6712),
    ]
    titles = [
        'Illegal plastic dumping near park',
        'Overflowing garbage bin on main road',
        'Construction debris blocking footpath',
        'Open drain clogged with organic waste',
        'E-waste dumped near school premises',
        'Burning of mixed waste in open area',
        'Stagnant waste water near vegetable market',
        'Garbage heap near residential colony',
        'Hazardous chemicals dumped in drain',
        'Plastic bags littered after street fair',
        'Old mattresses dumped on roadside',
        'Food waste near temple premises',
        'Industrial waste dumped illegally',
        'Mixed waste near bus stand',
        'Expired medicines dumped in open',
    ]

    for i in range(15):
        citizen = random.choice(citizens)
        status = random.choice(statuses)
        lat, lon = random.choice(locations)
        lat += random.uniform(-0.005, 0.005)
        lon += random.uniform(-0.005, 0.005)
        days_ago = random.randint(0, 30)
        created = datetime.utcnow() - timedelta(days=days_ago)
        resolved_at = None
        if status == 'Resolved':
            resolved_at = created + timedelta(days=random.randint(1, 5))
            citizen.points += 20

        complaint = Complaint(
            complaint_no=f'SBM{created.strftime("%Y%m%d")}{i+1:04d}',
            user_id=citizen.id,
            collector_id=random.choice(collectors).id if status in ['In Progress', 'Resolved'] else None,
            title=titles[i % len(titles)],
            description=f'This is a detailed description of the waste issue. Residents have been complaining about this for several days. Immediate action is required to maintain the cleanliness of the area. The waste is causing hygiene concerns and attracting insects.',
            category=random.choice(categories),
            ward=random.choice(wards),
            address=f'{random.randint(1,99)}, Sample Street, Mysuru - 570{random.randint(10,29)}',
            latitude=round(lat, 6),
            longitude=round(lon, 6),
            status=status,
            priority=random.choice(priorities),
            resolution_notes='Waste collected and area cleaned.' if status == 'Resolved' else None,
            created_at=created,
            updated_at=created + timedelta(hours=random.randint(1, 12)),
            resolved_at=resolved_at,
        )
        db.session.add(complaint)

    db.session.commit()
    print("✅ Demo data seeded successfully!")
    print("=" * 50)
    print("  Admin:     admin@sbwt.in     / admin123")
    print("  Citizen:   citizen@sbwt.in   / citizen123")
    print("  Collector: collector@sbwt.in / collector123")
    print("=" * 50)

with app.app_context():
    db.create_all()
    seed_database()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
