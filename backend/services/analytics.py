"""
services/analytics.py
──────────────────────
Business logic for:
  - Procrastination score calculation
  - pandas-based data analytics
  - sklearn ML model for productivity prediction
  - Smart feedback generation
"""

import math
from datetime import date, datetime, timedelta
from collections import defaultdict

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import logging

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────
# 1. CORE SCORE CALCULATION
# ─────────────────────────────────────────────────────────────

def compute_procrastination_score(tasks: list) -> float:
    """
    Score = (late_ratio * 0.6 + normalised_avg_delay * 0.4) * 100
    Returns float 0–100.
    """
    if not tasks:
        return 0.0
    total     = len(tasks)
    late      = sum(1 for t in tasks if t.get("is_late"))
    avg_delay = sum(t.get("days_delayed", 0) for t in tasks) / total
    late_ratio      = late / total
    norm_delay      = min(avg_delay / 30, 1.0)
    return round((late_ratio * 0.6 + norm_delay * 0.4) * 100, 1)


# ─────────────────────────────────────────────────────────────
# 2. FULL ANALYTICS PIPELINE (pandas)
# ─────────────────────────────────────────────────────────────

def run_full_analysis(task_dicts: list) -> dict:
    """
    Accepts list of task dicts (from Task.to_dict()).
    Returns complete analytics payload used by the dashboard.
    """
    if not task_dicts:
        return _empty_analysis()

    df = pd.DataFrame(task_dicts)

    # ── Basic counts ──
    total      = len(df)
    completed  = int((df["status"] == "Completed").sum())
    pending    = int((df["status"] == "Pending").sum())
    in_prog    = int((df["status"] == "In Progress").sum())
    rescheduled = int((df["status"] == "Rescheduled").sum())
    late_count = int(df["is_late"].sum())

    comp_rate  = round(completed / total * 100, 1) if total else 0
    avg_delay  = round(df["days_delayed"].mean(), 1) if total else 0
    avg_time   = round(df["time_spent"].mean(), 1) if total else 0
    total_time = round(df["time_spent"].sum(), 1)

    score = compute_procrastination_score(task_dicts)

    # ── Category breakdown ──
    cat_groups = df.groupby("category")
    patterns   = []
    for cat, grp in cat_groups:
        n         = len(grp)
        c_late    = int(grp["is_late"].sum())
        c_comp    = int((grp["status"] == "Completed").sum())
        c_delay   = round(grp["days_delayed"].mean(), 1)
        c_time    = round(grp["time_spent"].mean(), 1)
        c_score   = compute_procrastination_score(grp.to_dict("records"))
        patterns.append({
            "category":    cat,
            "total":       n,
            "completed":   c_comp,
            "late":        c_late,
            "avg_delay":   c_delay,
            "avg_time":    c_time,
            "score":       c_score,
            "comp_rate":   round(c_comp / n * 100, 1),
        })
    patterns.sort(key=lambda x: x["score"], reverse=True)

    # ── Weekly trend (last 8 weeks) ──
    weekly = _compute_weekly(df)

    # ── Priority breakdown ──
    priority_counts = df["priority"].value_counts().to_dict()

    summary = {
        "total":        total,
        "completed":    completed,
        "pending":      pending,
        "in_progress":  in_prog,
        "rescheduled":  rescheduled,
        "late":         late_count,
        "comp_rate":    comp_rate,
        "avg_delay":    avg_delay,
        "avg_time":     avg_time,
        "total_time":   total_time,
        "score":        score,
        "worst_cat":    patterns[0]["category"]  if patterns else "N/A",
        "best_cat":     patterns[-1]["category"] if patterns else "N/A",
        "priority_counts": priority_counts,
    }

    return {
        "summary":  summary,
        "patterns": patterns,
        "weekly":   weekly,
        "tasks":    task_dicts,
    }


def _compute_weekly(df: pd.DataFrame) -> list:
    df = df.copy()
    df["ref_date"] = df["completed_on"].fillna(df["deadline"])
    df["ref_date"] = pd.to_datetime(df["ref_date"], errors="coerce")
    df = df.dropna(subset=["ref_date"])
    if df.empty:
        return []

    df["week"] = df["ref_date"].dt.to_period("W").apply(lambda r: r.start_time.date().isoformat())
    grouped    = df.groupby("week")

    rows = []
    for wk, grp in grouped:
        rows.append({
            "week":      wk,
            "completed": int((grp["status"] == "Completed").sum()),
            "late":      int(grp["is_late"].sum()),
            "avg_delay": round(grp["days_delayed"].mean(), 1),
        })
    return sorted(rows, key=lambda r: r["week"])[-8:]


