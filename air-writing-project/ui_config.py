# ui_config.py — Color definitions, UI constants, and gesture thresholds

# ============================================================
# PASTEL COLOR PALETTE (RGB format for OpenCV / NumPy)
# ============================================================
COLORS = {
    "Soft Pink":  (255, 182, 193),
    "Baby Blue":  (137, 207, 240),
    "Lavender":   (200, 162, 200),
    "Mint Green": (152, 255, 152),
    "Peach":      (255, 218, 185),
    "White":      (255, 255, 255),
}

# ============================================================
# DEFAULT SETTINGS
# ============================================================
DEFAULT_COLOR = "Baby Blue"
DEFAULT_BRUSH_SIZE = 5
MIN_BRUSH_SIZE = 2
MAX_BRUSH_SIZE = 25
ERASER_SIZE_MULTIPLIER = 4   # eraser is N× bigger than brush

# ============================================================
# GESTURE THRESHOLDS
# ============================================================
PINCH_THRESHOLD = 40          # max pixel distance for a "pinch"

# ============================================================
# MODE LABELS (shown in the UI)
# ============================================================
MODE_DRAW  = "DRAW"
MODE_ERASE = "ERASE"
MODE_MOVE  = "MOVE"
MODE_IDLE  = "IDLE"
