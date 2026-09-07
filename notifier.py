import io
import math
import struct
import threading
import time
import wave
from pathlib import Path
import requests

from config import config

# Audio cache directory
AUDIO_DIR = Path(__file__).parent / "assets"
AUDIO_DIR.mkdir(exist_ok=True)
ALERT_WAV = AUDIO_DIR / "chime.wav"


def generate_chime_wav(filepath: Path):
    """Generates a pleasant, attention-grabbing multi-tone melodic chime WAV file."""
    sample_rate = 44100
    # Melodic notes: C5 (523Hz), E5 (659Hz), G5 (784Hz), C6 (1046Hz)
    notes = [(523.25, 0.12), (659.25, 0.12), (783.99, 0.15), (1046.50, 0.40)]
    
    samples = []
    for freq, duration in notes:
        n_samples = int(sample_rate * duration)
        for i in range(n_samples):
            t = i / sample_rate
            # Sine wave with exponential decay envelope
            envelope = math.exp(-3.5 * (i / n_samples))
            val = math.sin(2 * math.pi * freq * t) * envelope
            # Add subtle harmonic for warmth
            val += 0.25 * math.sin(4 * math.pi * freq * t) * envelope
            sample_val = int(max(-1.0, min(1.0, val)) * 32767 * 0.7)
            samples.append(sample_val)

    with wave.open(str(filepath), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        raw_data = struct.pack(f"<{len(samples)}h", *samples)
        wf.writeframes(raw_data)


# Pre-generate chime if not exists
if not ALERT_WAV.exists():
    try:
        generate_chime_wav(ALERT_WAV)
    except Exception as e:
        print(f"[Notifier] Could not generate chime WAV: {e}")


class NotificationManager:
    def __init__(self):
        self._last_alert_time = 0
        self._lock = threading.Lock()

    def get_ntfy_url(self, topic: str = None) -> str:
        t = topic or config.get("ntfy_topic", "study-guard-alert")
        return f"https://ntfy.sh/{t}"

    def send_phone_notification(self, title: str, message: str, priority: str = "urgent", tags: str = "rotating_light,bell") -> bool:
        """Sends an instant push notification to phone via ntfy.sh."""
        topic = config.get("ntfy_topic", "").strip()
        if not topic:
            print("[Notifier] No ntfy topic configured.")
            return False

        url = f"https://ntfy.sh/{topic}"
        # HTTP headers must be latin-1/ASCII safe; emojis belong in 'Tags' or message body
        safe_title = "".join(c for c in title if ord(c) < 128).strip()
        if not safe_title:
            safe_title = "LectureBreakGuard Alert"

        headers = {
            "Title": safe_title,
            "Priority": priority,  # urgent triggers max ringtone/vibration
            "Tags": tags,
            "Click": "https://www.youtube.com"
        }

        try:
            resp = requests.post(url, data=message.encode("utf-8"), headers=headers, timeout=5)
            if resp.status_code == 200:
                print(f"[Notifier] Push notification sent successfully to topic '{topic}'")
                return True
            else:
                print(f"[Notifier] Push failed with status {resp.status_code}: {resp.text}")
                return False
        except Exception as e:
            print(f"[Notifier] Error sending phone notification: {e}")
            return False

    def play_pc_chime(self):
        """Plays the PC alert chime."""
        if not config.get("pc_sound_enabled", True):
            return

        def _play():
            try:
                import winsound
                if ALERT_WAV.exists():
                    winsound.PlaySound(str(ALERT_WAV), winsound.SND_FILENAME | winsound.SND_ASYNC)
                else:
                    winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
            except Exception as e:
                print(f"[Notifier] Error playing chime: {e}")

        threading.Thread(target=_play, daemon=True).start()

    def speak_tts(self, text: str):
        """Speaks an announcement using Windows Speech API asynchronously."""
        if not config.get("tts_enabled", True):
            return

        def _speak():
            try:
                import win32com.client
                speaker = win32com.client.Dispatch("SAPI.SpVoice")
                volume = int(config.get("sound_volume", 0.8) * 100)
                speaker.Volume = max(0, min(100, volume))
                speaker.Speak(text)
            except Exception:
                # Fallback to PowerShell speech synthesis if SAPI dispatch is unavailable
                try:
                    import subprocess
                    ps_cmd = f'Add-Type -AssemblyName System.speech; $speak = New-Object System.Speech.Synthesis.SpeechSynthesizer; $speak.Volume = {int(config.get("sound_volume", 0.8) * 100)}; $speak.Speak("{text}")'
                    subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, timeout=5)
                except Exception as ex:
                    print(f"[Notifier] TTS fallback failed: {ex}")

        threading.Thread(target=_speak, daemon=True).start()

    def trigger_teacher_returned_alert(self, break_duration_sec: float = 0):
        """Main alert triggered when the teacher returns from break."""
        with self._lock:
            # Prevent double alerting within 10 seconds
            if time.time() - self._last_alert_time < 10:
                return
            self._last_alert_time = time.time()

        mins = int(break_duration_sec // 60)
        secs = int(break_duration_sec % 60)
        time_str = f"{mins}m {secs}s" if mins > 0 else f"{secs}s"

        # 1. PC Chime
        self.play_pc_chime()

        # 2. Text-to-Speech
        time.sleep(0.3)  # Brief pause after chime
        self.speak_tts(f"Teacher is back! Break was {time_str}. Resume studying.")

        # 3. Phone Push Notification
        if config.get("phone_alert_enabled", True):
            def _push():
                self.send_phone_notification(
                    title="🚨 Teacher is Back!",
                    message=f"The teacher has returned to the screen after a {time_str} break. Resume your lecture!",
                    priority="urgent",
                    tags="rotating_light,books,bell"
                )
            threading.Thread(target=_push, daemon=True).start()

    def test_phone_alert(self) -> bool:
        """Sends a test ping to verify user's phone setup."""
        return self.send_phone_notification(
            title="✅ LectureBreakGuard Paired!",
            message="Test notification received successfully! Your phone is now paired to receive teacher return alerts.",
            priority="default",
            tags="tada,white_check_mark"
        )


notifier = NotificationManager()
