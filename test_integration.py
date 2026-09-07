import time
import numpy as np
import cv2

from config import config
from detector import get_detector
from state_machine import BreakStateMachine, GuardState
from notifier import notifier


def test_full_pipeline():
    print("=== 1. Testing Config ===")
    assert config.get("absence_delay_sec") is not None
    assert config.get("ntfy_topic") is not None
    print("Config OK.")

    print("\n=== 2. Testing YOLOv8 Detector ===")
    detector = get_detector()
    # Create test synthetic frame with simulated colors
    test_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.putText(test_frame, "Test Classroom Board", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    res = detector.detect(test_frame)
    assert "detected" in res
    assert "annotated_frame" in res
    assert res["detected"] is False
    print(f"Empty board detection: {res['detected']} (Expected: False) OK.")

    print("\n=== 3. Testing State Machine Sequence ===")
    sm = BreakStateMachine()
    fired_alerts = []
    sm.on_alert_cb = lambda dur: fired_alerts.append(dur)
    
    # Fast debounce for testing
    config.set("absence_delay_sec", 1)
    config.set("presence_confirm_sec", 1)
    
    sm.start()
    assert sm.state == GuardState.LECTURING
    print("Initial state:", sm.state.value)

    # Teacher steps away
    sm.update(False, 0.0)
    assert sm.state == GuardState.ABSENCE_DEBOUNCE
    print("Absence started:", sm.state.value)

    # Wait for debounce
    time.sleep(1.1)
    sm.update(False, 0.0)
    assert sm.state == GuardState.ON_BREAK
    print("Break declared:", sm.state.value)

    # Teacher steps back in
    sm.update(True, 0.90)
    assert sm.state == GuardState.RETURN_CONFIRMING
    print("Return candidate detected:", sm.state.value)

    # Confirm presence
    time.sleep(1.1)
    sm.update(True, 0.92)
    assert len(fired_alerts) == 1
    assert sm.state == GuardState.LECTURING
    print(f"Alert fired successfully! Duration: {fired_alerts[0]:.2f}s. State back to: {sm.state.value}")

    # Restore default configs
    config.set("absence_delay_sec", 20)
    config.set("presence_confirm_sec", 3)
    print("\n=== All Integration Tests Passed Successfully! ===")


if __name__ == "__main__":
    test_full_pipeline()
