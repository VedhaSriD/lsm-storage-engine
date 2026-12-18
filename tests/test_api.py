import pytest
from fastapi.testclient import TestClient

from backend.config import config
from backend.main import app, operation_log, operation_metrics


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Create a TestClient with an isolated temporary data directory."""
    monkeypatch.setattr(config, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(config, "MEMTABLE_MAX_SIZE", 1024 * 1024)
    monkeypatch.setattr(config, "COMPACTION_TRIGGER", 4)
    operation_log.clear()
    operation_metrics["puts"] = 0
    operation_metrics["gets"] = 0
    operation_metrics["deletes"] = 0
    operation_metrics["put_latencies"].clear()
    operation_metrics["get_latencies"].clear()

    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["engine_running"] is True


def test_status_endpoint(client):
    res = client.get("/status")
    assert res.status_code == 200
    data = res.json()
    assert data["is_running"] is True
    assert "storage_map" in data
    assert "metrics" in data
    assert "operation_log" in data


def test_put_get_update_delete_flow(client):
    # PUT
    res = client.post("/operation", json={"operation": "PUT", "key": "k1", "value": "v1"})
    assert res.status_code == 200
    assert res.json()["success"] is True

    # GET
    res = client.post("/operation", json={"operation": "GET", "key": "k1"})
    assert res.status_code == 200
    assert res.json()["value"] == "v1"

    # UPDATE
    res = client.post("/operation", json={"operation": "PUT", "key": "k1", "value": "v2"})
    assert res.status_code == 200
    res = client.post("/operation", json={"operation": "GET", "key": "k1"})
    assert res.status_code == 200
    assert res.json()["value"] == "v2"

    # DELETE
    res = client.post("/operation", json={"operation": "DELETE", "key": "k1"})
    assert res.status_code == 200
    res = client.post("/operation", json={"operation": "GET", "key": "k1"})
    assert res.status_code == 200
    assert res.json()["value"] is None


def test_put_without_value_returns_400(client):
    res = client.post("/operation", json={"operation": "PUT", "key": "k_missing_val"})
    assert res.status_code == 400


def test_flush_and_compact(client):
    # Insert data and flush twice to create 2 SSTables
    client.post("/operation", json={"operation": "PUT", "key": "a", "value": "1"})
    res_flush1 = client.post("/flush")
    assert res_flush1.status_code == 200
    assert res_flush1.json()["success"] is True

    client.post("/operation", json={"operation": "PUT", "key": "b", "value": "2"})
    res_flush2 = client.post("/flush")
    assert res_flush2.status_code == 200
    assert res_flush2.json()["success"] is True

    status_before = client.get("/status").json()
    assert len(status_before["storage_map"]["sstables"]) == 2

    # Compact
    res_compact = client.post("/compact")
    assert res_compact.status_code == 200
    assert res_compact.json()["success"] is True

    status_after = client.get("/status").json()
    assert len(status_after["storage_map"]["sstables"]) == 1

    # Verify data is still readable after compaction
    assert client.post("/operation", json={"operation": "GET", "key": "a"}).json()["value"] == "1"
    assert client.post("/operation", json={"operation": "GET", "key": "b"}).json()["value"] == "2"


def test_delete_after_flush_returns_none(client):
    """Deleting a key that was flushed to SSTable must return None on GET."""
    client.post("/operation", json={"operation": "PUT", "key": "del_key", "value": "val"})
    assert client.post("/flush").status_code == 200
    assert client.post("/operation", json={"operation": "GET", "key": "del_key"}).json()["value"] == "val"

    client.post("/operation", json={"operation": "DELETE", "key": "del_key"})
    res = client.post("/operation", json={"operation": "GET", "key": "del_key"})
    assert res.status_code == 200
    assert res.json()["value"] is None
