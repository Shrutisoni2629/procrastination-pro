"""
app.py
──────
Main Flask application entry point.
Uses Application Factory pattern with Blueprints.

Run:
    pip install -r requirements.txt
    python app.py
"""

import os
import sys

# Make sure backend/ is in path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

from flask import Flask, send_from_directory
from config.settings import Config
from extensions import db, bcrypt
from services.logger import setup_logger

# ── Import Blueprints ──────────────────────────────────────────
from routes.auth      import auth_bp
from routes.tasks     import tasks_bp
from routes.analytics import analytics_bp


def create_app():
    app = Flask(
        __name__,
        static_folder  = os.path.join("frontend", "static"),
        template_folder= os.path.join("frontend", "templates"),
    )

    # ── Configuration ──────────────────────────────────────────
    app.config.from_object(Config)
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    # ── Extensions ─────────────────────────────────────────────
    db.init_app(app)
    bcrypt.init_app(app)

    # ── Logger ─────────────────────────────────────────────────
    logger = setup_logger(Config.LOG_DIR)
    logger.info("Starting Procrastination Detector app...")

    # ── Blueprints ─────────────────────────────────────────────
    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(analytics_bp)

    # ── Serve frontend ─────────────────────────────────────────
    @app.route("/")
    @app.route("/<path:path>")
    def serve_frontend(path=""):
        return send_from_directory(
            os.path.join(os.path.dirname(__file__), "frontend"),
            "index.html"
        )

    # ── Create DB tables on first run ──────────────────────────
    with app.app_context():
        db.create_all()
        logger.info("Database tables ready.")

    return app


if __name__ == "__main__":
    app = create_app()
    print("\n🚀 Procrastination Detector is running!")
    print("📊 Open: http://localhost:5000\n")
    app.run(debug=True, port=5000, host="0.0.0.0")
