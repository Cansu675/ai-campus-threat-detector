"""src/api/server.py icin birim testleri."""
import pytest
from fastapi.testclient import TestClient

from src.api.server import WS_PATH, app, manager

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_manager():
    manager._recent.clear()
    manager._connections.clear()
    yield


def make_payload(**overrides):
    payload = {
        "track_id": 1,
        "class_name": "firearm",
        "camera_id": "cam-01",
        "location": "A Blok",
        "frame_index": 10,
        "consecutive_frames": 4,
        "timestamp": "2026-01-01T00:00:00+00:00",
        "image_path": None,
    }
    payload.update(overrides)
    return payload


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_post_event_broadcasts_to_connected_websocket():
    payload = make_payload()
    with client.websocket_connect(WS_PATH) as websocket:
        response = client.post("/events", json=payload)
        assert response.status_code == 200

        received = websocket.receive_json()
        assert received["track_id"] == 1
        assert received["class_name"] == "firearm"
        assert received["camera_id"] == "cam-01"


def test_new_connection_receives_recent_history():
    payload = make_payload(track_id=2, camera_id="cam-02")
    client.post("/events", json=payload)

    with client.websocket_connect(WS_PATH) as websocket:
        received = websocket.receive_json()
        assert received["track_id"] == 2
        assert received["camera_id"] == "cam-02"


def test_post_event_missing_fields_rejected():
    response = client.post("/events", json={})
    assert response.status_code == 422
