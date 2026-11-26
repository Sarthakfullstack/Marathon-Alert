# Marathon Alert

A Windows desktop computer-vision monitor built with Python and YOLOv8 (`yolov8n.pt`) that watches a selected region of your screen, tracks when a person leaves and returns, and triggers desktop audio and optional phone notifications.

---

## Features

- Monitors either the full screen or a custom cropped screen region.
- Uses a debounce window so brief occlusions or quick movements do not trigger false alerts.
- Tracks break duration from the moment the monitored person leaves frame.
- Plays a desktop chime and voice alert when presence is detected again.
- Sends optional mobile push notifications via [ntfy](https://ntfy.sh/) with no account required.
- Logs break intervals during the active monitoring session.

---

## Running on Windows

If using the packaged build:

1. Launch via `Launch Marathon Alert (.exe).bat` or from `dist/marathon alert/`.
2. Optionally create a desktop shortcut via `create_shortcut.py`.

To run from source:

```bash
git clone https://github.com/Sarthakfullstack/Marathon-Alert.git
cd Marathon-Alert
pip install -r requirements.txt
python main.py
```

> `yolov8n.pt` is included in the repository. Detection frame rate depends on CPU speed and the size of the selected capture region.

---

## Phone Notification Setup (ntfy)

1. Open Marathon Alert and copy the generated ntfy topic.
2. Subscribe to that topic in the ntfy mobile app or web client.
3. Click **Test phone alert** to verify delivery before starting monitoring.

Avoid using personal identifiers in your topic name, as public ntfy topics can be read or posted to by anyone who knows the topic string.

---

## Project Layout

```text
├── main.py                  # Application entry point
├── gui.py                   # Desktop UI
├── capture.py               # Screen capture and region selection
├── detector.py              # YOLOv8 person detection
├── state_machine.py         # Break/presence state transitions
├── notifier.py              # Desktop audio and ntfy notifications
├── config.py                # Persisted user settings
├── test_integration.py      # Integration tests
├── yolov8n.pt               # Pretrained YOLOv8 nano weights
└── assets/                  # Icons and alert audio
```

---

## Support & Feedback

Built by [Sarthak Tiwari](https://github.com/Sarthakfullstack). Open an issue on [GitHub Issues](https://github.com/Sarthakfullstack/Marathon-Alert/issues) for bugs or feature requests.

<a href="https://buymeachai.ezee.li/Sarthakbroke" target="_blank" rel="noopener noreferrer">
  <img src="https://buymeachai.ezee.li/assets/images/buymeachai-button.png" alt="Buy Me A Chai" width="180">
</a>
