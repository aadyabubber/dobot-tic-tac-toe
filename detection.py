"""Color + simple frame transform utilities."""
from __future__ import annotations
import cv2
import numpy as np
import config


class ObjectDetect:
    def __init__(self, camera_x=0, camera_y=0, port=None):  # port kept for compatibility
        self.camera_x = camera_x
        self.camera_y = camera_y

    def transform_frame(self, frame):
        # Placeholder for any geometric corrections; return frame unchanged
        return frame

    def detect_color_centers(self, frame, color, min_rect_size=8):
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        if color == 'red':
            mask1 = cv2.inRange(hsv, config.LOWER_RED1, config.UPPER_RED1)
            mask2 = cv2.inRange(hsv, config.LOWER_RED2, config.UPPER_RED2)
            mask = cv2.bitwise_or(mask1, mask2)
        elif color == 'blue':
            mask = cv2.inRange(hsv, config.LOWER_BLUE, config.UPPER_BLUE)
        else:
            return []

        mask = cv2.medianBlur(mask, 5)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        centers = []
        for cnt in contours:
            x, y, w, h = cv2.boundingRect(cnt)
            if w < min_rect_size or h < min_rect_size:
                continue
            cx = x + w // 2
            cy = y + h // 2
            centers.append((cx, cy))
        return centers

"""detection.py

Lightweight detection module extracted from the Tic Tac Toe project.
Provides ObjectDetect class with ArUco support and color detection for red and blue cubes.

API (ObjectDetect):
- __init__(camera_x=160, camera_y=15, port=None)
- transform_frame(frame)
- get_calculate_params(img) -> (x1,x2,y1,y2) or None
- detect_color_centers(frame, color) -> list of centers [[x,y], ...]
- draw_rectangle(img, x, y)
- set_cut_params(x1,y1,x2,y2)
- set_params(c_x, c_y, ratio)
- pump_on(), pump_off() (wrappers for Dobot vacuum)

This module focuses on red=player X and blue=player O detections.
"""

from typing import List, Optional, Tuple
import cv2
import numpy as np
import time

# pydobot is optional at import time; we only import in runtime methods that need it
try:
    from pydobot import Dobot
except Exception:
    Dobot = None  # allow module to import even when pydobot isn't installed


