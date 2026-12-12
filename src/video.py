"""Captura de video en un hilo aparte para evitar el retraso del stream IP."""
import threading
import time

import cv2


class FrameGrabber:

    def __init__(self, source):
        self._cap = cv2.VideoCapture(source)
        if not self._cap.isOpened():
            raise RuntimeError(f"No se pudo abrir la cámara: {source}")
        self._lock = threading.Lock()
        self._frame = None
        self._is_new = False
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def _loop(self):
        while self._running:
            ok, frame = self._cap.read()
            if not ok:
                time.sleep(0.01)
                continue
            with self._lock:
                self._frame = frame
                self._is_new = True

    def read(self):
        with self._lock:
            if not self._is_new:
                return None
            self._is_new = False
            return self._frame.copy()

    def release(self):
        self._running = False
        self._thread.join(timeout=1)
        self._cap.release()
