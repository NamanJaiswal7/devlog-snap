"""Database handling for devlog entries."""

import sqlite3
import os
from pathlib import Path
from datetime import datetime


def get_db_path():
    """Get the path to the database file.
    
    When running as a snap, use SNAP_USER_DATA for storage.
    Otherwise, fall back to ~/.devlog for development.
    """
    # Check if running inside a snap
    snap_user_data = os.environ.get("SNAP_USER_DATA")
    
    if snap_user_data:
        data_dir = Path(snap_user_data)
    else:
        data_dir = Path.home() / ".devlog"
    
    data_dir.mkdir(exist_ok=True)
    return data_dir / "devlog.db"


def get_connection():
    """Create a database connection."""
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize the database tables."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            project TEXT,
            tags TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()


def add_entry(content, project=None, tags=None):
    """Add a new log entry."""
    conn = get_connection()
    cursor = conn.cursor()
    
    tags_str = ",".join(tags) if tags else None
    
    cursor.execute(
        "INSERT INTO entries (content, project, tags) VALUES (?, ?, ?)",
        (content, project, tags_str)
    )
    
    entry_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return entry_id


def get_entries(limit=10, project=None, date=None):
    """Fetch log entries with optional filters."""
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM entries WHERE 1=1"
    params = []
    
    if project:
        query += " AND project = ?"
        params.append(project)
    
    if date:
        query += " AND date(created_at) = date(?)"
        params.append(date)
    
    query += " ORDER BY created_at DESC LIMIT ?"
    params.append(limit)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def get_entry_by_id(entry_id):
    """Get a single entry by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM entries WHERE id = ?", (entry_id,))
    row = cursor.fetchone()
    conn.close()
    
    return dict(row) if row else None


def delete_entry(entry_id):
    """Delete an entry by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
    deleted = cursor.rowcount > 0
    
    conn.commit()
    conn.close()
    
    return deleted


def get_projects():
    """Get list of all projects."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT DISTINCT project FROM entries WHERE project IS NOT NULL ORDER BY project"
    )
    rows = cursor.fetchall()
    conn.close()
    
    return [row["project"] for row in rows]


def get_stats():
    """Get some basic stats."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # total entries
    cursor.execute("SELECT COUNT(*) as total FROM entries")
    total = cursor.fetchone()["total"]
    
    # entries today
    cursor.execute(
        "SELECT COUNT(*) as today FROM entries WHERE date(created_at) = date('now')"
    )
    today = cursor.fetchone()["today"]
    
    # this week
    cursor.execute(
        "SELECT COUNT(*) as week FROM entries WHERE created_at >= date('now', '-7 days')"
    )
    week = cursor.fetchone()["week"]
    
    # unique projects
    cursor.execute("SELECT COUNT(DISTINCT project) as projects FROM entries WHERE project IS NOT NULL")
    projects = cursor.fetchone()["projects"]
    
    conn.close()
    
    return {
        "total_entries": total,
        "entries_today": today,
        "entries_this_week": week,
        "unique_projects": projects
    }
