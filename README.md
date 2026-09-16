# Marathon Alert

Ever sit through a “quick five-minute break” that somehow turns into twelve minutes? Marathon Alert watches the screen for you, notices when the teacher leaves and comes back, and sends an alert when the break is over.

It is a Windows desktop tool built with Python, YOLOv8, and computer vision. Go grab water, stretch, or touch grass — the app has the screen covered.

## What it does

- Detects whether a person is present in a selected part of the screen.
- Uses a short debounce window so a quick movement does not trigger a fake alarm.
- Starts a break timer when the monitored person leaves.
- Plays a PC chime and says **“teacher is back”** when they return.
- Sends optional phone notifications through [ntfy](https://ntfy.sh/) without requiring an account.
- Lets you monitor the full screen or select only the video/board area.
- Keeps a log of breaks during the current session.

## Run the Windows app

A compiled build can be launched with one of these options:

1. Open the desktop shortcut, if you created one.
2. Run `Launch Marathon Alert (.exe).bat`.
3. Open the executable from the `dist/marathon alert/` folder.

If you are running from source:

```bash
git clone https://github.com/Sarthakbotmfs/Marathon-Alert.git
cd Marathon-Alert
pip install -r requirements.txt
python main.py
```

> The YOLOv8 model file is included in the repository. On slower laptops, detection speed may vary depending on the capture area and resolution.

## Pair phone alerts

1. Open Marathon Alert.
2. Copy the topic shown in the app.
3. Open that topic in the free ntfy app or in a mobile browser.
4. Use **Test phone alert** to check the connection.
5. Start monitoring.

Do not use a topic name that contains personal information. Anyone who knows a public ntfy topic can potentially send messages to it.

## Project layout

```text
├── main.py                    # App entry point
├── gui.py                     # Main interface
├── capture.py                 # Screen capture and region selection
├── detector.py                # YOLOv8 person detection
├── state_machine.py           # Break/presence state handling
├── notifier.py                # PC and phone notifications
├── config.py                  # Saved settings
├── test_integration.py        # Integration checks
└── assets/                    # Icons and notification sound
```

## License and feedback

If this saves you from staring at an empty board during a “five-minute” break, consider supporting the project with a chai: [Buy Me a Chai](https://buymeachai.ezee.li/Sarthakbroke).

Found a bug or have an idea? [Open an issue](https://github.com/Sarthakbotmfs/Marathon-Alert/issues).

Built by [Sarthak Tiwari](https://github.com/Sarthakbotmfs).
