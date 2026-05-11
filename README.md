<<<<<<< HEAD
# 🌿 Swachh Bharat Waste Tracker

> A full-stack citizen complaint management system under **Swachh Bharat Mission 2.0**  
> Built with Python Flask, SQLite, Folium Maps, Bootstrap 5, Chart.js

---

## 📋 Project Abstract

Swachh Bharat Waste Tracker (SBWT) is a web-based platform that enables citizens to report illegal dumping and unclean spots with photo evidence and automatic GPS geo-tagging. The system provides real-time Folium maps with color-coded complaint pins, ward-level leaderboards, admin analytics dashboards, and garbage collector management — all under the Swachh Bharat Mission 2.0 framework for Mysuru Municipal Corporation.

---

## 🗂️ Project Structure

```
swachh_bharat_waste_tracker/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py              # Citizen model + login_manager
│   │   ├── admin.py             # Admin model
│   │   ├── collector.py         # Collector model
│   │   ├── complaint.py         # Complaint model
│   │   └── report.py            # Report model
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── main.py              # Landing + dashboard redirect
│   │   ├── auth.py              # Login / Register / Logout
│   │   ├── citizen.py           # Citizen module
│   │   ├── admin.py             # Admin module
│   │   ├── collector.py         # Collector module
│   │   ├── map_view.py          # Folium map
│   │   ├── leaderboard.py       # Ward leaderboard
│   │   └── reports.py           # PDF report generation
│   └── utils/
│       ├── __init__.py
│       ├── helpers.py           # File upload, ward stats, etc.
│       └── decorators.py        # Role-based access decorators
├── static/
│   ├── css/main.css             # Full custom CSS (Swachh Bharat theme)
│   ├── js/main.js               # Utility JS
│   └── images/                  # Static assets
├── templates/
│   ├── shared/
│   │   ├── base.html            # Master layout
│   │   └── sidebar_admin.html   # Admin sidebar
│   ├── auth/                    # login.html, register.html
│   ├── citizen/                 # dashboard, new_complaint, history, detail, profile
│   ├── admin/                   # dashboard, complaints, detail, analytics, collectors
│   ├── collector/               # dashboard, complaints, detail, profile
│   ├── map/                     # map.html (Folium embed)
│   ├── leaderboard/             # index.html
│   ├── reports/                 # index.html
│   └── index.html               # Public landing page
├── uploads/
│   ├── complaints/              # Citizen uploaded photos
│   └── proofs/                  # Collector cleanup proofs
├── instance/
│   └── swachh.db                # SQLite database (auto-created)
├── config.py
├── run.py                       # Entry point + DB seeding
├── wsgi.py                      # Production WSGI entry
├── Procfile                     # Render/Railway deployment
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 Quick Start (Local)

### 1. Clone / Extract Project

```bash
git clone https://github.com/yourusername/swachh-bharat-waste-tracker.git
cd swachh-bharat-waste-tracker
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Application

```bash
python run.py
```

The app will:
- Create `instance/swachh.db` automatically
- Seed 15 demo complaints + 3 users
- Start at `http://127.0.0.1:5000`

---

## 🔑 Demo Credentials

| Role      | Email                  | Password       |
|-----------|------------------------|----------------|
| Admin     | admin@sbwt.in          | admin123       |
| Citizen   | citizen@sbwt.in        | citizen123     |
| Collector | collector@sbwt.in      | collector123   |

---

## 🗄️ Database Schema (ER Diagram)

```
USERS
├── id (PK)
├── name, email (UNIQUE), phone
├── ward, address
├── password_hash
├── role = 'citizen'
├── points, is_active
└── created_at, last_login

ADMINS
├── id (PK)
├── name, email (UNIQUE)
├── password_hash
├── designation, department
├── role = 'admin', is_active
└── created_at, last_login

COLLECTORS
├── id (PK)
├── name, email (UNIQUE), phone
├── ward, employee_id (UNIQUE)
├── password_hash
├── role = 'collector', is_active
└── created_at, last_login

COMPLAINTS
├── id (PK)
├── complaint_no (UNIQUE)
├── user_id (FK → users.id)
├── collector_id (FK → collectors.id, nullable)
├── title, description
├── category, ward, address
├── latitude, longitude
├── photo, proof_photo
├── status [Pending|In Progress|Resolved|Rejected]
├── priority [Low|Medium|High|Critical]
├── resolution_notes, is_fake
└── created_at, updated_at, resolved_at

REPORTS
├── id (PK)
├── title, report_type [daily|weekly|monthly]
├── ward, generated_by (FK → admins.id)
├── file_path
├── total_complaints, resolved_count
├── pending_count, in_progress_count
├── period_start, period_end
└── created_at

Relationships:
  users     1 ─── * complaints  (user_id)
  collectors 1 ─── * complaints (collector_id)
  admins    1 ─── * reports     (generated_by)
```

