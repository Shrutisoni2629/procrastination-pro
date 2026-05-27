"""
services/logger.py
──────────────────
Centralised logging setup.
Writes to both console and logs/app.log file.
"""

import os
import logging
from logging.handlers import RotatingFileHandler


def setup_logger(log_dir: str) -> logging.Logger:
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "app.log")

    logger = logging.getLogger("procrastination_app")
    logger.setLevel(logging.DEBUG)

    fmt = logging.Formatter(
        "[%(asctime)s] %(levelname)s in %(module)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # File handler (rotates at 1MB, keeps 5 backups)
    fh = RotatingFileHandler(log_file, maxBytes=1_000_000, backupCount=5)
    fh.setLevel(logging.INFO)
    fh.setFormatter(fmt)

    # Console handler
    ch = logging.StreamHandler()
    ch.setLevel(logging.DEBUG)
    ch.setFormatter(fmt)

    logger.addHandler(fh)
    logger.addHandler(ch)

    return logger


def log_activity(db, ActivityLog, user_id: int, action: str):
    """Insert an activity log entry into the database."""
    try:
        entry = ActivityLog(user_id=user_id, action=action)
        db.session.add(entry)
        db.session.commit()
    except Exception as e:
        logging.getLogger("procrastination_app").error(f"Failed to log activity: {e}")
