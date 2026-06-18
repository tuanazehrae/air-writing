# ✏️ Air Writing — Gesture Controlled Canvas

> **Write in the air with your finger and watch it appear on screen!**

A real-time computer vision web app that uses your webcam and hand gestures to draw, erase, and move artwork on a virtual canvas — all in the browser.

---

## ✨ Features

| Gesture | Action |
|---|---|
| ☝️ **Index finger up** | Draw on canvas |
| ✌️ **Index + middle up** | Erase strokes |
| 🤏 **Thumb-index pinch** | Move entire drawing |
| ✊ **Fist / open palm** | Idle (no action) |

- 🎨 **5 pastel brush colours** — Soft Pink, Baby Blue, Lavender, Mint Green, Peach
- 📏 **Adjustable brush size** — 2 px to 25 px
- 🗑️ **One-click canvas clear**
- 🖥️ **Live mode indicator** — always shows current gesture mode
- 🌐 **Runs in browser** via Gradio
- 🚀 **Deployable** on Hugging Face Spaces

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Hand Tracking | [MediaPipe Hands](https://google.github.io/mediapipe/) |
| Computer Vision | OpenCV |
| Drawing Engine | NumPy + OpenCV primitives |
| Web UI | Gradio |
| Language | Python 3.9+ |

---

## 📁 File Structure

```
air-writing-project/
├── app.py                 # Gradio web application (entry point)
├── hand_tracker.py        # MediaPipe hand detection wrapper
├── gesture_controller.py  # Gesture recognition logic
├── drawing_engine.py      # Canvas draw / erase / move / clear
├── ui_config.py           # Colours, thresholds, constants
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

---

## 🚀 Quick Start (Local)

### 1. Clone or download this folder

```bash
cd air-writing-project
```

### 2. Create a virtual environment (optional but recommended)

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
python app.py
```

The app opens at **http://localhost:7860** — allow camera access when prompted.

---

## 🖐️ Gesture Guide

1. **DRAW** — Extend only your index finger. Move it to paint.
2. **ERASE** — Raise index + middle fingers (peace sign ✌️). Move over strokes to erase.
3. **MOVE** — Pinch your thumb and index finger together, then drag to shift the whole canvas.
4. **IDLE** — Close your fist or open all fingers. Nothing is drawn.

> **Tip:** The camera feed is mirrored so gestures feel natural — move your hand right and the cursor goes right.

---

## ☁️ Deploy on Hugging Face Spaces

1. Go to [huggingface.co/spaces](https://huggingface.co/spaces) → **Create new Space**.
2. Choose **Gradio** as the SDK.
3. Upload all project files (`app.py`, `hand_tracker.py`, `gesture_controller.py`, `drawing_engine.py`, `ui_config.py`, `requirements.txt`).
4. The Space will install dependencies from `requirements.txt` and run `app.py` automatically.

---

## 📸 Screenshots

*Coming soon — add screenshots of the running app here.*

---

## 📄 License

MIT — use freely for learning, projects, and fun!
