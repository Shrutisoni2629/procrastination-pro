"""
models/models.py
────────────────
SQLAlchemy ORM models for Users, Tasks, and ActivityLogs.
"""

from datetime import datetime
from extensions import db


class User(db.Model):
    __tablename__ = "users"

    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(100), nullable=False)
    email         = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    last_login    = db.Column(db.DateTime, nullable=True)

    tasks         = db.relationship("Task", backref="user", lazy=True, cascade="all, delete-orphan")
    logs          = db.relationship("ActivityLog", backref="user", lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email}


class Task(db.Model):
    __tablename__ = "tasks"

    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    task_name    = db.Column(db.String(200), nullable=False)
    category     = db.Column(db.String(50), default="General")
    priority     = db.Column(db.Enum("High", "Medium", "Low"), default="Medium")
    status       = db.Column(db.Enum("Pending", "In Progress", "Completed", "Rescheduled"), default="Pending")
    deadline     = db.Column(db.Date, nullable=True)
    assigned_on  = db.Column(db.Date, default=datetime.utcnow)
    completed_on = db.Column(db.Date, nullable=True)
    time_spent   = db.Column(db.Float, default=0.0)
    notes        = db.Column(db.Text, nullable=True)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def is_late(self):
        from datetime import date
        if self.status == "Completed" and self.completed_on and self.deadline:
            return self.completed_on > self.deadline
        if self.status != "Completed" and self.deadline:
            return date.today() > self.deadline
        return False

    @property
    def days_delayed(self):
        from datetime import date
        if not self.deadline:
            return 0
        ref = self.completed_on if self.completed_on else date.today()
        delta = (ref - self.deadline).days
        return max(delta, 0)

    def to_dict(self):
        return {
            "id":           self.id,
            "task_name":    self.task_name,
            "category":     self.category,
            "priority":     self.priority,
            "status":       self.status,
            "deadline":     self.deadline.isoformat() if self.deadline else None,
            "assigned_on":  self.assigned_on.isoformat() if self.assigned_on else None,
            "completed_on": self.completed_on.isoformat() if self.completed_on else None,
            "time_spent":   self.time_spent,
            "notes":        self.notes,
            "is_late":      self.is_late,
            "days_delayed": self.days_delayed,
        }


class ActivityLog(db.Model):
    __tablename__ = "activity_logs"

    id        = db.Column(db.Integer, primary_key=True)
    user_id   = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    action    = db.Column(db.String(200), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "action":    self.action,
            "timestamp": self.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        }
