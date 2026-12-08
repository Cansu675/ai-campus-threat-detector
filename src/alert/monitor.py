"""Tespit + takip + ardisik kare dogrulama + olay kaydi - proje yol
haritasinin 4. adimi (bkz. README "Onerilen sistem akisi" adim 4-5).

src/tracking/track.py'nin devami: dogrulanan her olay icin, kamera
konumu ve olay bilgisiyle bir Incident uretir; olay anindaki kare
(istege bagli yuz bulaniklastirmasiyla) diske kaydedilir. Rutin
kareler HICBIR ZAMAN kaydedilmez (config.yaml: store_routine_frames).

--api-url verilirse, dogrulanan her olay src/api/server.py'deki
/events ucuna POST edilir; sunucu da onu /ws/alerts uzerinden
guvenlik paneline yayinlar (bkz. README "Onerilen sistem akisi"
adim 4). --api-url verilmezse olaylar sadece konsola yazdirilir.

Kullanim:
    python -m src.alert.monitor --source path/to/video.mp4 --camera-id cam-01 --location "A Blok 1. Kat"
    python -m src.alert.monitor --source 0 --camera-id cam-01 --location "A Blok" --show
    python -m src.alert.monitor --source 0 --camera-id cam-01 --location "A Blok" --api-url http://localhost:8000 --stream
"""
from __future__ import annotations

import argparse
import json
import queue
import threading
import urllib.error
import urllib.request

import cv2

from src.alert.incident import IncidentRecorder
from src.detection.detect import resolve_weights
from src.tracking.track import resolve_fps
from src.tracking.verifier import TemporalVerifier, TrackedDetection
from src.utils.config import PROJECT_ROOT, load_config


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Tespit + takip + dogrulama + olay kaydi")
    parser.add_argument("--source", required=True, help="Video dosya yolu veya webcam indeksi (orn. 0)")
    parser.add_argument("--camera-id", required=True, help="Kamera kimligi (orn. cam-01)")
    parser.add_argument("--location", required=True, help="Kamera konumu (orn. 'A Blok 1. Kat')")
    parser.add_argument("--config", default=None)
    parser.add_argument("--conf", type=float, default=None)
    parser.add_argument("--fps", type=float, default=None)
    parser.add_argument(
        "--imgsz",
        type=int,
        default=320,
        help="Cikarim goruntu boyutu (varsayilan 320 - CPU'da bu makinede "
        "benchmarkta en hizli secenek; egitim 384'te yapildi, 320'de kucuk "
        "bir dogruluk kaybi olabilir ama cok daha akici calisir).",
    )
    parser.add_argument(
        "--output-dir",
        default=str(PROJECT_ROOT / "data" / "processed" / "incidents"),
        help="Dogrulanmis olay karelerinin kaydedilecegi klasor",
    )
    parser.add_argument(
        "--api-url",
        default=None,
        help="Verilirse olaylar bu adresteki /events ucuna POST edilir (orn. http://localhost:8000)",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Tespit kutulariyla birlikte canli bir pencere acar (webcam ile test icin)",
    )
    parser.add_argument(
        "--stream",
        action="store_true",
        help="Her kareyi (tespit kutulariyla) --api-url'deki /frame ucuna gonderip panelde canli gosterir",
    )
    args = parser.parse_args()
    if args.stream and not args.api_url:
        raise SystemExit("--stream icin --api-url gereklidir")
    return args