---

## 🔄 DFD Level 0

```
                    ┌───────────────────────────────┐
  CITIZEN ─────────►│                               │──────► CITIZEN
  ADMIN   ─────────►│   SWACHH BHARAT WASTE TRACKER │──────► ADMIN
  COLLECTOR ───────►│          SYSTEM               │──────► COLLECTOR
                    └───────────────────────────────┘
                                  │
                                  ▼
                           [SQLite Database]
```

---

## 🔄 DFD Level 1

```
CITIZEN ──► [1.0 Register/Login]
               │
               ▼
            [2.0 File Complaint] ──► photo + GPS + category
               │
               ▼
            [3.0 Track Status]   ◄── Admin updates

ADMIN ────► [4.0 Admin Dashboard]
               │
               ├──► [4.1 View/Filter Complaints]
               ├──► [4.2 Update Status / Assign Collector]
               ├──► [4.3 Analytics & Charts]
               └──► [4.4 Generate PDF Reports]

COLLECTOR ► [5.0 View Assigned Complaints]
               │
               └──► [5.1 Update Status + Upload Proof]

PUBLIC ───► [6.0 Interactive Folium Map]
               │
               └──► [6.1 Leaderboard]
```

---

## 📦 Use Case Descriptions

| Use Case         | Actor     | Description |
|------------------|-----------|-------------|
| Register         | Citizen   | Create account with ward & address |
| Login            | All       | Role-based login (citizen/admin/collector) |
| File Complaint   | Citizen   | Upload photo + GPS + category + description |
| Track Complaint  | Citizen   | View status timeline & resolution notes |
| View Map         | Public    | Interactive Folium map with color-coded pins |
| View Leaderboard | Public    | Ward rankings & top citizen rankings |
| Manage Complaint | Admin     | Filter, update status, assign collector |
| Analytics        | Admin     | Charts, ward stats, category breakdown |
| Generate Report  | Admin     | Download daily/weekly/monthly PDF |
| Add Collector    | Admin     | Register new garbage collector |
| Update Cleanup   | Collector | Change status + upload cleanup proof |

---

## 📡 API Routes

| Method | Endpoint                          | Access    | Description |
|--------|-----------------------------------|-----------|-------------|
| GET    | /                                 | Public    | Landing page |
| GET    | /auth/login                       | Public    | Login page |
| POST   | /auth/login                       | Public    | Authenticate user |
| GET    | /auth/register                    | Public    | Register page |
| POST   | /auth/register                    | Public    | Create citizen account |
| GET    | /auth/logout                      | Auth      | Logout |
| GET    | /citizen/dashboard                | Citizen   | Citizen home |
| GET    | /citizen/complaint/new            | Citizen   | New complaint form |
| POST   | /citizen/complaint/new            | Citizen   | Submit complaint |
| GET    | /citizen/complaint/<id>           | Citizen   | Complaint detail |
| GET    | /citizen/history                  | Citizen   | Complaint history |
| GET    | /citizen/profile                  | Citizen   | Profile page |
| POST   | /citizen/profile                  | Citizen   | Update profile |
| GET    | /admin/dashboard                  | Admin     | Admin home |
| GET    | /admin/complaints                 | Admin     | All complaints (filter) |
| GET    | /admin/complaint/<id>             | Admin     | Complaint detail |
| POST   | /admin/complaint/<id>             | Admin     | Update/delete complaint |
| GET    | /admin/analytics                  | Admin     | Analytics page |
| GET    | /admin/collectors                 | Admin     | Collector list |
| GET    | /admin/collector/add              | Admin     | Add collector form |
| POST   | /admin/collector/add              | Admin     | Save new collector |
| GET    | /admin/api/complaints/stats       | Admin     | JSON stats for badge |
| GET    | /collector/dashboard              | Collector | Collector home |
| GET    | /collector/complaints             | Collector | Assigned complaints |
| GET    | /collector/complaint/<id>         | Collector | Complaint detail |
| POST   | /collector/complaint/<id>         | Collector | Update status + proof |
| GET    | /map/                             | Public    | Live Folium map |
| GET    | /map/api/complaints               | Public    | GeoJSON data |
| GET    | /leaderboard/                     | Public    | Leaderboard |
| GET    | /reports/                         | Admin     | Report list |
| POST   | /reports/generate                 | Admin     | Generate & download PDF |

---

## ☁️ Deployment

### Option A — Render.com (Free Tier)

