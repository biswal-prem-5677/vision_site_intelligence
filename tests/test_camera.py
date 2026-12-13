import cv2
import numpy as np
import pytest

from app import config
from app.services.camera import Camera, is_stream


@pytest.fixture()
def clip(tmp_path):
    """A real 12-frame video whose frame number is encoded in its brightness."""
    path = str(tmp_path / "clip.avi")
    writer = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"MJPG"), 10, (64, 48))
    for i in range(12):
        writer.write(np.full((48, 64, 3), 20 * i, dtype=np.uint8))
    writer.release()
    return path


def test_reads_frames_from_a_video_file(clip):
    cam = Camera(clip)
    assert cam.start()
    ok, frame = cam.read()
    assert ok and frame.shape == (48, 64, 3)
    cam.stop()
    assert cam.read() == (False, None)


def test_video_files_loop_for_continuous_demos(clip):
    cam = Camera(clip)
    cam.start()
    seen = [cam.read()[0] for _ in range(30)]       # far more reads than the clip has frames
    assert all(seen)
    cam.stop()


def test_a_missing_source_fails_cleanly():
    cam = Camera("/no/such/file.mp4")
    assert cam.start() is False and cam.running is False
    assert cam.read() == (False, None)


def test_stop_is_idempotent(clip):
    cam = Camera(clip)
    cam.start(); cam.stop(); cam.stop()


@pytest.mark.parametrize("source,expected", [("rtsp://cam/1", True), ("http://x/y.mjpg", True), ("clip.mp4", False), (0, False)])
def test_stream_detection(source, expected):
    assert is_stream(source) is expected


@pytest.mark.parametrize("raw,expected", [("", config.CAMERA_INDEX), ("2", 2), ("  1 ", 1), ("rtsp://u:p@10.0.0.5/stream", "rtsp://u:p@10.0.0.5/stream"), ("C:\\videos\\site.mp4", "C:\\videos\\site.mp4")])
def test_camera_source_parsing(raw, expected):
    assert config.parse_camera_source(raw) == expected
