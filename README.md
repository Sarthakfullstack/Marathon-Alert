# marathon alert

[![buy me a chai](https://buymeachai.ezee.li/assets/images/buymeachai-button.png)](https://buymeachai.ezee.li/Sarthakbroke)

bro who actually sits through a 5 hour marathon stream staring at an empty blackboard during breaks. teachers always hit you with "taking a quick 5 min break guys" and then vanish into another dimension for 12 minutes.

marathon alert watches your screen with computer vision, tracks when your teacher dips, starts a timer, and blows up your phone + pc the exact second they walk back in. go grab food, stretch, do whatever. we got you.

---

## how to run it (.exe)

we already compiled this into a standalone windows app so you don't even need to mess with terminal commands or python environments.

location:
`dist/marathon alert/marathon alert.exe`

ways to launch:
1. double click the `marathon alert` shortcut sitting right on your desktop
2. double click `launch marathon alert (.exe).bat`
3. open `dist/marathon alert/marathon alert.exe` directly

---

## what it actually does

- real ai person tracking: uses yolov8 nano to detect full human bodies. even if the teacher has their back turned writing 50 lines of equations on the board, it still knows they are there. takes like 1% cpu so your laptop won't sound like a jet engine.
- no fake alarms (debounce): if the teacher just bends down to pick up a dropped chalk or grabs a sip of water for 5 seconds, it won't panic. requires sustained absence before declaring a break, and 3 seconds of solid presence to confirm they are actually back.
- zero setup phone alerts (ntfy.sh): free instant push notifications to your phone with sound and vibration. no login, no accounts, no credit cards. you literally just open a link or install the free ntfy app, type your topic name, and your phone buzzes the second break is over.
- loud pc chime + voice: plays a wake-up chime and speaks "teacher is back" through your pc speakers.
- screen picker: monitor full screen or click and drag a box around just the youtube video window.
- live break stopwatch: shows you how long the teacher has been gone and keeps a log of all breaks taken today.

---

## pairing your phone in 10 seconds

1. open `marathon alert.exe`
2. see the topic name on screen (like `marathon-guard-xxxx`)
3. on your phone, either grab the free `ntfy` app (ios / android) or just click "open / pair phone" in the app to open it in your mobile browser
4. hit "test phone alert" in the app to make sure your phone vibrates
5. start monitoring and go chill

---

## repo layout

```
marathon alert/
├── launch marathon alert (.exe).bat
├── dist/
│   └── marathon alert/
│       ├── marathon alert.exe
│       └── _internal/
├── main.py
├── gui.py
├── detector.py
├── capture.py
├── state_machine.py
├── notifier.py
├── region_selector.py
├── config.py
├── build_exe.py
└── assets/
    ├── icon.ico
    ├── icon.png
    └── chime.wav
```

---

## support / buy me a chai

if this saved you from missing a lecture or sitting like a statue in your chair for 10 minutes waiting for sir to return, consider buying me a chai:

[![buy me a chai](https://buymeachai.ezee.li/assets/images/buymeachai-button.png)](https://buymeachai.ezee.li/Sarthakbroke)
