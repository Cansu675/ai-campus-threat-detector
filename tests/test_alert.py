"""src/alert/ icin birim testleri."""
import numpy as np
import pytest

from src.alert.face_blur import blur_faces
from src.alert.incident import IncidentRecorder
from src.tracking.verifier import ConfirmedEvent


class _FakeDetector:
    """face_blur.FaceDetector protokolune uyan, gercek modele ihtiyac
    duymayan sahte bir detektor (testler icin)."""

    def __init__(self, faces):
        self._faces = faces

    def detect(self, frame):
        return self._faces


def test_blur_faces_returns_copy_with_no_faces():
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    result = blur_faces(frame, detector=_FakeDetector(None))

    assert result is not frame
    assert result.shape == frame.shape
    assert np.array_equal(result, frame)  # yuz yoksa degisiklik olmaz


def test_blur_faces_blurs_only_detected_region():
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    frame[20:60, 20:60] = 255  # "yuz" bolgesi: duz beyaz blok
    faces = np.array([[20, 20, 40, 40, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.99]])

    result = blur_faces(frame, detector=_FakeDetector(faces))

    # Yuz kutusu disindaki pikseller degismemeli
    assert np.array_equal(result[:20, :], frame[:20, :])
    assert np.array_equal(result[60:, :], frame[60:, :])
    assert result.dtype == frame.dtype
    assert result.shape == frame.shape


def test_yunet_detector_loads_downloaded_model_and_runs():
    """Gercek indirilen ONNX model ile bir kez entegrasyon kontrolu:
    model yuklenebiliyor mu ve detect() hatasiz calisiyor mu."""
    from src.alert.face_blur import DEFAULT_MODEL_PATH, YuNetFaceDetector

    if not DEFAULT_MODEL_PATH.is_file():
        pytest.skip("Yuz modeli indirilmemis: python scripts/download_face_model.py")

    detector = YuNetFaceDetector()
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    faces = detector.detect(frame)  # bos karede yuz beklenmez ama hata vermemeli
    assert faces is None or len(faces) == 0


def test_incident_recorder_without_frame_has_no_image_path(tmp_path):
    recorder = IncidentRecorder(
        camera_id="cam-01", location="A Blok", output_dir=tmp_path, blur_faces_enabled=False
    )
    event = ConfirmedEvent(
        track_id=7, class_id=0, class_name="firearm", frame_index=42, consecutive_frames=4
    )

    incident = recorder.record(event, frame=None)

    assert incident.image_path is None
    assert incident.track_id == 7
    assert incident.class_name == "firearm"
    assert incident.camera_id == "cam-01"
    assert incident.location == "A Blok"
    assert list(tmp_path.iterdir()) == []


def test_incident_recorder_with_frame_saves_image(tmp_path):
    recorder = IncidentRecorder(
        camera_id="cam-02", location="B Blok", output_dir=tmp_path, blur_faces_enabled=False
    )
    event = ConfirmedEvent(
        track_id=3, class_id=1, class_name="knife", frame_index=10, consecutive_frames=3
    )
    frame = np.zeros((50, 50, 3), dtype=np.uint8)

    incident = recorder.record(event, frame=frame)

    assert incident.image_path is not None
    saved_files = list(tmp_path.iterdir())
    assert len(saved_files) == 1
    assert saved_files[0].name == "cam-02_track3_frame10.jpg"


def test_incident_to_dict_is_json_serializable_shape():
    event = ConfirmedEvent(
        track_id=1, class_id=0, class_name="firearm", frame_index=1, consecutive_frames=3
    )
    recorder = IncidentRecorder(camera_id="cam-01", location="A Blok", output_dir="unused", blur_faces_enabled=False)
    incident = recorder.record(event, frame=None)
    data = incident.to_dict()

    assert set(data.keys()) == {
        "track_id", "class_name", "camera_id", "location",
        "frame_index", "consecutive_frames", "timestamp", "image_path",
    }