class ObjectDetect:
    def __init__(self, camera_x: int = 160, camera_y: int = 15, port: Optional[str] = None):
        """Initialize detection state.

        Args:
            camera_x: x offset used for coordinate transforms
            camera_y: y offset used for coordinate transforms
            port: optional Dobot serial port string; device connection is created in `connect()` or `run()`
        """
        # basic state
        self.device = None
        self.port = port
        self.camera_x = camera_x
        self.camera_y = camera_y

        # cropping params (set by calibration)
        self.x1 = self.x2 = self.y1 = self.y2 = 0

        # accumulators used during calibration
        self.sum_x1 = self.sum_x2 = self.sum_y1 = self.sum_y2 = 0

        # pixel-to-real ratio and cube offsets
        self.ratio = 0.0
        self.c_x = 0.0
        self.c_y = 0.0

        # color HSV definitions (red and blue). Red requires two ranges because hue wraps.
        # These ranges are tuned as a starting point and can be adjusted later.
        self.HSV = {
            "red1": (np.array([0, 120, 70]), np.array([10, 255, 255])),
            "red2": (np.array([170, 120, 70]), np.array([180, 255, 255])),
            "blue": (np.array([90, 100, 70]), np.array([130, 255, 255])),
        }

        # ArUco dictionary and parameters (compatibility for OpenCV variants)
        self.aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)
        try:
            self.aruco_params = cv2.aruco.DetectorParameters_create()
        except AttributeError:
            try:
                self.aruco_params = cv2.aruco.DetectorParameters()
            except Exception:
                self.aruco_params = None

    # ---------- Device connection helpers (Dobot) ----------
    def connect(self):
        """Connect to Dobot using pydobot if available and if a port was provided."""
        if self.port is None:
            raise RuntimeError("Dobot port not provided")
        if Dobot is None:
            raise RuntimeError("pydobot not available; install pydobot to control Dobot")
        self.device = Dobot(port=self.port)

    def run(self):
        """Compatibility method (matches original name). Tries to connect and move to a safe pose."""
        if self.device is None:
            self.connect()
        # attempt move_to calls if available
        try:
            self.device.move_to(x=245, y=0, z=100, r=0.0)
            time.sleep(1)
            self.device.move_to(x=245, y=0, z=0, r=0.0)
        except Exception:
            # ignore movement errors during initialization
            pass

    def pump_on(self):
        if self.device is not None:
            try:
                self.device.suck(True)
            except Exception:
                pass

    def pump_off(self):
        if self.device is not None:
            try:
                self.device.suck(False)
            except Exception:
                pass

    # ---------- Frame & ArUco helpers ----------
    def transform_frame(self, frame: np.ndarray) -> np.ndarray:
        """Resize and crop frame according to calibration params."""
        # enlarge
        frame = cv2.resize(frame, (0, 0), fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
        if self.x1 != self.x2:
            frame = frame[int(self.y2 * 0.78):int(self.y1 * 1.1), int(self.x1 * 0.86):int(self.x2 * 1.08)]
        return frame

    def get_calculate_params(self, img: np.ndarray) -> Optional[Tuple[int, int, int, int]]:
        """Detect two ArUco markers and return averaged centers (x1, x2, y1, y2) or None.

        This mirrors the logic in the original script: expects at least two detected markers and
        computes their center coordinates.
        """
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        corners, ids, rejected = cv2.aruco.detectMarkers(gray, self.aruco_dict, parameters=self.aruco_params)

        if corners and ids is not None and len(corners) > 1:
            # compute centers for first two markers
            def center_of(c):
                pts = c[0]
                cx = int(np.mean(pts[:, 0]))
                cy = int(np.mean(pts[:, 1]))
                return cx, cy

            x1, y1 = center_of(corners[0])
            x2, y2 = center_of(corners[1])

            return x1, x2, y1, y2
        return None

    def draw_rectangle(self, img: np.ndarray, x: int, y: int, color=(0, 255, 0)) -> None:
        """Draw a small rectangle and coordinate text at (x, y)."""
        cv2.rectangle(img, (x - 20, y - 20), (x + 20, y + 20), color, thickness=2)
        cv2.putText(img, f"({x},{y})", (x, y), cv2.FONT_HERSHEY_COMPLEX_SMALL, 1, (243, 0, 0), 2)

    def set_cut_params(self, x1, y1, x2, y2):
        self.x1 = int(x1)
        self.y1 = int(y1)
        self.x2 = int(x2)
        self.y2 = int(y2)

    def set_params(self, c_x, c_y, ratio):
        self.c_x = c_x
        self.c_y = c_y
        # protect from division by zero
        self.ratio = 220.0 / ratio if ratio != 0 else 0.0

    # ---------- Color detection helpers (red = X, blue = O) ----------
    def detect_color_centers(self, frame: np.ndarray, color: str, min_rect_size: int = 20) -> List[Tuple[int, int]]:
        """Detect centers of color patches in BGR frame.

        color: one of 'red' or 'blue'
        returns: list of (center_x, center_y)
        """
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        centers = []
        if color == 'red':
            lower1, upper1 = self.HSV['red1']
            lower2, upper2 = self.HSV['red2']
            mask1 = cv2.inRange(hsv, lower1, upper1)
            mask2 = cv2.inRange(hsv, lower2, upper2)
            mask = cv2.bitwise_or(mask1, mask2)
        elif color == 'blue':
            lower, upper = self.HSV['blue']
            mask = cv2.inRange(hsv, lower, upper)
        else:
            raise ValueError("color must be 'red' or 'blue'")

        # optional morphological clean-up
        kernel = np.ones((3, 3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=1)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for cnt in contours:
            x, y, w, h = cv2.boundingRect(cnt)
            if w >= min_rect_size and h >= min_rect_size:
                cx = x + w // 2
                cy = y + h // 2
                centers.append((cx, cy))
        return centers


# if run as a script, offer a tiny demo (not executed during import)
if __name__ == '__main__':
    print('detection.py module — not intended to be run directly.')
