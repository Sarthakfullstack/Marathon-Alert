import time
from enum import Enum
from typing import Callable, List, Optional
from config import config


class GuardState(Enum):
    IDLE = "IDLE"
    LECTURING = "LECTURING"
    ABSENCE_DEBOUNCE = "ABSENCE_DEBOUNCE"
    ON_BREAK = "ON_BREAK"
    RETURN_CONFIRMING = "RETURN_CONFIRMING"
    ALERTING = "ALERTING"


class BreakRecord:
    def __init__(self, start_time: float):
        self.start_time = start_time
        self.end_time = None
        self.duration = 0.0

    def finish(self, end_time: float):
        self.end_time = end_time
        self.duration = self.end_time - self.start_time


class BreakStateMachine:
    def __init__(self):
        self.state: GuardState = GuardState.IDLE
        self.state_since: float = time.time()
        
        # Debounce tracking
        self.absence_start_time: Optional[float] = None
        self.return_candidate_time: Optional[float] = None
        
        # Break tracking
        self.current_break: Optional[BreakRecord] = None
        self.break_history: List[BreakRecord] = []
        
        # Callbacks
        self.on_state_change_cb: Optional[Callable[[GuardState, GuardState, dict], None]] = None
        self.on_alert_cb: Optional[Callable[[float], None]] = None

    def start(self):
        """Starts monitoring."""
        self._set_state(GuardState.LECTURING)
        self.absence_start_time = None
        self.return_candidate_time = None
        self.current_break = None

    def stop(self):
        """Stops monitoring."""
        if self.current_break and self.current_break.end_time is None:
            self.current_break.finish(time.time())
            self.break_history.append(self.current_break)
        self._set_state(GuardState.IDLE)

    def _set_state(self, new_state: GuardState, extra_data: dict = None):
        old_state = self.state
        if new_state != old_state:
            self.state = new_state
            self.state_since = time.time()
            if self.on_state_change_cb:
                try:
                    self.on_state_change_cb(new_state, old_state, extra_data or {})
                except Exception as e:
                    print(f"[StateMachine] Callback error: {e}")

    def update(self, person_detected: bool, conf: float) -> dict:
        """
        Updates state based on whether a person was detected in the latest frame.
        Called once per frame check.
        """
        now = time.time()
        absence_threshold = config.get("absence_delay_sec", 20)
        confirm_threshold = config.get("presence_confirm_sec", 3)

        info = {
            "state": self.state,
            "break_duration": 0.0,
            "absence_remaining": 0.0,
            "confirm_remaining": 0.0,
        }

        if self.state == GuardState.IDLE:
            return info

        elif self.state == GuardState.LECTURING:
            if not person_detected:
                # Teacher just vanished from frame
                self.absence_start_time = now
                self._set_state(GuardState.ABSENCE_DEBOUNCE)
                info["absence_remaining"] = absence_threshold

        elif self.state == GuardState.ABSENCE_DEBOUNCE:
            if person_detected:
                # Teacher came right back within debounce window
                self.absence_start_time = None
                self._set_state(GuardState.LECTURING)
            else:
                elapsed_absence = now - self.absence_start_time
                remaining = max(0.0, absence_threshold - elapsed_absence)
                info["absence_remaining"] = remaining
                if elapsed_absence >= absence_threshold:
                    # Sustained absence confirmed -> Officially ON BREAK
                    self.current_break = BreakRecord(start_time=self.absence_start_time)
                    self._set_state(GuardState.ON_BREAK)

        elif self.state == GuardState.ON_BREAK:
            if self.current_break:
                info["break_duration"] = now - self.current_break.start_time

            if person_detected:
                # Potential return detected! Start confirming
                self.return_candidate_time = now
                self._set_state(GuardState.RETURN_CONFIRMING)
                info["confirm_remaining"] = confirm_threshold

        elif self.state == GuardState.RETURN_CONFIRMING:
            if self.current_break:
                info["break_duration"] = now - self.current_break.start_time

            if not person_detected:
                # False alarm / flicker; returned to absent
                self.return_candidate_time = None
                self._set_state(GuardState.ON_BREAK)
            else:
                elapsed_presence = now - self.return_candidate_time
                remaining = max(0.0, confirm_threshold - elapsed_presence)
                info["confirm_remaining"] = remaining

                if elapsed_presence >= confirm_threshold:
                    # Teacher officially returned!
                    break_duration = 0.0
                    if self.current_break:
                        self.current_break.finish(now)
                        break_duration = self.current_break.duration
                        self.break_history.append(self.current_break)
                        self.current_break = None

                    self._set_state(GuardState.ALERTING, {"break_duration": break_duration})

                    if self.on_alert_cb:
                        try:
                            self.on_alert_cb(break_duration)
                        except Exception as e:
                            print(f"[StateMachine] Alert callback error: {e}")

                    # Transition immediately to LECTURING
                    self._set_state(GuardState.LECTURING)

        info["state"] = self.state
        return info


state_machine = BreakStateMachine()
