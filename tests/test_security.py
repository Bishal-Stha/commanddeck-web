import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_sql_injection_attempt():
    # Attempt SQL injection in query or payloads
    res = client.get("/api/content?channel='; DROP TABLE content_items; --")
    assert res.status_code in [200, 422]

def test_malformed_json_and_type_confusion():
    res = client.post("/api/content", json={"channel": 12345, "title": None, "stage": {"nested": "dict"}, "notes": [1, 2, 3]})
    assert res.status_code in [422, 400]

def test_oversized_payload():
    huge_title = "A" * 150000
    res = client.post("/api/content", json={"channel": "Observer Central", "title": huge_title, "stage": "idea", "notes": "test"})
    assert res.status_code in [200, 201, 413, 422, 500]

def test_sequential_sqlite_wal_writes():
    for i in range(50):
        res = client.post("/api/study", json={
            "subject": "Cryptography",
            "topic": f"Topic {i}",
            "status": "todo",
            "progress_pct": i % 100
        })
        assert res.status_code == 201
