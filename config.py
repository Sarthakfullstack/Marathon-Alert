import json
import os
import secrets
from pathlib import Path

CONFIG_FILE = Path(__file__).parent / "settings.json"

DEFAULT_CONFIG = {
    "ntfy_topic": f"marathon-guard-{secrets.token_hex(4)}",
    "phone_alert_enabled": True,
    "pc_sound_enabled": True,
    "tts_enabled": True,
    "sound_volume": 0.8,
    "absence_delay_sec": 20,       # Sustained absence required to declare a break
    "presence_confirm_sec": 3,     # Sustained presence required to confirm teacher returned
    "check_interval_sec": 1.5,     # Check interval in seconds (low CPU)
    "confidence_threshold": 0.40,  # YOLO person confidence threshold
    "capture_region": None,        # None = Full Primary Screen, or [x, y, width, height]
    "monitor_index": 1             # Primary monitor by default
}


class ConfigManager:
    def __init__(self, config_path: Path = CONFIG_FILE):
        self.config_path = config_path
        self.settings = self.load()

    def load(self) -> dict:
        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    merged = DEFAULT_CONFIG.copy()
                    merged.update(data)
                    return merged
            except Exception as e:
                print(f"[Config] Error loading settings: {e}, using defaults.")
        return DEFAULT_CONFIG.copy()

    def save(self):
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=4)
        except Exception as e:
            print(f"[Config] Error saving settings: {e}")

    def get(self, key, default=None):
        return self.settings.get(key, default)

    def set(self, key, value):
        self.settings[key] = value
        self.save()


config = ConfigManager()
