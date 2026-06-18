# gesture_controller.py — Determines the current gesture mode
#
# DRAW  : only index finger extended
# ERASE : index + middle fingers extended
# MOVE  : thumb-index pinch (tips close together)
# IDLE  : anything else (fist, open palm, etc.)

import math
from ui_config import PINCH_THRESHOLD, MODE_DRAW, MODE_ERASE, MODE_MOVE, MODE_IDLE


# ------------------------------------------------------------------
# Helper utilities
# ------------------------------------------------------------------

def _distance(p1, p2):
    """Euclidean distance between two (x, y) tuples."""
    if p1 is None or p2 is None:
        return float("inf")
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


def _is_finger_up(tip, pip_joint):
    """
    A finger is considered 'up' when its tip is ABOVE the PIP joint.
    In image coordinates y increases downward, so tip.y < pip.y → up.
    """
    if tip is None or pip_joint is None:
        return False
    return tip[1] < pip_joint[1]


# ------------------------------------------------------------------
# Main detection function
# ------------------------------------------------------------------

def detect_gesture(finger_positions):
    """
    Analyse named finger positions and return (mode, active_point).

    active_point is the coordinate the caller should use for
    drawing / erasing / moving.  It is None when mode == IDLE.
    """
    if finger_positions is None:
        return MODE_IDLE, None

    # Unpack positions we care about
    thumb_tip  = finger_positions["thumb_tip"]
    index_tip  = finger_positions["index_tip"]
    index_pip  = finger_positions["index_pip"]
    middle_tip = finger_positions["middle_tip"]
    middle_pip = finger_positions["middle_pip"]
    ring_tip   = finger_positions["ring_tip"]
    ring_pip   = finger_positions["ring_pip"]
    pinky_tip  = finger_positions["pinky_tip"]
    pinky_pip  = finger_positions["pinky_pip"]

    # Which fingers are extended?
    index_up  = _is_finger_up(index_tip, index_pip)
    middle_up = _is_finger_up(middle_tip, middle_pip)
    ring_up   = _is_finger_up(ring_tip, ring_pip)
    pinky_up  = _is_finger_up(pinky_tip, pinky_pip)

    # Pinch distance (thumb tip ↔ index tip)
    pinch_dist = _distance(thumb_tip, index_tip)

    # ---- priority order ----

    # 1) MOVE — thumb + index pinch
    if pinch_dist < PINCH_THRESHOLD:
        mid_x = (thumb_tip[0] + index_tip[0]) // 2
        mid_y = (thumb_tip[1] + index_tip[1]) // 2
        return MODE_MOVE, (mid_x, mid_y)

    # 2) ERASE — index + middle up, ring & pinky down
    if index_up and middle_up and not ring_up and not pinky_up:
        mid_x = (index_tip[0] + middle_tip[0]) // 2
        mid_y = (index_tip[1] + middle_tip[1]) // 2
        return MODE_ERASE, (mid_x, mid_y)

    # 3) DRAW — only index up
    if index_up and not middle_up and not ring_up and not pinky_up:
        return MODE_DRAW, index_tip

    # 4) IDLE — everything else
    return MODE_IDLE, None
