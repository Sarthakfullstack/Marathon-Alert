import numpy as np
from PIL import Image
import mss
from config import config


class ScreenCapture:
    def __init__(self):
        self._sct = None

    def _get_sct(self):
        if self._sct is None:
            try:
                self._sct = mss.mss()
            except Exception as e:
                print(f"[Capture] mss initialization failed: {e}")
        return self._sct

    def get_monitors(self):
        """Returns list of available monitors."""
        try:
            sct = self._get_sct()
            if sct:
                # monitors[0] is all-in-one virtual monitor, 1..N are physical monitors
                return sct.monitors
        except Exception:
            pass
        return [{"left": 0, "top": 0, "width": 1920, "height": 1080}]

    def grab_frame(self, region=None) -> np.ndarray:
        """
        Captures screen or specific region.
        :param region: None for full monitor, or [x, y, width, height]
        :return: BGR numpy array image (OpenCV format) or None
        """
        target_region = region if region is not None else config.get("capture_region", None)
        
        # 1. Try mss capture
        try:
            sct = self._get_sct()
            if sct:
                if target_region:
                    x, y, w, h = target_region
                    monitor_dict = {"left": int(x), "top": int(y), "width": int(w), "height": int(h)}
                else:
                    mon_idx = config.get("monitor_index", 1)
                    if mon_idx < len(sct.monitors):
                        monitor_dict = sct.monitors[mon_idx]
                    else:
                        monitor_dict = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]

                sct_img = sct.grab(monitor_dict)
                # Convert BGRA to BGR numpy array
                frame = np.array(sct_img)
                # Discard alpha channel (BGRA -> BGR)
                return frame[:, :, :3]
        except Exception as e:
            # Recreate sct on failure
            self._sct = None

        # 2. Fallback to PIL ImageGrab
        try:
            from PIL import ImageGrab
            if target_region:
                x, y, w, h = target_region
                bbox = (int(x), int(y), int(x + w), int(y + h))
                img = ImageGrab.grab(bbox=bbox)
            else:
                img = ImageGrab.grab()
            frame = np.array(img)
            # Convert RGB to BGR
            return frame[:, :, ::-1]
        except Exception as e:
            pass

        return None


capture = ScreenCapture()
