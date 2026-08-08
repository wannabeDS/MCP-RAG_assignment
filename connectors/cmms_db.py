import sqlite3
import os
from typing import List, Dict, Any, Optional

DB_PATH = os.getenv("CMMS_DB_PATH", "cmms.db")

def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_cmms_db() -> None:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS work_orders (
            work_order_id TEXT PRIMARY KEY,
            asset_id TEXT NOT NULL,
            title TEXT NOT NULL,
            status TEXT NOT NULL,
            priority TEXT NOT NULL,
            cost REAL NOT NULL,
            created_date TEXT NOT NULL,
            completion_date TEXT,
            description TEXT
        )
    """)
    
    cursor.execute("DELETE FROM work_orders")
    
    seed_data = [
        ("WO-901", "BFP-101", "Routine Bearing Overhaul", "COMPLETED", "HIGH", 4500.00, "2026-05-10", "2026-05-12", "Replaced worn drive shaft bearings and renewed lubrication seals."),
        ("WO-902", "BFP-101", "Vibration Anomaly Investigation", "OPEN", "CRITICAL", 1200.00, "2026-08-01", None, "Investigating recurring high vibration alerts in drive end bearing assembly."),
        ("WO-903", "CWP-202", "Impeller Cleaning & Flush", "COMPLETED", "MEDIUM", 850.00, "2026-06-15", "2026-06-16", "Cleared debris from intake impeller screen."),
        ("WO-904", "HEX-301", "Thermal Tube Bundle Inspection", "OVERDUE", "HIGH", 3200.00, "2026-04-01", None, "Scheduled ultrasonic thickness testing for heat exchanger tube wall decay.")
    ]
    
    cursor.executemany("""
        INSERT INTO work_orders 
        (work_order_id, asset_id, title, status, priority, cost, created_date, completion_date, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, seed_data)
    
    conn.commit()
    conn.close()

def query_work_orders(asset_id: Optional[str] = None, status: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM work_orders WHERE 1=1"
    params = []
    
    if asset_id:
        query += " AND asset_id = ?"
        params.append(asset_id)
    if status:
        query += " AND status = ?"
        params.append(status)
        
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

if __name__ == "__main__":
    init_cmms_db()
    print("✅ CMMS Database Initialized Successfully.")