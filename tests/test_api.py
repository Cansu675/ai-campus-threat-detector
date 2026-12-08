"""src/api/server.py icin birim testleri."""
import pytest
from fastapi.testclient import TestClient

from src.api.server import VIDEO_WS_PATH, WS_PATH, app, manager, video_manager

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_manager():
    manager._recent.clear()
    manager._connections.clear()
    video_manager._viewers.clear()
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


def test_get_config_includes_video_ws_path():
    response = client.get("/config")
    assert response.status_code == 200
    assert response.json() == {"ws_path": WS_PATH, "video_ws_path": VIDEO_WS_PATH}


def test_post_frame_broadcasts_to_connected_video_viewer():
    fake_jpeg = b"\xff\xd8\xff\xe0" + b"sahte-jpeg-veri"
    with client.websocket_connect(VIDEO_WS_PATH) as websocket:
        response = client.post(
            "/frame", content=fake_jpeg, headers={"Content-Type": "image/jpeg"}
        )
        assert response.status_code == 200

        received = websocket.receive_bytes()
        assert received == fake_jpeg


def test_frame_has_no_history_for_new_viewer():
    fake_jpeg = b"\xff\xd8\xff\xe0eski-kare"
    client.post("/frame", content=fake_jpeg, headers={"Content-Type": "image/jpeg"})

    with client.websocket_connect(VIDEO_WS_PATH) as websocket:
        # Video icin gecmis tutulmaz; yeni baglanan hicbir eski kare almamali.
        new_jpeg = b"\xff\xd8\xff\xe0yeni-kare"
        client.post("/frame", content=new_jpeg, headers={"Content-Type": "image/jpeg"})
        received = websocket.receive_bytes()
        assert received == new_jpeg
