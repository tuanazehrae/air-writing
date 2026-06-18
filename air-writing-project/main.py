import cv2
import numpy as np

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
# OpenCV Desktop Application for Air Writing
# ============================================================

def draw_hud(frame, mode, color_name, brush_size, stroke_count=None, selected_id=None):
    """Draws the transparent overlay HUD."""
    h, w, _ = frame.shape
    
    # Overlay for text readability
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, 50), (20, 20, 20), -1)
    cv2.rectangle(overlay, (0, h - 40), (w, h), (20, 20, 20), -1)
    # Blend the overlay slightly
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

    # Top Text: Mode
    mode_labels = {
        MODE_DRAW:  "Cizim",
        MODE_ERASE: "Silme",
        MODE_MOVE:  "Tasima",
        MODE_IDLE:  "Bekle",
    }
    label = f"Mod: {mode_labels.get(mode, mode)} | Firca: {brush_size}px | Renk: {color_name}"
    if stroke_count is not None:
        label += f" | Nesne: {stroke_count}"
    if selected_id is not None:
        label += f" | Secili: #{selected_id}"
    cv2.putText(frame, label, (15, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    # Color Indicator
    color_rgb = COLORS.get(color_name, COLORS[DEFAULT_COLOR])
    color_bgr = (color_rgb[2], color_rgb[1], color_rgb[0])
    cv2.circle(frame, (w - 35, 25), 14, color_bgr, -1)
    cv2.circle(frame, (w - 35, 25), 14, (255, 255, 255), 2)
    
    # Bottom Text: Controls
    controls = "'C': Temizle | '1-6': Renk | '- / +': Firca | 'Q' / 'ESC': Cikis"
    cv2.putText(frame, controls, (15, h - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

    return frame

def main():
    print("Masaüstü uygulaması başlatılıyor... Kameranız açılacak.")
    
    # Initialize Camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Hata: Kamera açılamadı.")
        return
        
    # Get frame dimensions
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    if w == 0 or h == 0:
        w, h = 640, 480
        
    print(f"Kamera çözünürlüğü: {w}x{h}")
    
    # Initialize Tracker and Engine
    tracker = HandTracker(max_hands=1, detection_conf=0.5, tracking_conf=0.5)
    engine = DrawingEngine(w, h)
    
    # State variables
    current_color_name = DEFAULT_COLOR
    current_brush_size = DEFAULT_BRUSH_SIZE
    last_mode = MODE_IDLE
    
    color_names = list(COLORS.keys())
    
    cv2.namedWindow("Air Writing", cv2.WINDOW_NORMAL)
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Kameradan görüntü alınamıyor.")
                break
                
            # Flip horizontally for natural interaction
            frame = cv2.flip(frame, 1)
            
            # --- Hand Tracking ---
            # HandTracker expects RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            landmarks, _ = tracker.process_frame(rgb_frame)
            finger_pos = tracker.get_finger_positions(landmarks)
            
            # --- Gesture Detection ---
            mode, point = detect_gesture(finger_pos)
            
            if mode != last_mode:
                engine.reset_stroke()
            last_mode = mode
            
            # --- Action ---
            color_rgb = COLORS.get(current_color_name, COLORS[DEFAULT_COLOR])
            # OpenCV uses BGR for drawing, our UI configs are in RGB, convert just for drawing.
            color_bgr = (color_rgb[2], color_rgb[1], color_rgb[0])
            
            if mode == MODE_DRAW:
                engine.draw_line(point, color_bgr, int(current_brush_size))
            elif mode == MODE_ERASE:
                engine.erase(point, int(current_brush_size))
            elif mode == MODE_MOVE:
                engine.apply_move(point)
            else:
                engine.reset_stroke()
                
            # --- Render Output ---
            output = engine.overlay(frame)
            output = tracker.draw_hand(output, landmarks)
            output = draw_hud(output, mode, current_color_name, current_brush_size,
                              stroke_count=engine.stroke_count(),
                              selected_id=engine.selected_stroke_id())
            
            # Show the frame
            cv2.imshow("Air Writing", output)
            
            # --- Keyboard Input Handling ---
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q') or key == 27:  # 'q' or ESC to quit
                break
            elif key == ord('c'):  # 'c' to clear
                engine.clear()
            elif key == ord('+') or key == ord('='):  # '+' to increase brush size
                current_brush_size = min(current_brush_size + 1, MAX_BRUSH_SIZE)
            elif key == ord('-'):  # '-' to decrease brush size
                current_brush_size = max(current_brush_size - 1, MIN_BRUSH_SIZE)
            # 1 to 6 keys for color selection
            elif ord('1') <= key <= ord(str(len(color_names))):
                idx = key - ord('1')
                current_color_name = color_names[idx]
                
    except KeyboardInterrupt:
        print("Kullanıcı tarafından durduruldu.")
    finally:
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()
        print("Uygulama kapatıldı.")

if __name__ == "__main__":
    main()