def _empty_analysis() -> dict:
    return {
        "summary":  {"total": 0, "completed": 0, "pending": 0, "in_progress": 0,
                     "rescheduled": 0, "late": 0, "comp_rate": 0, "avg_delay": 0,
                     "avg_time": 0, "total_time": 0, "score": 0,
                     "worst_cat": "N/A", "best_cat": "N/A", "priority_counts": {}},
        "patterns": [],
        "weekly":   [],
        "tasks":    [],
    }


# ─────────────────────────────────────────────────────────────
# 3. ML MODEL — Productivity Prediction
# ─────────────────────────────────────────────────────────────

def predict_productivity(task_dicts: list) -> dict:
    """
    Uses RandomForestClassifier to predict productivity level.
    Labels: High / Medium / Low

    Features used:
      - completion_rate
      - avg_time_spent
      - late_ratio
      - avg_delay
      - total_tasks
    """
    if len(task_dicts) < 3:
        return {
            "level":       "Insufficient Data",
            "confidence":  0,
            "explanation": "Add at least 3 tasks to get a productivity prediction.",
            "features":    {},
        }

    df = pd.DataFrame(task_dicts)

    total     = len(df)
    comp_rate = (df["status"] == "Completed").sum() / total
    avg_time  = df["time_spent"].mean()
    late_ratio = df["is_late"].sum() / total
    avg_delay = df["days_delayed"].mean()

    # ── Synthetic training data ──────────────────────────────
    # (In a real project, this would be historical user data from DB)
    X_train = np.array([
        # comp_rate, avg_time, late_ratio, avg_delay, total
        [0.95, 2.5, 0.02, 0.1,  50],  # High
        [0.90, 2.0, 0.05, 0.5,  30],  # High
        [0.85, 3.0, 0.08, 0.8,  40],  # High
        [0.70, 2.0, 0.20, 2.0,  25],  # Medium
        [0.65, 1.5, 0.25, 3.0,  20],  # Medium
        [0.60, 1.8, 0.30, 4.0,  18],  # Medium
        [0.55, 1.0, 0.35, 5.0,  15],  # Medium
        [0.40, 0.8, 0.50, 8.0,  10],  # Low
        [0.30, 0.5, 0.60, 10.0, 8],   # Low
        [0.20, 0.3, 0.70, 15.0, 5],   # Low
        [0.10, 0.2, 0.85, 20.0, 3],   # Low
    ])
    y_train = ["High","High","High","Medium","Medium","Medium","Medium","Low","Low","Low","Low"]

    model = RandomForestClassifier(n_estimators=50, random_state=42)
    model.fit(X_train, y_train)

    X_user = np.array([[comp_rate, avg_time, late_ratio, avg_delay, total]])
    prediction  = model.predict(X_user)[0]
    proba       = model.predict_proba(X_user)[0]
    classes     = model.classes_
    confidence  = round(max(proba) * 100, 1)

    explanation = {
        "High":   "You complete tasks on time with good time management. Keep it up!",
        "Medium": "You complete most tasks but have some delays. Room to improve!",
        "Low":    "Many tasks are delayed or incomplete. Let's work on a better routine.",
    }.get(prediction, "")

    return {
        "level":      prediction,
        "confidence": confidence,
        "explanation": explanation,
        "features": {
            "completion_rate": round(comp_rate * 100, 1),
            "avg_time_spent":  round(avg_time, 2),
            "late_ratio":      round(late_ratio * 100, 1),
            "avg_delay_days":  round(avg_delay, 1),
            "total_tasks":     total,
        },
        "probabilities": {
            cls: round(p * 100, 1) for cls, p in zip(classes, proba)
        }
    }


# ─────────────────────────────────────────────────────────────
# 4. SMART FEEDBACK SYSTEM
# ─────────────────────────────────────────────────────────────

