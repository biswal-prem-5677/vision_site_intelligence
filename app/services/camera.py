"""Local capture: a webcam index, a video file (looped, handy for demos) or a network stream (re-opened if it drops)."""
from __future__ import annotations

import logging
from typing import Optional, Tuple

import cv2
import numpy as np

from app.config import CAMERA_SOURCE, FPS_TARGET, FRAME_HEIGHT, FRAME_WIDTH

log = logging.getLogger(__name__)


def is_stream(source) -> bool:
    return isinstance(source, str) and "://" in source


class Camera:
    def __init__(self, source=None):
        self.cap: Optional[cv2.VideoCapture] = None
        self.running = False
        self.source = source if source is not None else CAMERA_SOURCE

    def _open(self) -> bool:
        self.cap = cv2.VideoCapture(self.source)
        if isinstance(self.source, int):
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
            self.cap.set(cv2.CAP_PROP_FPS, FPS_TARGET)
        return bool(self.cap.isOpened())

    def start(self, source=None) -> bool:
        if source is not None:
            self.source = source
        self.running = self._open()
        if not self.running:
            log.warning("could not open video source %r", self.source)
        return self.running

    def read(self) -> Tuple[bool, Optional[np.ndarray]]:
        if not self.running or self.cap is None:
            return False, None
        ok, frame = self.cap.read()
        if not ok and isinstance(self.source, str):
            if is_stream(self.source):  # a dropped network stream: reconnect once
                self.cap.release()
                self._open()
            else:  # a video file: loop for continuous demos
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ok, frame = self.cap.read()
        return (True, frame) if ok else (False, None)

    def stop(self) -> None:
        self.running = False
        if self.cap is not None:
            self.cap.release()
            self.cap = None
