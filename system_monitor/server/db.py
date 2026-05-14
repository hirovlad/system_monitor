import sqlite3
import time
from contextlib import contextmanager

DB_PATH = "metrics.db"

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                cpu REAL NOT NULL,
                ram REAL NOT NULL
            )
        ''')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_timestamp ON metrics(timestamp)')

def insert_metric(timestamp, cpu, ram):
    with get_db() as conn:
        conn.execute('INSERT INTO metrics (timestamp, cpu, ram) VALUES (?, ?, ?)', (timestamp, cpu, ram))

def get_metrics(from_ts, to_ts, limit=10000):
    with get_db() as conn:
        cursor = conn.execute('''
            SELECT timestamp, cpu, ram FROM metrics 
            WHERE timestamp BETWEEN ? AND ? 
            ORDER BY timestamp LIMIT ?
        ''', (from_ts, to_ts, limit))
        return [dict(row) for row in cursor.fetchall()]

def cleanup_old_data(days=7):
    cutoff_time = time.time() - (days * 86400)
    with get_db() as conn:
        cursor = conn.execute('DELETE FROM metrics WHERE timestamp < ?', (cutoff_time,))
        return cursor.rowcount