def post_incident(api_url: str, incident_dict: dict) -> None:
    data = json.dumps(incident_dict).encode("utf-8")
    request = urllib.request.Request(
        f"{api_url.rstrip('/')}/events",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        response.read()


def post_frame(api_url: str, frame_bytes: bytes) -> None:
    request = urllib.request.Request(
        f"{api_url.rstrip('/')}/frame",
        data=frame_bytes,
        headers={"Content-Type": "image/jpeg"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=2) as response:
        response.read()


class FrameStreamer:
    """Kareleri AYRI bir thread'de gonderir; yavas/kopuk bir aga
    ragmen ana tespit donguusu asla beklemez. Gonderim gerisinde
    kalirsa en son kareyi tutar, bekleyen eski kareyi atar (goruntu
    "kesik kesik ve geciktirerek" degil, her zaman en guncel kareyle
    gelir)."""

    def __init__(self, api_url: str) -> None:
        self._api_url = api_url
        self._queue: queue.Queue[bytes] = queue.Queue(maxsize=1)
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def submit(self, frame_bytes: bytes) -> None:
        try:
            self._queue.get_nowait()
        except queue.Empty:
            pass
        try:
            self._queue.put_nowait(frame_bytes)
        except queue.Full:
            pass

    def _run(self) -> None:
        while True:
            frame_bytes = self._queue.get()
            try:
                post_frame(self._api_url, frame_bytes)
            except (urllib.error.URLError, OSError):
                pass


def main() -> None:
    args = parse_args()
    config = load_config(args.config) if args.config else load_config()
    det_cfg = config["detection"]
    track_cfg = config["tracking"]
    alert_cfg = config["alert"]

    conf_threshold = args.conf if args.conf is not None else det_cfg["conf_threshold"]
    weights = resolve_weights(det_cfg["weights_path"])

    fps = resolve_fps(args.source, args.fps)
    verifier = TemporalVerifier(
        min_consecutive_frames=track_cfg["min_consecutive_frames"],
        max_consecutive_frames=track_cfg["max_consecutive_frames"],
        window_ms=track_cfg["window_ms"],
        fps=fps,
    )
    recorder = IncidentRecorder(
        camera_id=args.camera_id,
        location=args.location,
        output_dir=args.output_dir,
        blur_faces_enabled=alert_cfg["blur_faces"],
    )
    print(f"[bilgi] fps={fps:.1f}, dogrulama penceresi={verifier.required_frames} ardisik kare")

    try:
        from ultralytics import YOLO
    except ImportError as exc:  # pragma: no cover - ortam kurulum hatasi
        raise SystemExit(
            "ultralytics paketi bulunamadi. Once: pip install -r requirements.txt"
        ) from exc

    model = YOLO(weights)

    source: str | int = args.source
    if isinstance(source, str) and source.isdigit():
        source = int(source)

    streamer = FrameStreamer(args.api_url) if args.stream else None

    results = model.track(
        source=source,
        conf=conf_threshold,
        imgsz=args.imgsz,
        tracker="bytetrack.yaml",
        persist=True,
        stream=True,
        verbose=False,
        show=args.show,
    )

    for result in results:
        if streamer is not None:
            annotated = result.plot()  # tespit kutulari cizilmis kare
            ok, encoded = cv2.imencode(".jpg", annotated, [cv2.IMWRITE_JPEG_QUALITY, 70])
            if ok:
                streamer.submit(encoded.tobytes())

        names = result.names
        tracks: list[TrackedDetection] = []
        if result.boxes.id is not None:
            for box in result.boxes:
                cls_id = int(box.cls.item())
                tracks.append(
                    TrackedDetection(
                        track_id=int(box.id.item()),
                        class_id=cls_id,
                        class_name=names.get(cls_id, str(cls_id)),
                    )
                )

        # Bu dongu SADECE dogrulanmis olaylar icin kare kaydeder;
        # rutin kareler (verifier.update() olay dondurmedigi her kare)
        # hicbir zaman diske yazilmaz (store_routine_frames ilkesi).
        for event in verifier.update(tracks):
            incident = recorder.record(event, frame=result.orig_img)
            print(f"[OLAY] {json.dumps(incident.to_dict(), ensure_ascii=False)}")
            if args.api_url:
                try:
                    post_incident(args.api_url, incident.to_dict())
                except (urllib.error.URLError, OSError) as exc:
                    print(f"[uyari] API'ye gonderilemedi: {exc}")


if __name__ == "__main__":
    main()
