"""
routes/analytics.py
────────────────────
Analytics Blueprint — dashboard data, ML prediction, feedback.
"""

from flask import Blueprint, jsonify, session
from models.models import Task
from services.analytics import run_full_analysis, predict_productivity, generate_feedback

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


def _require_auth():
    user_id = session.get("user_id")
    if not user_id:
        return None, jsonify({"error": "Authentication required"}), 401
    return user_id, None, None


@analytics_bp.route("/dashboard", methods=["GET"])
def dashboard():
    user_id, err, code = _require_auth()
    if err:
        return err, code

    tasks      = Task.query.filter_by(user_id=user_id).all()
    task_dicts = [t.to_dict() for t in tasks]

    analysis   = run_full_analysis(task_dicts)
    ml_result  = predict_productivity(task_dicts)
    feedback   = generate_feedback(analysis, ml_result)

    return jsonify({
        "analysis":  analysis,
        "ml":        ml_result,
        "feedback":  feedback,
    })
