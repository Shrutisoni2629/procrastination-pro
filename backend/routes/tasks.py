"""
routes/tasks.py
───────────────
Task management Blueprint — CRUD + CSV upload.
All data persisted to MySQL via SQLAlchemy.
"""

import csv
import io
from datetime import datetime, date

from flask import Blueprint, request, jsonify, session, Response
from extensions import db
from models.models import Task, ActivityLog
from services.logger import log_activity

tasks_bp = Blueprint("tasks", __name__, url_prefix="/api/tasks")


def _require_auth():
    user_id = session.get("user_id")
    if not user_id:
        return None, jsonify({"error": "Authentication required"}), 401
    return user_id, None, None


def _parse_date(s):
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


# ── GET all tasks ─────────────────────────────────────────────
@tasks_bp.route("/", methods=["GET"])
def get_tasks():
    user_id, err, code = _require_auth()
    if err:
        return err, code

    tasks = Task.query.filter_by(user_id=user_id).order_by(Task.created_at.desc()).all()
    return jsonify({"tasks": [t.to_dict() for t in tasks], "total": len(tasks)})


# ── ADD task ─────────────────────────────────────────────────
@tasks_bp.route("/", methods=["POST"])
def add_task():
    user_id, err, code = _require_auth()
    if err:
        return err, code

    data = request.get_json()
    if not data.get("task_name") or not data.get("deadline"):
        return jsonify({"error": "Task name and deadline are required"}), 400

    task = Task(
        user_id      = user_id,
        task_name    = data["task_name"].strip(),
        category     = data.get("category", "General"),
        priority     = data.get("priority", "Medium"),
        status       = data.get("status", "Pending"),
        deadline     = _parse_date(data.get("deadline")),
        assigned_on  = _parse_date(data.get("assigned_on")) or date.today(),
        completed_on = _parse_date(data.get("completed_on")),
        time_spent   = float(data.get("time_spent", 0)),
        notes        = data.get("notes", ""),
    )
    db.session.add(task)
    db.session.commit()
    log_activity(db, ActivityLog, user_id, f"Added task: {task.task_name}")
    return jsonify({"message": "Task added!", "task": task.to_dict()}), 201


# ── UPDATE task ──────────────────────────────────────────────
@tasks_bp.route("/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    user_id, err, code = _require_auth()
    if err:
        return err, code

    task = Task.query.filter_by(id=task_id, user_id=user_id).first()
    if not task:
        return jsonify({"error": "Task not found"}), 404

    data = request.get_json()
    for field in ["task_name", "category", "priority", "status", "notes"]:
        if field in data:
            setattr(task, field, data[field])
    for date_field in ["deadline", "assigned_on", "completed_on"]:
        if date_field in data:
            setattr(task, date_field, _parse_date(data[date_field]))
    if "time_spent" in data:
        task.time_spent = float(data["time_spent"])

    db.session.commit()
    log_activity(db, ActivityLog, user_id, f"Updated task: {task.task_name}")
    return jsonify({"message": "Task updated!", "task": task.to_dict()})


# ── DELETE task ──────────────────────────────────────────────
@tasks_bp.route("/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    user_id, err, code = _require_auth()
    if err:
        return err, code

    task = Task.query.filter_by(id=task_id, user_id=user_id).first()
    if not task:
        return jsonify({"error": "Task not found"}), 404

    name = task.task_name
    db.session.delete(task)
    db.session.commit()
    log_activity(db, ActivityLog, user_id, f"Deleted task: {name}")
    return jsonify({"message": "Task deleted!"})


# ── UPLOAD CSV ───────────────────────────────────────────────
@tasks_bp.route("/upload-csv", methods=["POST"])
def upload_csv():
    user_id, err, code = _require_auth()
    if err:
        return err, code

    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    f       = request.files["file"]
    content = f.read().decode("utf-8")

    try:
        reader = csv.DictReader(io.StringIO(content.strip()))
        fields = [h.strip().lower().replace(" ", "_") for h in (reader.fieldnames or [])]

        if "deadline" not in fields and "due_date" not in fields:
            return jsonify({"error": "CSV must have a 'deadline' or 'due_date' column"}), 400

        added = 0
        for row in reader:
            norm = {k.strip().lower().replace(" ", "_"): (v or "").strip() for k, v in row.items()}
            dl   = _parse_date(norm.get("deadline") or norm.get("due_date"))
            if not dl:
                continue
            task = Task(
                user_id      = user_id,
                task_name    = norm.get("task_name") or norm.get("task", f"Task {added+1}"),
                category     = norm.get("category", "General"),
                priority     = norm.get("priority", "Medium"),
                status       = norm.get("status", "Pending"),
                deadline     = dl,
                assigned_on  = _parse_date(norm.get("assigned_on") or norm.get("assigned_date")) or date.today(),
                completed_on = _parse_date(norm.get("completed_on") or norm.get("completed_date")),
                time_spent   = float(norm.get("time_spent", 0) or 0),
                notes        = norm.get("notes", ""),
            )
            db.session.add(task)
            added += 1

        db.session.commit()
        log_activity(db, ActivityLog, user_id, f"Imported {added} tasks via CSV")
        return jsonify({"message": f"Successfully imported {added} tasks!", "added": added})

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# ── EXPORT CSV ───────────────────────────────────────────────
@tasks_bp.route("/export", methods=["GET"])
def export_csv():
    user_id, err, code = _require_auth()
    if err:
        return err, code

    tasks  = Task.query.filter_by(user_id=user_id).all()
    output = io.StringIO()
    fields = ["id","task_name","category","priority","status","deadline",
              "assigned_on","completed_on","time_spent","notes"]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for t in tasks:
        writer.writerow({f: getattr(t, f, "") for f in fields})

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=my_tasks.csv"}
    )


# ── ACTIVITY LOGS ────────────────────────────────────────────
@tasks_bp.route("/logs", methods=["GET"])
def get_logs():
    user_id, err, code = _require_auth()
    if err:
        return err, code

    logs = ActivityLog.query.filter_by(user_id=user_id)\
              .order_by(ActivityLog.timestamp.desc()).limit(20).all()
    return jsonify({"logs": [l.to_dict() for l in logs]})
