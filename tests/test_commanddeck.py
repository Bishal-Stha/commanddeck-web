import pytest
from fastapi.testclient import TestClient
import os
import sqlite3

if os.path.exists("commanddeck.db"):
    os.remove("commanddeck.db")

from app.main import app
from app.scheduler import repack_schedule_blocks

client = TestClient(app)

def test_telemetry_endpoint():
    response = client.get("/api/ops/telemetry")
    assert response.status_code == 200
    data = response.json()
    assert "ram_percent" in data
    assert "disk_percent" in data
    assert "omniroute_status" in data
    assert "subagent_events_tail" in data
    assert "projects" in data
    assert isinstance(data["projects"], list)

def test_content_lifecycle():
    payload = {
        "channel": "Aftermath Docs",
        "title": "Quantum Resistance in SQLite",
        "stage": "idea",
        "notes": "Initial draft notes"
    }
    res = client.post("/api/content", json=payload)
    assert res.status_code == 201
    item = res.json()
    assert item["title"] == payload["title"]
    assert item["id"] > 0
    item_id = item["id"]

    res = client.get("/api/content")
    assert res.status_code == 200
    items = res.json()
    assert any(i["id"] == item_id for i in items)

    patch_payload = {
        "channel": "Aftermath Docs",
        "title": "Quantum Resistance in SQLite",
        "stage": "scripting",
        "notes": "Updated notes for scripting"
    }
    res = client.patch(f"/api/content/{item_id}", json=patch_payload)
    assert res.status_code == 200
    assert res.json()["stage"] == "scripting"

    res = client.delete(f"/api/content/{item_id}")
    assert res.status_code == 200

def test_study_lifecycle():
    payload = {
        "subject": "Cryptography / 5th-sem",
        "topic": "AES-GCM Authenticated Encryption",
        "status": "todo",
        "progress_pct": 25
    }
    res = client.post("/api/study", json=payload)
    assert res.status_code == 201
    item = res.json()
    assert item["topic"] == payload["topic"]
    item_id = item["id"]

    res = client.get("/api/study")
    assert res.status_code == 200
    assert any(s["id"] == item_id for s in res.json())

    patch_payload = {
        "subject": "Cryptography / 5th-sem",
        "topic": "AES-GCM Authenticated Encryption",
        "status": "in_progress",
        "progress_pct": 50
    }
    res = client.patch(f"/api/study/{item_id}", json=patch_payload)
    assert res.status_code == 200
    assert res.json()["progress_pct"] == 50

    res = client.delete(f"/api/study/{item_id}")
    assert res.status_code == 200

def test_schedule_and_repack():
    b1 = {
        "title": "Deep Work",
        "start_time": "09:00",
        "end_time": "11:00",
        "category": "Engineering",
        "is_locked": True,
        "day_date": "2026-11-29"
    }
    b2 = {
        "title": "Content Writing",
        "start_time": "10:30",
        "end_time": "12:00",
        "category": "Content",
        "is_locked": False,
        "day_date": "2026-11-29"
    }

    res1 = client.post("/api/schedule", json=b1)
    assert res1.status_code == 201
    res2 = client.post("/api/schedule", json=b2)
    assert res2.status_code == 201

    res = client.get("/api/schedule")
    assert res.status_code == 200
    blocks = res.json()
    assert len(blocks) >= 2

    repack_res = client.post("/api/schedule/repack")
    assert repack_res.status_code == 200
    repacked = repack_res.json()
    assert len(repacked) >= 2

def test_scheduler_algorithm_unit():
    blocks = [
        {"id": 1, "start_time": "09:00", "end_time": "10:00", "is_locked": True},
        {"id": 2, "start_time": "09:30", "end_time": "10:30", "is_locked": False},
    ]
    repacked = repack_schedule_blocks(blocks)
    assert len(repacked) == 2
    assert repacked[0]["start_time"] == "09:00"
    assert repacked[0]["end_time"] == "10:00"
    assert repacked[1]["start_time"] == "10:00"
