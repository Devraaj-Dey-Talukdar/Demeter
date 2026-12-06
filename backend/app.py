"""DEMETER dashboard API.

Read-only SQLite access. backend.monitor is the sole Arduino serial owner.
Run from the project root:
    python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
"""
import json
import sqlite3
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse

from .config import (
    DB_PATH, DASHBOARD_POLL_SECONDS, STALE_SECONDS,
    OLLAMA_BASE_URL, OLLAMA_MODEL, AI_ANALYSIS_INTERVAL,
)

PROJECT_DIR = Path(__file__).resolve().parent.parent
DASHBOARD_FILE = PROJECT_DIR / "dashboard" / "index.html"

RANGES = {"1h": 3600, "6h": 21600, "24h": 86400, "7d": 604800}
VALID = """
temperature BETWEEN -40 AND 80
AND humidity BETWEEN 0 AND 100
AND soil_moisture BETWEEN 0 AND 100
"""

app = FastAPI(
    title="DEMETER API",
    description="Environmental monitoring and AI-assisted agricultural intelligence",
    version="0.2.0",
)


def query(sql, params=()):
    if not DB_PATH.exists():
        raise HTTPException(503, f"Database not initialized: {DB_PATH}")
    connection = sqlite3.connect(DB_PATH.as_uri() + "?mode=ro", uri=True, timeout=5)
    connection.row_factory = sqlite3.Row
    try:
        return [dict(row) for row in connection.execute(sql, params)]
    except sqlite3.Error as exc:
        raise HTTPException(500, f"Database error: {exc}") from exc
    finally:
        connection.close()


def table_columns():
    return {row["name"] for row in query("PRAGMA table_info(readings)")}


def newest():
    rows = query("SELECT * FROM readings ORDER BY id DESC LIMIT 1")
    return rows[0] if rows else None


def timestamp_age(value):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.astimezone()
        return (datetime.now().astimezone() - parsed).total_seconds()
    except (TypeError, ValueError):
        return None


def ollama_status():
    try:
        with urllib.request.urlopen(
            f"{OLLAMA_BASE_URL.rstrip('/')}/api/tags", timeout=1.5
        ) as response:
            names = [
                model.get("name", "")
                for model in json.load(response).get("models", [])
            ]
        installed = any(name == OLLAMA_MODEL or name.startswith(OLLAMA_MODEL + ":")
                        or name.startswith(OLLAMA_MODEL.split(":")[0] + ":")
                        for name in names)
        return {
            "available": True,
            "model": OLLAMA_MODEL,
            "model_installed": installed,
        }
    except Exception as exc:
        return {
            "available": False,
            "model": OLLAMA_MODEL,
            "model_installed": False,
            "error": str(exc),
        }


def where_clause(range_name=None, start=None, end=None):
    conditions = [VALID]
    params = []
    if range_name:
        if range_name not in RANGES:
            raise HTTPException(400, f"range must be one of {list(RANGES)}")
        start = (datetime.now().astimezone() - timedelta(seconds=RANGES[range_name])).isoformat(timespec="seconds")
    if start:
        conditions.append("timestamp >= ?")
        params.append(start)
    if end:
        conditions.append("timestamp <= ?")
        params.append(end)
    return " AND ".join(conditions), params


def history_rows(range_name, start, end, limit):
    where, params = where_clause(range_name, start, end)
    total = query(f"SELECT COUNT(*) AS n FROM readings WHERE {where}", params)[0]["n"]

    columns = table_columns()
    base_fields = [
        "id", "timestamp", "temperature", "humidity", "soil_raw",
        "soil_moisture", "temp_status", "humidity_status",
        "soil_status", "overall_status",
    ]
    optional = ["light_raw", "light_index", "light_status"]
    fields = base_fields + [
        field if field in columns else f"NULL AS {field}"
        for field in optional
    ]
    select_fields = ", ".join(fields)

    if total <= limit:
        rows = query(
            f"SELECT {select_fields} FROM readings WHERE {where} ORDER BY timestamp ASC, id ASC",
            params,
        )
    else:
        # Deterministic evenly-spaced sampling; always include the newest match.
        step = max(1, (total - 1) / max(1, limit - 1))
        all_rows = query(
            f"SELECT {select_fields} FROM readings WHERE {where} ORDER BY timestamp ASC, id ASC",
            params,
        )
        indices = [total - 1] if limit == 1 else sorted({min(total - 1, round(i * step)) for i in range(limit)})
        rows = [all_rows[index] for index in indices]
    return rows, total


