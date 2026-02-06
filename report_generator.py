"""
Generador de reportes de sesión (JSON y SQLite).
"""

import json
import sqlite3
from datetime import datetime
from config import DB_PATH


class ReportGenerator:
    def __init__(self):
        self._init_db()

    def _init_db(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    start_time TEXT,
                    end_time TEXT,
                    duration_seconds REAL,
                    total_packets INTEGER,
                    total_alerts INTEGER,
                    created_at TEXT
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS session_alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    alert_type TEXT,
                    message TEXT,
                    timestamp TEXT,
                    FOREIGN KEY(session_id) REFERENCES sessions(id)
                )
            """)
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Warning: DB init: {e}")

    def save_session(self, start_time, end_time, total_packets, alerts):
        conn = sqlite3.connect(DB_PATH)
        duration = (end_time - start_time).total_seconds()
        cursor = conn.execute(
            """INSERT INTO sessions (start_time, end_time, duration_seconds, total_packets, total_alerts, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (start_time.isoformat(), end_time.isoformat(), duration, total_packets, len(alerts), datetime.now().isoformat())
        )
        session_id = cursor.lastrowid
        for a in alerts:
            conn.execute(
                "INSERT INTO session_alerts (session_id, alert_type, message, timestamp) VALUES (?, ?, ?, ?)",
                (session_id, a.get('type', ''), a.get('message', ''), str(a.get('timestamp', '')))
            )
        conn.commit()
        conn.close()
        return session_id

    def generate_report(self, session_id):
        conn = sqlite3.connect(DB_PATH)
        row = conn.execute(
            "SELECT start_time, end_time, duration_seconds, total_packets, total_alerts FROM sessions WHERE id = ?",
            (session_id,)
        ).fetchone()
        conn.close()
        if not row:
            return {}
        start_time, end_time, duration_seconds, total_packets, total_alerts = row
        return {
            'session_id': session_id,
            'start_time': start_time,
            'end_time': end_time,
            'duration_seconds': duration_seconds,
            'duration_formatted': f"{int(duration_seconds // 60)}m {int(duration_seconds % 60)}s",
            'total_packets': total_packets,
            'total_alerts': total_alerts,
        }

    def save_report_to_file(self, session_id):
        report = self.generate_report(session_id)
        if not report:
            return None
        filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        return filename
