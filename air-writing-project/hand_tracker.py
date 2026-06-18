# hand_tracker.py — MediaPipe Hand Landmarker (Tasks API, v0.10.33+)
#
# Uses VIDEO mode for faster temporal tracking between frames.
#
# Key landmarks:
#   4  = thumb tip        3  = thumb IP
#   8  = index finger tip 6  = index PIP
#  12  = middle finger tip 10 = middle PIP
#  16  = ring finger tip  14 = ring PIP
#  20  = pinky tip        18 = pinky PIP

import os
import time
import mediapipe as mp
import numpy as np
import cv2

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

# Path to model file (sits next to this script)
_MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task")

# Max dimension for detection input (smaller = faster)
_MAX_DETECT_DIM = 320


class HandTracker:
    """Wraps the new MediaPipe Tasks HandLandmarker for single-hand detection."""

    def __init__(
        self,
        max_hands: int = 1,
        detection_conf: float = 0.45,
        tracking_conf: float = 0.45,
    ):
        # VIDEO mode enables temporal tracking → much faster than IMAGE mode
        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=_MODEL_PATH),
            running_mode=VisionRunningMode.VIDEO,
            num_hands=max_hands,
            min_hand_detection_confidence=detection_conf,
            min_hand_presence_confidence=tracking_conf,
            min_tracking_confidence=tracking_conf,
        )
        self.landmarker = HandLandmarker.create_from_options(options)
        self._last_ts = 0

    def _next_timestamp(self):
        """Return monotonically increasing timestamp in milliseconds."""
        ts = int(time.time() * 1000)
        if ts <= self._last_ts:
            ts = self._last_ts + 1
        self._last_ts = ts
        return ts

    # ----------------------------------------------------------
    def process_frame(self, rgb_frame):
        """
        Accept an RGB numpy array, return:
          landmarks : dict {id: (x_px, y_px)} or None  (in ORIGINAL resolution)
          raw       : mediapipe NormalizedLandmarkList or None
        """
        h, w, _ = rgb_frame.shape

        # Downscale for faster detection
        scale = _MAX_DETECT_DIM / max(h, w)
        if scale < 1.0:
            small = cv2.resize(rgb_frame, None, fx=scale, fy=scale,
                               interpolation=cv2.INTER_LINEAR)
        else:
            small = rgb_frame

        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=small)
        ts = self._next_timestamp()
        result = self.landmarker.detect_for_video(mp_image, ts)

        if not result.hand_landmarks:
            return None, None

        hand_lm = result.hand_landmarks[0]  # first hand only

        # Normalised coords → pixel coords at ORIGINAL resolution
        landmarks = {}
        for idx, lm in enumerate(hand_lm):
            landmarks[idx] = (int(lm.x * w), int(lm.y * h))

        return landmarks, hand_lm

    # ----------------------------------------------------------
    def draw_hand(self, frame, landmarks_dict):
        """Draw lightweight hand skeleton on the frame."""
        if landmarks_dict is None:
            return frame

        connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),
            (0, 5), (5, 6), (6, 7), (7, 8),
            (0, 9), (9, 10), (10, 11), (11, 12),
            (0, 13), (13, 14), (14, 15), (15, 16),
            (0, 17), (17, 18), (18, 19), (19, 20),
            (5, 9), (9, 13), (13, 17),
        ]

        for start, end in connections:
            if start in landmarks_dict and end in landmarks_dict:
                cv2.line(frame, landmarks_dict[start], landmarks_dict[end],
                         (0, 255, 0), 1)

        # Only draw fingertip dots
        for idx in (4, 8, 12, 16, 20):
            if idx in landmarks_dict:
                cv2.circle(frame, landmarks_dict[idx], 4, (0, 0, 255), -1)

        return frame

    # ----------------------------------------------------------
    def get_finger_positions(self, landmarks):
        """Return a dict with named positions for easy gesture logic."""
        if landmarks is None:
            return None
        return {
            "thumb_tip":  landmarks.get(4),
            "thumb_ip":   landmarks.get(3),
            "index_tip":  landmarks.get(8),
            "index_pip":  landmarks.get(6),
            "middle_tip": landmarks.get(12),
            "middle_pip": landmarks.get(10),
            "ring_tip":   landmarks.get(16),
            "ring_pip":   landmarks.get(14),
            "pinky_tip":  landmarks.get(20),
            "pinky_pip":  landmarks.get(18),
            "wrist":      landmarks.get(0),
        }