1. Push project to GitHub
2. Go to [render.com](https://render.com) → New → Web Service
3. Connect your GitHub repo
4. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn run:app --bind 0.0.0.0:$PORT`
   - **Environment:** Python 3
5. Add Environment Variable: `SECRET_KEY=your-secret-key-here`
6. Click **Deploy**

> ⚠️ Render free tier has ephemeral disk — uploads reset on restart.  
> For production, use **Render Disk** or **Cloudinary** for file storage.

---

### Option B — Railway.app

1. Push project to GitHub
2. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
3. Select repo
4. Add variables:
   - `SECRET_KEY=your-secret-key`
   - `PORT=5000`
5. Railway auto-detects `Procfile` and deploys

---

### Option C — PythonAnywhere (Free)

```bash
# In PythonAnywhere bash console:
git clone https://github.com/yourusername/swachh-bharat-waste-tracker.git
cd swachh-bharat-waste-tracker
pip3 install -r requirements.txt --user
python run.py  # seeds DB
```

In **Web** tab:
- Source code: `/home/yourusername/swachh-bharat-waste-tracker`
- Working dir: `/home/yourusername/swachh-bharat-waste-tracker`
- WSGI file: point to `wsgi.py`
- Virtual env: (optional)

---

## 📤 GitHub Upload Steps

```bash
# 1. Initialize git in project folder
cd swachh_bharat_waste_tracker
git init

# 2. Add all files
git add .

# 3. First commit
git commit -m "🌿 Initial commit: Swachh Bharat Waste Tracker v1.0"

# 4. Create repo on GitHub (github.com → New Repository)
#    Name: swachh-bharat-waste-tracker
#    Visibility: Public/Private
#    Do NOT initialize with README (we have one)

# 5. Link remote
git remote add origin https://github.com/yourusername/swachh-bharat-waste-tracker.git

# 6. Push
git branch -M main
git push -u origin main
```

---

## 🧪 Test Cases

| TC# | Module   | Test                         | Input                          | Expected Output             |
|-----|----------|------------------------------|--------------------------------|-----------------------------|
| 1   | Auth     | Valid citizen login          | citizen@sbwt.in / citizen123   | Redirect to citizen dashboard |
| 2   | Auth     | Invalid credentials          | wrong@email.com / pass         | Flash "Invalid credentials" |
| 3   | Auth     | Duplicate registration       | Existing email                 | Flash "Email already registered" |
| 4   | Citizen  | File complaint (all fields)  | All required fields            | Complaint created, redirect |
| 5   | Citizen  | File complaint (missing ward)| Ward empty                     | Validation error shown |
| 6   | Citizen  | GPS capture                  | Click "Get GPS" button         | Lat/Lon fields populated |
| 7   | Citizen  | Photo upload                 | Valid JPG file                 | Preview shown, stored |
| 8   | Admin    | Filter by ward               | Select Ward 1                  | Only Ward 1 complaints shown |
| 9   | Admin    | Update status to Resolved    | Status = Resolved, notes added | Complaint resolved, timestamp set |
| 10  | Admin    | Mark complaint as fake       | Click "Mark Fake"              | Complaint removed from public view |
| 11  | Admin    | Delete complaint             | Click Delete + confirm         | Complaint permanently deleted |
| 12  | Admin    | Add collector                | Valid collector details         | Collector created, can login |
| 13  | Collector| View assigned complaints     | Collector login                | Only own assignments shown |
| 14  | Collector| Update to In Progress        | Status change + notes          | Status updated with timestamp |
| 15  | Collector| Upload cleanup proof         | Valid image                    | Proof stored, visible to admin |
| 16  | Map      | Load Folium map              | Visit /map/                    | Map renders with pins |
| 17  | Map      | Pin colors                   | Map loads                      | Pending=red, Resolved=green |
| 18  | LB       | Ward rankings                | Visit /leaderboard/            | Wards sorted by resolution rate |
| 19  | Reports  | Generate daily PDF           | Select Daily + click Generate  | PDF downloads successfully |
| 20  | Security | Admin route without login    | Visit /admin/dashboard         | Redirect to login |

---

## 🎓 Viva Questions & Answers

**Q1. What is the tech stack used in this project?**  
A: Python Flask (backend), SQLite3 (database), Flask-SQLAlchemy (ORM), Flask-Login (auth), Folium (maps), Bootstrap 5 (UI), Chart.js (charts), Jinja2 (templates), ReportLab (PDF).

**Q2. What is Flask Blueprint and why did you use it?**  
A: Flask Blueprints are a way to organize a large application into smaller, reusable modules. We used them to separate concerns — `auth_bp`, `citizen_bp`, `admin_bp`, `collector_bp`, `map_bp`, `leaderboard_bp`, and `reports_bp` each handle their own routes independently.

**Q3. How is role-based access control implemented?**  
A: Using custom decorators (`@admin_required`, `@citizen_required`, `@collector_required`) that check `current_user.role` after Flask-Login authentication. Each blueprint's routes are protected accordingly.

**Q4. How does GPS geo-tagging work in this system?**  
A: On the citizen complaint form, JavaScript's `navigator.geolocation.getCurrentPosition()` API captures the device's GPS coordinates (latitude/longitude) and populates hidden form fields. These are stored in the `complaints` table and rendered as Folium map pins.

**Q5. How does Folium render the interactive map?**  
A: Folium is a Python library wrapping Leaflet.js. In `map_view.py`, we query all non-fake complaints with coordinates, create `folium.Marker()` objects with color-coded icons (red=Pending, orange=In Progress, green=Resolved) and popups, then embed the rendered HTML into the Jinja2 template using `m._repr_html_()`.

**Q6. How are passwords stored securely?**  
A: Using Werkzeug's `generate_password_hash()` (PBKDF2-SHA256 by default). Plain-text passwords are never stored. Login verification uses `check_password_hash()`.

**Q7. Explain the complaint lifecycle.**  
A: Citizen files complaint → Status: *Pending* → Admin reviews and assigns to Collector → Status: *In Progress* → Collector visits site, cleans, uploads proof → Status: *Resolved* → Citizen gets notified via status update; points awarded.

**Q8. How is the leaderboard score calculated?**  
A: Ward resolution rate = (Resolved complaints / Total complaints) × 100. Citizens are ranked by accumulated points (10 pts per complaint filed, 20 pts when their complaint is resolved). Queries use SQLAlchemy's `func.count()` grouped by user.

**Q9. How are PDF reports generated?**  
A: Using the ReportLab library. The `generate_pdf_report()` function creates a `SimpleDocTemplate`, adds styled `Table` objects with complaint data, a summary stats row, and returns a `BytesIO` buffer served with `send_file()` as a PDF attachment.

**Q10. What is Flask-SQLAlchemy's `backref`?**  
A: `backref` creates a reverse relationship automatically. For example, `db.relationship('Complaint', backref='citizen')` on the User model allows `complaint.citizen` to access the citizen who filed it, without explicitly defining the reverse in the Complaint model.

**Q11. How would you scale this to handle 1 million complaints?**  
A: Migrate from SQLite to PostgreSQL, add Redis caching for leaderboard/map data, use Celery for async PDF generation, implement Elasticsearch for complaint search, use S3/Cloudinary for file storage, and deploy on Kubernetes with load balancers.

**Q12. What are the security measures implemented?**  
A: CSRF protection via Flask-WTF, password hashing (PBKDF2), session management via Flask-Login, role-based route decorators, file type validation on uploads, `is_fake` flag to filter spam, `is_active` flag for account suspension, and SQLAlchemy parameterized queries preventing SQL injection.

---

## 🔭 Future Enhancements

1. **Mobile App** — React Native / Flutter app with push notifications
2. **AI Classification** — Auto-classify waste category from uploaded photo using TensorFlow/ResNet
3. **SMS Alerts** — Twilio SMS notifications on status change
4. **Email Notifications** — Flask-Mail for complaint updates
5. **Payment Integration** — Incentivize citizen reporters with UPI wallet credits
6. **Multi-City Support** — Tenant architecture for multiple municipal corporations
7. **Live Chat** — Citizen-admin messaging per complaint
8. **Heatmap Analytics** — Density heatmaps of complaint hotspots
9. **QR Code Bins** — QR codes on bins that auto-populate ward/location
10. **API for Third Parties** — REST API for integration with SBM Urban portal
11. **PostgreSQL Migration** — For production-scale data
12. **Offline Mode** — PWA service worker for offline complaint filing
13. **Two-Factor Auth** — OTP via mobile for admin/collector login

---

## 📊 Synopsis

**Title:** Swachh Bharat Waste Tracker  
**Domain:** Web Application / Civic Tech / Environmental Management  
**Platform:** Python Flask + SQLite  
**Duration:** 7 Weeks  

**Problem Statement:**  
India generates 62 million metric tons of municipal solid waste annually. Traditional complaint hotlines lack photo evidence, GPS, and real-time tracking, resulting in 30–40% unresolved cases. Citizens have no accountability mechanism and no visibility into resolution progress.

**Proposed Solution:**  
A three-tier web platform (Citizen / Admin / Collector) enabling photo-based geo-tagged complaint filing, interactive Folium map visualization, admin analytics, garbage collector workflow, PDF reporting, and a gamified ward leaderboard — bringing transparency and accountability to urban waste management under SBM 2.0.

**Expected Outcomes:**  
- 90% accurate geo-mapping via mobile GPS  
- 80% complaint resolution rate (vs. 60% manual)  
- Real-time ward accountability via leaderboard  
- Automated daily/monthly PDF reports for municipal records  

---

*Built with ❤️ for a Cleaner, Greener India 🇮🇳*
=======
# Swachh-Bharat
python flask project
>>>>>>> 9a8bb96a0475c2a063fe51ae943e1da91e18cade