@app.get("/api/health")
def api_health():
    return {
        "service": "DEMETER API",
        "version": "0.2.0",
        "status": "operational",
        "database_path": str(DB_PATH),
        "serial_owner": "backend.monitor",
    }


@app.get("/api/status")
def status():
    try:
        last = newest()
        count = query("SELECT COUNT(*) AS n FROM readings")[0]["n"]
        db_status = "operational"
    except HTTPException as exc:
        last, count, db_status = None, 0, exc.detail

    age = timestamp_age(last.get("timestamp")) if last else None
    fresh = age is not None and 0 <= age <= STALE_SECONDS

    return {
        "mode": "live",
        "backend": "operational",
        "database": {
            "status": db_status,
            "readings": count,
            "path": str(DB_PATH),
        },
        "arduino": {
            "connected": fresh,
            "port": __import__("backend.config", fromlist=["SERIAL_PORT"]).SERIAL_PORT,
            "baud": __import__("backend.config", fromlist=["SERIAL_BAUD"]).SERIAL_BAUD,
            "last_seen": last.get("timestamp") if last else None,
            "basis": "Inferred from freshness of readings written by backend.monitor.",
        },
        "ai": ollama_status(),
        "latest_reading": last.get("timestamp") if last else None,
        "age_seconds": age,
        "stale": not fresh,
        "poll_interval": DASHBOARD_POLL_SECONDS,
    }


@app.get("/api/readings/latest")
def latest_reading():
    rows = query(f"SELECT * FROM readings WHERE {VALID} ORDER BY id DESC LIMIT 1")
    if not rows:
        raise HTTPException(404, "No valid readings stored yet.")
    return rows[0]


@app.get("/api/readings/recent")
def recent_readings(limit: int = Query(20, ge=1, le=100)):
    return query(
        "SELECT * FROM readings ORDER BY id DESC LIMIT ?",
        (limit,),
    )


@app.get("/api/readings/history")
def reading_history(
    limit: int = Query(1000, ge=1, le=5000),
    start: str | None = None,
    end: str | None = None,
    range: str | None = None,
):
    rows, total = history_rows(range, start, end, limit)
    return {
        "count": len(rows),
        "total_matching": total,
        "downsampled": total > len(rows),
        "readings": rows,
    }


@app.get("/api/analytics")
def analytics(range: str = "24h"):
    rows, total = history_rows(range, None, None, 1000)
    where, params = where_clause(range)
    columns = table_columns()
    light_avg = "AVG(light_index) AS light_avg" if "light_index" in columns else "NULL AS light_avg"
    aggregate = query(
        f"""
        SELECT COUNT(*) AS count,
            AVG(temperature) AS temp_avg, MIN(temperature) AS temp_min, MAX(temperature) AS temp_max,
            AVG(humidity) AS humidity_avg, MIN(humidity) AS humidity_min, MAX(humidity) AS humidity_max,
            AVG(soil_moisture) AS soil_avg, MIN(soil_moisture) AS soil_min, MAX(soil_moisture) AS soil_max,
            {light_avg}
        FROM readings WHERE {where}
        """,
        params,
    )[0]

    def rounded(value):
        return round(value, 2) if value is not None else None

    def series(key):
        return [{"t": row["timestamp"], "v": row.get(key)} for row in rows]

    return {
        "range": range,
        "count": aggregate["count"],
        "temperature": {
            "avg": rounded(aggregate["temp_avg"]),
            "min": rounded(aggregate["temp_min"]),
            "max": rounded(aggregate["temp_max"]),
            "history": series("temperature"),
        },
        "humidity": {
            "avg": rounded(aggregate["humidity_avg"]),
            "min": rounded(aggregate["humidity_min"]),
            "max": rounded(aggregate["humidity_max"]),
            "history": series("humidity"),
        },
        "dsmi": {
            "avg": rounded(aggregate["soil_avg"]),
            "min": rounded(aggregate["soil_min"]),
            "max": rounded(aggregate["soil_max"]),
            "history": series("soil_moisture"),
        },
        "light": {
            "avg_index": rounded(aggregate["light_avg"]),
            "history": series("light_index"),
        },
    }


