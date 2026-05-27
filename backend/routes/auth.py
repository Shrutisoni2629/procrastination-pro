"""
routes/auth.py
──────────────
Authentication Blueprint — handles signup, login, logout.
Uses Flask sessions + bcrypt password hashing.
"""

from flask import Blueprint, request, jsonify, session
from datetime import datetime

from extensions import db, bcrypt
from models.models import User, ActivityLog
from services.logger import log_activity

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/signup", methods=["POST"])
def signup():
    data  = request.get_json()
    name  = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    pwd   = data.get("password", "")

    # Validation
    if not name or not email or not pwd:
        return jsonify({"error": "All fields are required"}), 400
    if len(pwd) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered"}), 409

    hashed = bcrypt.generate_password_hash(pwd).decode("utf-8")
    user   = User(name=name, email=email, password_hash=hashed)
    db.session.add(user)
    db.session.commit()

    session["user_id"]   = user.id
    session["user_name"] = user.name
    log_activity(db, ActivityLog, user.id, "User signed up")

    return jsonify({"message": "Account created!", "user": user.to_dict()}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data  = request.get_json()
    email = data.get("email", "").strip().lower()
    pwd   = data.get("password", "")

    user = User.query.filter_by(email=email).first()
    if not user or not bcrypt.check_password_hash(user.password_hash, pwd):
        return jsonify({"error": "Invalid email or password"}), 401

    user.last_login      = datetime.utcnow()
    db.session.commit()

    session["user_id"]   = user.id
    session["user_name"] = user.name
    log_activity(db, ActivityLog, user.id, "User logged in")

    return jsonify({"message": "Login successful!", "user": user.to_dict()})


@auth_bp.route("/logout", methods=["POST"])
def logout():
    user_id = session.get("user_id")
    if user_id:
        log_activity(db, ActivityLog, user_id, "User logged out")
    session.clear()
    return jsonify({"message": "Logged out"})


@auth_bp.route("/me", methods=["GET"])
def me():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "Not authenticated"}), 401
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"user": user.to_dict()})