def generate_feedback(analysis: dict, ml_result: dict) -> list:
    """
    Generates personalised feedback cards based on analysis + ML prediction.
    Each card: { type, icon, title, message }
    """
    s        = analysis.get("summary", {})
    patterns = analysis.get("patterns", [])
    score    = s.get("score", 0)
    comp_r   = s.get("comp_rate", 0)
    avg_d    = s.get("avg_delay", 0)
    worst    = s.get("worst_cat", "")
    best     = s.get("best_cat", "")
    level    = ml_result.get("level", "")
    feedback = []

    # ── ML verdict ──
    if level == "High":
        feedback.append({"type": "success", "icon": "🏆", "title": "ML Says: High Productivity!",
            "message": f"Our Random Forest model (confidence: {ml_result['confidence']}%) classifies you as a HIGH productivity user. You complete tasks efficiently and on time. Excellent work!"})
    elif level == "Medium":
        feedback.append({"type": "info", "icon": "⚡", "title": "ML Says: Medium Productivity",
            "message": f"Model confidence: {ml_result['confidence']}%. You're on the right track but have inconsistencies. Focus on reducing delays in your weaker categories."})
    elif level == "Low":
        feedback.append({"type": "warning", "icon": "🚨", "title": "ML Says: Low Productivity",
            "message": f"Model confidence: {ml_result['confidence']}%. Many tasks are overdue or incomplete. Let's restructure your routine with a time-blocking strategy."})

    # ── Score-based ──
    if score >= 70:
        feedback.append({"type": "warning", "icon": "⚠️", "title": "High Procrastination Score",
            "message": f"Your score is {score}/100 — this means you're consistently delaying tasks. Try the Pomodoro Technique: 25 mins work, 5 mins break."})
    elif score >= 40:
        feedback.append({"type": "info", "icon": "📊", "title": "Moderate Procrastination",
            "message": f"Score {score}/100 — decent but improvable. Set personal deadlines 2 days before the actual deadline to build a buffer."})
    else:
        feedback.append({"type": "success", "icon": "✅", "title": "Great Discipline!",
            "message": f"Score {score}/100 — you manage your time very well! Consider mentoring others or taking on higher-complexity tasks."})

    # ── Category insight ──
    if worst and worst != "N/A":
        worst_pat = next((p for p in patterns if p["category"] == worst), None)
        if worst_pat:
            feedback.append({"type": "warning", "icon": "📌", "title": f"Weak Area: {worst}",
                "message": f"Your {worst} tasks score {worst_pat['score']}/100 with avg delay of {worst_pat['avg_delay']} days. Schedule these in your peak energy hours (morning)."})

    if best and best != "N/A" and best != worst:
        best_pat = next((p for p in patterns if p["category"] == best), None)
        if best_pat:
            feedback.append({"type": "success", "icon": "🌟", "title": f"Strong Area: {best}",
                "message": f"You handle {best} tasks really well (score: {best_pat['score']}/100, completion: {best_pat['comp_rate']}%). Apply this discipline to other categories."})

    # ── Delay-based ──
    if avg_d > 7:
        feedback.append({"type": "tip", "icon": "✂️", "title": "Break Down Big Tasks",
            "message": f"Avg delay of {avg_d} days means tasks feel overwhelming. Break each task into 2-hour sub-tasks. Smaller steps are easier to start and finish."})
    elif avg_d > 2:
        feedback.append({"type": "tip", "icon": "📅", "title": "Set Earlier Deadlines",
            "message": f"You average {avg_d} days of delay. Set your personal deadline 3 days before the actual deadline as a buffer zone."})

    # ── Completion rate ──
    if comp_r < 50:
        feedback.append({"type": "warning", "icon": "📉", "title": "Low Completion Rate",
            "message": f"Only {comp_r}% of tasks completed. Focus on fewer tasks — quality over quantity. Try limiting yourself to 3 key tasks per day."})
    elif comp_r >= 85:
        feedback.append({"type": "success", "icon": "🎯", "title": "Excellent Completion Rate!",
            "message": f"{comp_r}% completion is outstanding! You consistently finish what you start — a top trait in high performers."})

    # ── Universal tip ──
    feedback.append({"type": "tip", "icon": "☀️", "title": "Daily 5-Min Review Habit",
        "message": "Every morning, spend 5 minutes reviewing your task list. Mark urgent tasks, reschedule overdue ones. This single habit reduces procrastination by up to 40%."})

    return feedback
