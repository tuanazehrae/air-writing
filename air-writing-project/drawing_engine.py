# drawing_engine.py — Canvas management with independent stroke objects
#
# Each continuous drawing action (from pen-down to pen-up) is stored as
# a separate Stroke object with its own ID, coordinates, color, thickness,
# and translation offset.  MOVE mode selects only the nearest stroke.

import math
import numpy as np
import cv2
from ui_config import ERASER_SIZE_MULTIPLIER


# ==============================================================
# Stroke — a single independent drawing object
# ==============================================================
class Stroke:
    """Represents one continuous drawing (polyline) on the canvas."""

    _next_id = 0  # class-level auto-increment counter

    def __init__(self, color, thickness):
        Stroke._next_id += 1
        self.id = Stroke._next_id
        self.points: list[tuple[int, int]] = []
        self.color = color          # (B,G,R) or (R,G,B) — matches caller
        self.thickness = thickness
        self.offset_x = 0           # cumulative translation
        self.offset_y = 0

    # ----------------------------------------------------------
    # Add a point to this stroke's polyline
    # ----------------------------------------------------------
    def add_point(self, point: tuple[int, int]):
        self.points.append(point)

    # ----------------------------------------------------------
    # Bounding box (accounts for offset)
    # ----------------------------------------------------------
    def bounding_box(self):
        """Return (x_min, y_min, x_max, y_max) or None if empty."""
        if not self.points:
            return None
        xs = [p[0] + self.offset_x for p in self.points]
        ys = [p[1] + self.offset_y for p in self.points]
        pad = self.thickness + 5  # small padding around lines
        return (min(xs) - pad, min(ys) - pad,
                max(xs) + pad, max(ys) + pad)

    # ----------------------------------------------------------
    # Center of bounding box
    # ----------------------------------------------------------
    def center(self):
        bb = self.bounding_box()
        if bb is None:
            return None
        return ((bb[0] + bb[2]) // 2, (bb[1] + bb[3]) // 2)

    # ----------------------------------------------------------
    # Distance from a screen point to this stroke's bbox center
    # ----------------------------------------------------------
    def distance_to(self, px, py):
        c = self.center()
        if c is None:
            return float("inf")
        return math.sqrt((px - c[0]) ** 2 + (py - c[1]) ** 2)

    # ----------------------------------------------------------
    # Check if a screen point is inside the bounding box
    # ----------------------------------------------------------
    def contains_point(self, px, py):
        bb = self.bounding_box()
        if bb is None:
            return False
        return bb[0] <= px <= bb[2] and bb[1] <= py <= bb[3]

    # ----------------------------------------------------------
    # Render this stroke onto a canvas (applying offset)
    # ----------------------------------------------------------
    def render(self, canvas, mask):
        if len(self.points) < 2:
            # Single dot
            if len(self.points) == 1:
                pt = (self.points[0][0] + self.offset_x,
                      self.points[0][1] + self.offset_y)
                cv2.circle(canvas, pt, self.thickness, self.color, -1)
                cv2.circle(mask, pt, self.thickness, 255, -1)
            return

        # Draw polyline segment by segment (offset applied)
        for i in range(len(self.points) - 1):
            pt1 = (self.points[i][0] + self.offset_x,
                    self.points[i][1] + self.offset_y)
            pt2 = (self.points[i + 1][0] + self.offset_x,
                    self.points[i + 1][1] + self.offset_y)
            cv2.line(canvas, pt1, pt2, self.color, self.thickness)
            cv2.line(mask, pt1, pt2, 255, self.thickness)


# ==============================================================
# DrawingEngine — manages all strokes
# ==============================================================
class DrawingEngine:
    """Maintains a list of Stroke objects and provides draw/erase/move/clear."""

    def __init__(self, width: int = 640, height: int = 480):
        self.width = width
        self.height = height

        # All completed strokes
        self.strokes: list[Stroke] = []

        # Currently being drawn (not yet finalized)
        self.active_stroke: Stroke | None = None

        # For continuous line drawing
        self.prev_point = None
        self.prev_mode = None

        # Move state
        self.selected_stroke: Stroke | None = None
        self.move_anchor = None

        # Pre-allocated canvas buffers (rebuilt every frame)
        self._canvas = np.zeros((height, width, 3), dtype=np.uint8)
        self._mask = np.zeros((height, width), dtype=np.uint8)

    # ----------------------------------------------------------
    # Ensure canvas matches current frame size
    # ----------------------------------------------------------
    def resize_if_needed(self, width: int, height: int):
        if self.width == width and self.height == height:
            return
        self.width, self.height = width, height
        # Just resize the render buffers; stroke data is resolution-independent
        self._canvas = np.zeros((height, width, 3), dtype=np.uint8)
        self._mask = np.zeros((height, width), dtype=np.uint8)

    # ----------------------------------------------------------
    # DRAW — add point to active stroke (creates one if needed)
    # ----------------------------------------------------------
    def draw_line(self, point, color_rgb, thickness):
        if point is None:
            self.prev_point = None
            return

        # Create a new stroke if we don't have an active one
        if self.active_stroke is None:
            self.active_stroke = Stroke(color_rgb, thickness)

        self.active_stroke.add_point(point)
        self.prev_point = point
        self.prev_mode = "draw"

    # ----------------------------------------------------------
    # Finalize the current stroke (call on mode change / hand gone)
    # ----------------------------------------------------------
    def finalize_stroke(self):
        """Move the active stroke into the completed list."""
        if self.active_stroke is not None and len(self.active_stroke.points) > 0:
            self.strokes.append(self.active_stroke)
        self.active_stroke = None

    # ----------------------------------------------------------
    # ERASE — remove stroke points near the eraser position
    # ----------------------------------------------------------
    def erase(self, point, brush_size):
        if point is None:
            return
        radius = brush_size * ERASER_SIZE_MULTIPLIER
        radius_sq = radius * radius

        surviving_strokes = []
        for stroke in self.strokes:
            # Filter out points within the eraser radius
            kept = []
            for p in stroke.points:
                px = p[0] + stroke.offset_x
                py = p[1] + stroke.offset_y
                dist_sq = (px - point[0]) ** 2 + (py - point[1]) ** 2
                if dist_sq > radius_sq:
                    kept.append(p)

            if len(kept) > 0:
                stroke.points = kept
                surviving_strokes.append(stroke)
            # else: stroke is entirely erased, drop it

        self.strokes = surviving_strokes

        # Also erase from the active stroke if present
        if self.active_stroke is not None:
            kept = []
            for p in self.active_stroke.points:
                px = p[0] + self.active_stroke.offset_x
                py = p[1] + self.active_stroke.offset_y
                dist_sq = (px - point[0]) ** 2 + (py - point[1]) ** 2
                if dist_sq > radius_sq:
                    kept.append(p)
            if len(kept) > 0:
                self.active_stroke.points = kept
            else:
                self.active_stroke = None

    # ----------------------------------------------------------
    # MOVE — select nearest stroke and translate it
    # ----------------------------------------------------------
    def apply_move(self, point):
        """
        On first call (move_anchor is None): find the nearest stroke.
        On subsequent calls: shift the selected stroke by delta.
        """
        if point is None:
            self.move_anchor = None
            self.selected_stroke = None
            return

        # First frame of a move gesture -> select the nearest stroke
        if self.move_anchor is None:
            self._select_nearest_stroke(point)
            self.move_anchor = point
            return

        if self.selected_stroke is None:
            # Nothing to move
            self.move_anchor = point
            return

        dx = point[0] - self.move_anchor[0]
        dy = point[1] - self.move_anchor[1]
        if abs(dx) < 2 and abs(dy) < 2:
            return  # ignore tiny jitter

        self.selected_stroke.offset_x += dx
        self.selected_stroke.offset_y += dy
        self.move_anchor = point  # reset anchor for next delta

    def _select_nearest_stroke(self, point):
        """Pick the stroke whose bounding box center is closest to point."""
        if not self.strokes:
            self.selected_stroke = None
            return

        best = None
        best_dist = float("inf")

        for stroke in self.strokes:
            d = stroke.distance_to(point[0], point[1])
            # Prefer strokes whose bbox actually contains the point
            if stroke.contains_point(point[0], point[1]):
                # Give a strong bonus to strokes that contain the point
                d = d * 0.1
            if d < best_dist:
                best_dist = d
                best = stroke

        self.selected_stroke = best

    # ----------------------------------------------------------
    # CLEAR — wipe everything
    # ----------------------------------------------------------
    def clear(self):
        self.strokes.clear()
        self.active_stroke = None
        self.prev_point = None
        self.prev_mode = None
        self.move_anchor = None
        self.selected_stroke = None

    # ----------------------------------------------------------
    # RENDER — rebuild canvas from all strokes
    # ----------------------------------------------------------
    def _render(self):
        """Redraw all strokes onto a clean canvas buffer."""
        self._canvas[:] = 0
        self._mask[:] = 0

        for stroke in self.strokes:
            stroke.render(self._canvas, self._mask)

        # Also render the active (in-progress) stroke
        if self.active_stroke is not None:
            self.active_stroke.render(self._canvas, self._mask)

    # ----------------------------------------------------------
    # OVERLAY — blend canvas onto camera frame (IN-PLACE for speed)
    # ----------------------------------------------------------
    def overlay(self, frame):
        """Render all strokes and overlay onto frame. Modifies frame in-place."""
        self._render()
        ink = self._mask > 0
        frame[ink] = self._canvas[ink]
        return frame

    # ----------------------------------------------------------
    # Reset stroke (call when mode changes or hand disappears)
    # ----------------------------------------------------------
    def reset_stroke(self):
        self.finalize_stroke()
        self.prev_point = None
        self.prev_mode = None
        self.move_anchor = None
        self.selected_stroke = None

    # ----------------------------------------------------------
    # Info for HUD
    # ----------------------------------------------------------
    def stroke_count(self):
        """Total number of finalized strokes."""
        return len(self.strokes)

    def selected_stroke_id(self):
        """ID of the currently selected stroke, or None."""
        if self.selected_stroke is not None:
            return self.selected_stroke.id
        return None
