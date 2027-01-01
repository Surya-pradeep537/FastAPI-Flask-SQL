import sqlite3
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Smart City Telemetry API")
DB_PATH = "smart_city.db"

class DeviceCreate(BaseModel):
    name: str
    zone_type: str
    status: str = "active"

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS devices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                zone_type TEXT NOT NULL,
                status TEXT DEFAULT 'active',
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/health")
def health_check():
    return {"status": "ok", "database": DB_PATH}

@app.get("/devices")
def list_devices():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM devices ORDER BY id DESC").fetchall()
    return {"devices": [dict(row) for row in rows]}

@app.post("/devices")
def create_device(device: DeviceCreate):
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            "INSERT INTO devices (name, zone_type, status) VALUES (?, ?, ?)",
            (device.name, device.zone_type, device.status),
        )
        device_id = cur.lastrowid
    return {"id": device_id, **device.model_dump()}
