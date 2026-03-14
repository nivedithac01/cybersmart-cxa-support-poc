"""Common utility functions for the CyberSmart CX Support Operations Dashboard."""

import sqlite3
import os
import pandas as pd
from datetime import datetime


DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "support_ops.db",
)


def get_connection():
    """Get a SQLite database connection."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def query_to_dataframe(query, params=None):
    """Execute a query and return results as a pandas DataFrame."""
    conn = get_connection()
    try:
        df = pd.read_sql_query(query, conn, params=params)
        return df
    finally:
        conn.close()


def format_percentage(value, total):
    """Calculate and format a percentage."""
    if total == 0:
        return "0.0%"
    return f"{(value / total * 100):.1f}%"


def days_since(date_str):
    """Calculate days since a given date string (YYYY-MM-DD)."""
    if not date_str:
        return None
    try:
        target = datetime.strptime(date_str, "%Y-%m-%d")
        return (datetime.now() - target).days
    except ValueError:
        return None


def status_colour(status):
    """Return a colour indicator for common status values."""
    status_map = {
        "active": "green",
        "healthy": "green",
        "online": "green",
        "resolved": "green",
        "completed": "green",
        "certified": "green",
        "met": "green",
        "promoter": "green",
        "warning": "orange",
        "degraded": "orange",
        "in_progress": "orange",
        "pending": "orange",
        "at_risk": "orange",
        "passive": "orange",
        "critical": "red",
        "offline": "red",
        "breached": "red",
        "churned": "red",
        "detractor": "red",
        "expired": "red",
        "decommissioned": "grey",
        "retired": "grey",
    }
    return status_map.get(status.lower(), "blue")


def sla_status(created_at, resolved_at, sla_hours=24):
    """Determine if a ticket met its SLA target."""
    if not resolved_at:
        elapsed = (
            datetime.now()
            - datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")
        ).total_seconds() / 3600
        return "At Risk" if elapsed > sla_hours * 0.8 else "On Track"
    created = datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")
    resolved = datetime.strptime(resolved_at, "%Y-%m-%d %H:%M:%S")
    hours = (resolved - created).total_seconds() / 3600
    return "Met" if hours <= sla_hours else "Breached"


def nps_category(score):
    """Classify an NPS score as Promoter, Passive, or Detractor."""
    if score >= 9:
        return "Promoter"
    elif score >= 7:
        return "Passive"
    else:
        return "Detractor"
