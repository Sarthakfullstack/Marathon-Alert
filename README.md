# 🎓 Marathon Alert (Lecture Break Monitor)

[![Buy Me A Chai](https://buymeachai.ezee.li/assets/images/buymeachai-button.png)](https://buymeachai.ezee.li/Sarthakbroke)

**Marathon Alert** is a desktop application designed for students watching 5+ hour marathon lectures (YouTube streams, coaching batches, recorded marathons).

During long sessions, teachers take unpredictable breaks (saying "5 minutes" but returning in 8 or 12). Instead of staying glued to your chair waiting for them to return, **Marathon Alert** monitors the screen, detects when the teacher walks away, runs a break stopwatch, and immediately alerts you via **loud PC chimes** and **instant phone notifications** the moment the teacher walks back into the frame.

---

## ⚡ Standalone Windows Executable (.exe)

The application has been compiled into a standalone Windows Executable:

📍 **Executable Location**:
```
Study Related/Marathon Alert/dist/Marathon Alert/Marathon Alert.exe
```

You can launch it directly by:
1. **Desktop Shortcut**: Double-click **`Marathon Alert`** directly on your Windows Desktop (`C:\Users\SarthakIG\Desktop\Marathon Alert.lnk`).
2. **Direct Executable**: Go to `dist\Marathon Alert\` and double-click **`Marathon Alert.exe`**.
3. **One-Click Runner**: Double-click **`Launch Marathon Alert (.exe).bat`** in the project root.

---

## ✨ Features

- **Teacher-Optimized AI Detection**:
  - Uses **YOLOv8 Nano** (`yolov8n.pt`) which detects full human bodies and postures.
  - Unlike simple face detectors that fail when the teacher turns their back to write formulas on the smartboard, YOLO tracks the teacher regardless of facing angle or lighting.
  - Takes only ~20ms per check on CPU (~1% CPU utilization).
- **Smart Debounce & Zero False Alarms**:
  - **Absence Debounce (20s default)**: If the teacher briefly bends down to pick up a pen or steps to the side to grab water, it won't declare a break.
  - **Return Confirmation (3s default)**: Requires the teacher to be continuously present before sounding alarms, preventing false triggers.
- **📱 Zero-Setup Mobile Phone Notifications (ntfy.sh)**:
  - Free, open-source, instant push notifications to your phone with sound and vibration.
  - No account, login, or API keys required.
  - Just install the free **ntfy** app on your phone (Android/iOS) or open the web link, enter your topic name, and your phone will ring when the teacher returns.
- **🔊 PC Chimes & Voice Announcements**:
  - Multi-tone melodic chime alert.
  - Built-in Text-to-Speech: *"Teacher is back! Break was 6m 20s. Resume studying."*
- **✂️ Flexible Target Selection**:
  - Monitor the **Full Primary Screen** or click **Select Video Area** to draw a box around just the YouTube video player.
- **⏱️ Live Break Stopwatch**:
  - Real-time timer showing exactly how long the teacher has been away.
  - Session history log of all breaks taken today.

---

## 📱 Pairing Your Phone (Takes 10 Seconds)

1. Launch **`Marathon Alert.exe`**.
2. You will see your assigned private **Topic Name** (e.g. `marathon-guard-xxxx`).
3. On your phone:
   - **Option A (App)**: Install **ntfy** from Google Play Store or Apple App Store, tap `+`, and enter your topic name.
   - **Option B (Web)**: Click **🔗 Open / Pair Phone** in the app to open the live web listener in your phone browser.
4. Click **⚡ Test Phone Alert** in Marathon Alert to verify your phone buzzes!

---

## 📁 Directory Layout

```
Study Related/
└── Marathon Alert/
    ├── Launch Marathon Alert (.exe).bat  # Quick runner for the exe
    ├── dist/
    │   └── Marathon Alert/
    │       ├── Marathon Alert.exe        # 🚀 Standalone Compiled Executable
    │       └── _internal/                # Bundled runtime, models, & libraries
    ├── main.py                           # Python source entry point
    ├── gui.py                            # CustomTkinter dashboard
    ├── detector.py                       # YOLOv8 nano engine
    ├── capture.py                        # Fast screen capture
    ├── state_machine.py                  # Break stopwatch & return engine
    ├── notifier.py                       # ntfy.sh phone push & PC chime
    ├── region_selector.py                # Drag-to-select video overlay
    ├── config.py                         # Settings persistence
    ├── build_exe.py                      # Executable compilation script
    └── assets/
        ├── icon.ico                      # Windows multi-resolution icon
        ├── icon.png                      # App icon
        └── chime.wav                     # Melodic chime
```

---

## ☕ Support & Chai

If this tool saved you from missing a lecture or sitting glued to your desk during a 5-hour marathon, consider buying me a chai!

[![Buy Me A Chai](https://buymeachai.ezee.li/assets/images/buymeachai-button.png)](https://buymeachai.ezee.li/Sarthakbroke)