@app.get("/api/ai/latest")
def latest_ai():
    rows = query("""
        SELECT id, timestamp, overall_status, ai_triggered, ai_response
        FROM readings
        WHERE ai_response IS NOT NULL AND TRIM(ai_response) != ''
        ORDER BY id DESC LIMIT 1
    """)
    if not rows:
        raise HTTPException(404, "No AI analysis has been stored yet.")
    return rows[0]


@app.get("/api/ai/insights")
def ai_insights(limit: int = Query(10, ge=1, le=50)):
    """Return stored AI reports and queue counts; never calls Ollama itself."""
    columns = table_columns()
    completion_field = "ai_completed_at" if "ai_completed_at" in columns else "NULL AS ai_completed_at"
    rows = query(f"""
        SELECT id, timestamp, {completion_field}, temperature, humidity,
               soil_raw, soil_moisture, light_raw, light_index, light_status,
               temp_status, humidity_status, soil_status, overall_status,
               ai_triggered, ai_response
        FROM readings
        WHERE ai_triggered = 1 AND ai_response IS NOT NULL
        ORDER BY id DESC LIMIT ?
    """, (limit,))

    counts = query("""
        SELECT
            SUM(CASE WHEN ai_triggered = 1 AND ai_response IS NULL THEN 1 ELSE 0 END) AS pending,
            SUM(CASE WHEN ai_triggered = 1 AND ai_response IS NOT NULL
                      AND ai_response NOT LIKE '[ERROR]%' THEN 1 ELSE 0 END) AS completed,
            SUM(CASE WHEN ai_triggered = 1 AND ai_response LIKE '[ERROR]%' THEN 1 ELSE 0 END) AS failed
        FROM readings
    """)[0]

    for row in rows:
        response = (row.get("ai_response") or "").strip()
        row["status"] = "error" if response.startswith("[ERROR]") else "completed"
        row["analysis_timestamp"] = row.get("ai_completed_at") or row.get("timestamp")

    return {
        "model": OLLAMA_MODEL,
        "ollama": ollama_status(),
        "counts": {key: int(counts.get(key) or 0) for key in ("pending", "completed", "failed")},
        "latest": rows[0] if rows else None,
        "history": rows,
        "analysis_interval_seconds": AI_ANALYSIS_INTERVAL,
        "trigger_policy": "first valid reading, overall-status changes after cooldown, and periodic interval",
    }


@app.get("/api/device/health")
def device_health():
    last = newest()
    age = timestamp_age(last.get("timestamp")) if last else None

    def has(*fields):
        return bool(last) and all(last.get(field) is not None for field in fields)

    dht_ok = has("temperature", "humidity")
    soil_ok = has("soil_raw", "soil_moisture")
    ldr_ok = has("light_raw", "light_index")

    return {
        "arduino": {"ok": age is not None and 0 <= age <= STALE_SECONDS, "age_seconds": age},
        "dht11": {"ok": dht_ok, "error": None if dht_ok else "No valid DHT11 values in latest record"},
        "capacitive_sensor": {"ok": soil_ok, "error": None if soil_ok else "No valid soil values in latest record"},
        "ldr": {"ok": ldr_ok, "error": None if ldr_ok else "No valid LDR values in latest record"},
        "backend": {"ok": True},
        "database": {"ok": DB_PATH.exists()},
    }


@app.get("/")
def dashboard():
    if not DASHBOARD_FILE.exists():
        raise HTTPException(404, f"Dashboard file not found: {DASHBOARD_FILE}")
    return FileResponse(DASHBOARD_FILE)
