# ⏱ Procrastination Detector
### AI-Powered Productivity Tracking System

![Python](https://img.shields.io/badge/Python-3.10+-blue) ![Flask](https://img.shields.io/badge/Flask-3.0-green) ![MySQL](https://img.shields.io/badge/MySQL-8.0-orange) ![scikit-learn](https://img.shields.io/badge/scikit--learn-1.4-red) ![pandas](https://img.shields.io/badge/pandas-2.2-purple)

A full-stack, production-level web application that tracks user tasks, detects procrastination patterns using data analytics, and predicts productivity levels using a Machine Learning model.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 🔐 Authentication | Secure signup/login with bcrypt password hashing + session management |
| 📋 Task Management | Add, edit, delete tasks with category, priority, deadline, time_spent |
| 📂 CSV Import/Export | Upload bulk tasks via CSV, export all tasks anytime |
| 📊 Analytics Dashboard | Real-time charts — category scores, status breakdown, weekly trends |
| 🤖 ML Prediction | Random Forest Classifier predicts productivity: High / Medium / Low |
| 💡 Smart Feedback | Personalised rule-based + ML-driven improvement suggestions |
| 📝 Activity Logs | All user actions logged to database and displayed |
| 💾 MySQL Database | Full persistence — users, tasks, logs stored in MySQL via SQLAlchemy ORM |

---

## 🗂 Project Structure

```
procrastination-pro/
├── app.py                        # Main Flask entry point
├── requirements.txt
├── .env.example                  # Environment variables template
├── README.md
│
├── backend/
│   ├── extensions.py             # Shared Flask extensions (db, bcrypt)
│   ├── config/
│   │   └── settings.py           # App configuration
│   ├── models/
│   │   └── models.py             # SQLAlchemy ORM models
│   ├── routes/
│   │   ├── auth.py               # Authentication Blueprint
│   │   ├── tasks.py              # Task management Blueprint
│   │   └── analytics.py         # Analytics & ML Blueprint
│   ├── services/
│   │   ├── analytics.py          # Core analysis engine + ML model
│   │   └── logger.py             # Logging setup
│   └── logs/
│       └── app.log               # Auto-generated log file
│
├── frontend/
│   └── index.html                # Full single-page frontend
│
└── database/
    └── schema.sql                # MySQL schema + dummy data
```

---

## 🛠 Tech Stack

**Backend:** Python 3.10+, Flask 3.0, Flask-SQLAlchemy, Flask-Bcrypt  
**Database:** MySQL 8.0 + SQLAlchemy ORM + PyMySQL  
**Data Analytics:** pandas 2.2, numpy  
**Machine Learning:** scikit-learn (Random Forest Classifier)  
**Frontend:** HTML5, CSS3, JavaScript (Vanilla), Chart.js  
**Security:** bcrypt password hashing, session-based auth, .env secrets  
**Logging:** Python logging module with rotating file handler  

---

## ⚙️ Setup Instructions (VS Code + MySQL)

### Step 1 — Clone / Download the project
```bash
cd your-folder
```

### Step 2 — Set up MySQL Database
1. Open **MySQL Workbench 8.0**
2. Connect to your local server
3. Open `database/schema.sql`
4. Run the script (Ctrl+Shift+Enter)
5. Database `procrastination_db` will be created

### Step 3 — Configure Environment Variables
```bash
cp .env.example .env
```
Open `.env` and update:
```
DB_PASSWORD=your_mysql_password
SECRET_KEY=any-random-secret-string
```

### Step 4 — Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 5 — Run the Application
```bash
python app.py
```

### Step 6 — Open in Browser
```
http://localhost:5000
```

---

## 📊 Procrastination Score Formula

```
Score = (Late Ratio × 0.6 + Normalised Avg Delay × 0.4) × 100
```

| Score Range | Level |
|---|---|
| 0 – 39 | ✅ Good Discipline |
| 40 – 69 | ⚠️ Moderate Procrastinator |
| 70 – 100 | 🚨 High Procrastinator |

---

## 🤖 ML Model Details

- **Algorithm:** Random Forest Classifier (scikit-learn)
- **Features Used:** completion_rate, avg_time_spent, late_ratio, avg_delay_days, total_tasks
- **Output:** High / Medium / Low productivity label + confidence %
- **Training:** Synthetic baseline data calibrated to real productivity benchmarks

---

## 📄 CSV Format

```csv
task_name,deadline,category,priority,status,time_spent,completed_on
Write report,2024-03-10,Work,High,Completed,3.5,2024-03-09
Study Python,2024-03-15,Learning,Medium,Pending,0,
```

---

## 🔗 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/signup` | Register new user |
| POST | `/api/auth/login` | Login |
| POST | `/api/auth/logout` | Logout |
| GET | `/api/tasks/` | Get all tasks |
| POST | `/api/tasks/` | Add new task |
| PUT | `/api/tasks/:id` | Update task |
| DELETE | `/api/tasks/:id` | Delete task |
| POST | `/api/tasks/upload-csv` | Bulk import CSV |
| GET | `/api/tasks/export` | Export tasks as CSV |
| GET | `/api/tasks/logs` | Get activity logs |
| GET | `/api/analytics/dashboard` | Full analysis + ML + feedback |

---

## 👨‍💻 Author
Built as a Master's level portfolio project demonstrating full-stack development, data analytics, and machine learning integration.
