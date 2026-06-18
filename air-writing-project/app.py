# app.py — Main Gradio 6.x application for Air Writing
#
# Flow per frame:
#   webcam frame → hand tracking → gesture detection →
#   drawing engine update → overlay canvas on frame → return

import gradio as gr
import numpy as np
import cv2

from hand_tracker import HandTracker
from gesture_controller import detect_gesture
from drawing_engine import DrawingEngine
from ui_config import (
    COLORS,
    DEFAULT_COLOR,
    DEFAULT_BRUSH_SIZE,
    MIN_BRUSH_SIZE,
    MAX_BRUSH_SIZE,
    MODE_DRAW,
    MODE_ERASE,
    MODE_MOVE,
    MODE_IDLE,
)

# ============================================================
# Lazy-init hand tracker (created on first frame, not at import)
# ============================================================
_tracker = None

def get_tracker():
    global _tracker
    if _tracker is None:
        _tracker = HandTracker(max_hands=1, detection_conf=0.45, tracking_conf=0.45)
    return _tracker


# ============================================================
# Per-user session state
# ============================================================
def _make_state():
    return {
        "engine": None,
        "last_mode": MODE_IDLE,
    }


# ============================================================
# HUD overlay — lightweight mode label + colour swatch
# ============================================================
def _draw_hud(frame, mode, color_rgb, brush_size):
    h, w, _ = frame.shape

    # Simple opaque banner (no alpha blending for speed)
    cv2.rectangle(frame, (0, 0), (w, 38), (20, 20, 20), -1)

    mode_labels = {
        MODE_DRAW:  "Cizim",
        MODE_ERASE: "Silme",
        MODE_MOVE:  "Tasima",
        MODE_IDLE:  "Bekle",
    }
    label = f"Mod: {mode_labels.get(mode, mode)}  |  Firca: {brush_size}px"
    cv2.putText(frame, label, (10, 26),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

    # Colour swatch circle (top-right)
    cv2.circle(frame, (w - 26, 20), 12, color_rgb, -1)
    cv2.circle(frame, (w - 26, 20), 12, (255, 255, 255), 1)
    return frame


# ============================================================
# Core per-frame processing
# ============================================================
def process_frame(frame, state, color_name, brush_size):
    """Called by Gradio for every webcam frame."""
    # Guard against empty / None frames
    if frame is None:
        return np.zeros((480, 640, 3), dtype=np.uint8), state, MODE_IDLE

    # Initialise state on first call
    if state is None:
        state = _make_state()

    h, w, _ = frame.shape

    # Mirror the image for a natural feel
    frame = cv2.flip(frame, 1)
    frame = np.ascontiguousarray(frame, dtype=np.uint8)

    # Create / resize drawing engine to match frame dimensions
    engine: DrawingEngine = state["engine"]
    if engine is None:
        engine = DrawingEngine(w, h)
        state["engine"] = engine
    else:
        engine.resize_if_needed(w, h)

    # Resolve selected colour
    color_rgb = COLORS.get(color_name, COLORS[DEFAULT_COLOR])

    # --- Hand tracking (lazy init, Gradio gives RGB) ---
    tracker = get_tracker()
    landmarks, raw_lm = tracker.process_frame(frame)
    finger_pos = tracker.get_finger_positions(landmarks)

    # --- Gesture detection ---
    mode, point = detect_gesture(finger_pos)

    # Reset stroke when mode changes
    if mode != state["last_mode"]:
        engine.reset_stroke()
    state["last_mode"] = mode

    # --- Act on gesture ---
    if mode == MODE_DRAW:
        engine.draw_line(point, color_rgb, int(brush_size))
    elif mode == MODE_ERASE:
        engine.erase(point, int(brush_size))
    elif mode == MODE_MOVE:
        engine.apply_move(point)
    else:
        engine.reset_stroke()

    # --- Build output: overlay canvas → hand skeleton → HUD (all in-place) ---
    output = engine.overlay(frame)
    output = tracker.draw_hand(output, landmarks)
    output = _draw_hud(output, mode, color_rgb, int(brush_size))

    return output, state, f"{mode}"


# ============================================================
# Clear canvas callback
# ============================================================
def clear_canvas(state):
    if state is not None and state.get("engine") is not None:
        state["engine"].clear()
    return state


# ============================================================
# BUILD GRADIO UI — Single-screen layout
# ============================================================
_CSS = """
/* Make webcam input tiny — just enough to start/stop camera */
#cam-input {
    max-height: 60px !important;
    overflow: hidden !important;
    opacity: 0.6;
    transition: opacity 0.2s;
}
#cam-input:hover { opacity: 1; }
#cam-input .image-container,
#cam-input .upload-container { max-height: 50px !important; }

/* Main output fills the view */
#canvas-output {
    min-height: 480px;
}
#canvas-output img {
    width: 100% !important;
    height: auto !important;
    object-fit: contain !important;
}
"""

with gr.Blocks(title="Air Writing", css=_CSS) as demo:

    gr.Markdown(
        "## ✏️ Air Writing — Havada Yazı\n"
        "**İşaret parmağı** → çizim · "
        "**İşaret + orta parmak** → silme · "
        "**Başparmak-işaret sıkıştır** → taşıma"
    )

    # Per-user session state
    state = gr.State(value=None)

    # Small webcam control strip at top
    webcam = gr.Image(
        sources=["webcam"],
        streaming=True,
        label="📷 Kamerayı başlat",
        mirror_webcam=False,
        elem_id="cam-input",
    )

    # Main canvas output — the single view
    output_img = gr.Image(
        label="✏️ Çizim Alanı",
        elem_id="canvas-output",
    )

    with gr.Row():
        color_picker = gr.Radio(
            choices=list(COLORS.keys()),
            value=DEFAULT_COLOR,
            label="🎨 Fırça Rengi",
        )
        brush_slider = gr.Slider(
            minimum=MIN_BRUSH_SIZE,
            maximum=MAX_BRUSH_SIZE,
            value=DEFAULT_BRUSH_SIZE,
            step=1,
            label="📏 Fırça Boyutu",
        )
        mode_display = gr.Textbox(
            label="Aktif Mod",
            interactive=False,
            value=MODE_IDLE,
        )

    clear_btn = gr.Button("🗑️  Temizle", variant="stop")

    # Wire webcam streaming → process each frame
    webcam.stream(
        fn=process_frame,
        inputs=[webcam, state, color_picker, brush_slider],
        outputs=[output_img, state, mode_display],
    )

    # Wire clear button
    clear_btn.click(
        fn=clear_canvas,
        inputs=[state],
        outputs=[state],
    )


# ============================================================
# Entry point
# ============================================================
if __name__ == "__main__":
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        show_error=True,
        share=True,
    )
