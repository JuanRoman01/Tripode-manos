import math
from dataclasses import dataclass
from typing import Optional

import cv2

WRIST = 0
INDEX_MCP, INDEX_PIP, INDEX_TIP = 5, 6, 8
MIDDLE_MCP, MIDDLE_PIP, MIDDLE_TIP = 9, 10, 12
RING_PIP, RING_TIP = 14, 16
PINKY_PIP, PINKY_TIP = 18, 20

INDEX_LENGTH_RATIO = 0.8   

@dataclass
class HandState:
    pointing: bool = False
    error: float = 0.0          
    direction: str = "NINGUNA"    # NINGUNA | CENTRO | IZQUIERDA | DERECHA
    landmarks: Optional[object] = None


def is_pointing(pts):
    def dist_wrist(i):
        return math.dist(pts[WRIST], pts[i])

    index_extended = dist_wrist(INDEX_TIP) > 1.15 * dist_wrist(INDEX_PIP)
    others_folded = all(
        dist_wrist(tip) < dist_wrist(pip)
        for tip, pip in ((MIDDLE_TIP, MIDDLE_PIP),
                         (RING_TIP, RING_PIP),
                         (PINKY_TIP, PINKY_PIP)))
    return index_extended and others_folded


def pointing_error(pts):
    palm = math.dist(pts[WRIST], pts[MIDDLE_MCP])
    if palm < 1e-6:
        return 0.0
    dx = pts[INDEX_TIP][0] - pts[INDEX_MCP][0]
    return max(-1.0, min(1.0, dx / (INDEX_LENGTH_RATIO * palm)))


def apply_deadzone(value, deadzone):
    if abs(value) < deadzone:
        return 0.0
    return math.copysign((abs(value) - deadzone) / (1.0 - deadzone), value)


class HandPointDetector:

    def __init__(self, deadzone=0.35, alpha=0.4):
        import mediapipe as mp   # import diferido: las funciones puras no lo necesitan
        self._mp_hands = mp.solutions.hands
        self._drawer = mp.solutions.drawing_utils
        self._hands = self._mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            model_complexity=0,
            min_detection_confidence=0.6,
            min_tracking_confidence=0.5)
        self._deadzone = deadzone
        self._alpha = alpha
        self._smoothed = 0.0

    def process(self, frame_bgr):
        height, width = frame_bgr.shape[:2]
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        result = self._hands.process(rgb)

        if not result.multi_hand_landmarks:
            self._smoothed = 0.0
            return HandState()

        landmarks = result.multi_hand_landmarks[0]
        pts = [(p.x * width, p.y * height) for p in landmarks.landmark]

        if not is_pointing(pts):
            self._smoothed = 0.0
            return HandState(landmarks=landmarks)

        raw = pointing_error(pts)
        self._smoothed = self._alpha * raw + (1 - self._alpha) * self._smoothed
        error = apply_deadzone(self._smoothed, self._deadzone)

        if error > 0:
            direction = "DERECHA"
        elif error < 0:
            direction = "IZQUIERDA"
        else:
            direction = "CENTRO"
        return HandState(True, error, direction, landmarks)

    def draw(self, frame, state):
        if state.landmarks is not None:
            self._drawer.draw_landmarks(
                frame, state.landmarks, self._mp_hands.HAND_CONNECTIONS)

    def close(self):
        self._hands.close()
