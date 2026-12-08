"""FastAPI + WebSocket sunucusu - proje yol haritasinin son adimi
(bkz. README "Onerilen sistem akisi" adim 4): dogrulanmis olaylari VE
canli kamera karelerini guvenlik paneline gercek zamanli iletir.

Akis (olaylar):
    src/alert/monitor.py (kenar cihazi) --POST /events--> bu sunucu
    --WebSocket (config.yaml: alert.dashboard_ws_path)--> guvenlik
    paneli (dashboard)

Akis (canli video, --stream ile):
    src/alert/monitor.py --POST /frame (JPEG)--> bu sunucu
    --WebSocket VIDEO_WS_PATH (binary JPEG)--> dashboard

Yeni baglanan bir panel, kopmadan once gonderilmis son olaylari da
(RECENT_HISTORY_SIZE kadar) hemen alir. Video icin gecmis tutulmaz;
sadece o anki kare yayinlanir.

Kullanim:
    uvicorn src.api.server:app --host 0.0.0.0 --port 8000
"""
from __future__ import annotations

from collections import deque
from pathlib import Path

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from src.utils.config import load_config

_config = load_config()
WS_PATH = _config["alert"]["dashboard_ws_path"]
VIDEO_WS_PATH = "/ws/video"
RECENT_HISTORY_SIZE = 50
STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="Okul Guvenligi Erken Tehdit Tespit - Olay API'si")


class IncidentPayload(BaseModel):
    track_id: int
    class_name: str
    camera_id: str
    location: str
    frame_index: int
    consecutive_frames: int
    timestamp: str
    image_path: str | None = None


class ConnectionManager:
    """Baglanmis panel istemcilerini ve kisa bir olay gecmisini tutar."""

    def __init__(self, history_size: int = RECENT_HISTORY_SIZE) -> None:
        self._connections: list[WebSocket] = []
        self._recent: deque[dict] = deque(maxlen=history_size)

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections.append(websocket)
        for incident in self._recent:
            await websocket.send_json(incident)

    def disconnect(self, websocket: WebSocket) -> None:
        if websocket in self._connections:
            self._connections.remove(websocket)

    async def broadcast(self, incident: dict) -> None:
        self._recent.append(incident)
        stale: list[WebSocket] = []
        for connection in self._connections:
            try:
                await connection.send_json(incident)
            except Exception:
                stale.append(connection)
        for connection in stale:
            self.disconnect(connection)


class VideoManager:
    """Bagli panel istemcilerine en son kamera karesini yayinlar.
    Olay gecmisinin aksine kare gecmisi tutulmaz (sadece canli akis)."""

    def __init__(self) -> None:
        self._viewers: list[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self._viewers.append(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        if websocket in self._viewers:
            self._viewers.remove(websocket)

    async def broadcast_frame(self, frame_bytes: bytes) -> None:
        stale: list[WebSocket] = []
        for viewer in self._viewers:
            try:
                await viewer.send_bytes(frame_bytes)
            except Exception:
                stale.append(viewer)
        for viewer in stale:
            self.disconnect(viewer)


manager = ConnectionManager()
video_manager = VideoManager()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/config")
def get_config() -> dict:
    """Dashboard'un (src/api/static/index.html) websocket yollarini
    config.yaml ile tekrar yazmadan ogrenmesi icin."""
    return {"ws_path": WS_PATH, "video_ws_path": VIDEO_WS_PATH}


@app.post("/events")
async def receive_event(incident: IncidentPayload) -> dict:
    await manager.broadcast(incident.model_dump())
    return {"status": "yayinlandi"}


@app.websocket(WS_PATH)
async def alerts_ws(websocket: WebSocket) -> None:
    await manager.connect(websocket)
    try:
        while True:
            # Panelden veri beklenmiyor; baglanti sadece canli tutuluyor.
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@app.post("/frame")
async def receive_frame(request: Request) -> dict:
    frame_bytes = await request.body()
    await video_manager.broadcast_frame(frame_bytes)
    return {"status": "yayinlandi"}


@app.websocket(VIDEO_WS_PATH)
async def video_ws(websocket: WebSocket) -> None:
    await video_manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        video_manager.disconnect(websocket)


# En sonda eklenir: yukaridaki /health, /config, /events ve WS_PATH
# rotalarindan sonra gelmeyen her istegi static/index.html'e (panel
# sayfasi) dusurur.
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="dashboard")
