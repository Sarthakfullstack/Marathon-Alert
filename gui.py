import cv2
import datetime
import threading
import time
import webbrowser
from typing import Optional
from PIL import Image, ImageTk

import customtkinter as ctk

from capture import capture
from config import config
from detector import get_detector
from notifier import notifier
from region_selector import RegionSelector
from state_machine import GuardState, state_machine

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class LectureBreakGuardApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Marathon Alert - Lecture Break Monitor")
        self.geometry("1180x820")
        self.minsize(1050, 750)

        # Set window icon
        from pathlib import Path
        icon_path = Path(__file__).parent / "assets" / "icon.ico"
        if icon_path.exists():
            try:
                self.iconbitmap(str(icon_path))
            except Exception:
                pass

        # Worker thread control
        self.is_monitoring = False
        self.monitor_thread: Optional[threading.Thread] = None

        # Callbacks registration
        state_machine.on_state_change_cb = self._on_state_changed
        state_machine.on_alert_cb = self._on_break_alert

        self._create_widgets()
        self._load_settings_to_ui()

    def _create_widgets(self):
        # 1. Header Frame
        header = ctk.CTkFrame(self, corner_radius=10, fg_color="#1E1E24")
        header.pack(fill="x", padx=16, pady=(14, 8))

        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left", padx=16, pady=12)

        title = ctk.CTkLabel(
            title_box,
            text="🎓 Marathon Alert",
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color="#00E676"
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            title_box,
            text="Autonomous Break Detector & Mobile Alert System for Long Study Marathons",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color="#A0A0A0"
        )
        subtitle.pack(anchor="w")

        # Live State Pill & Chai Button in Header
        header_actions = ctk.CTkFrame(header, fg_color="transparent")
        header_actions.pack(side="right", padx=16, pady=12)

        btn_chai = ctk.CTkButton(
            header_actions,
            text="☕ Buy Me A Chai",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            fg_color="#D97706",
            hover_color="#B45309",
            text_color="#FFFFFF",
            height=38,
            width=140,
            corner_radius=8,
            command=lambda: webbrowser.open("https://buymeachai.ezee.li/Sarthakbroke")
        )
        btn_chai.pack(side="right", padx=(10, 0))

        self.header_pill = ctk.CTkLabel(
            header_actions,
            text="IDLE",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            corner_radius=8,
            fg_color="#333338",
            text_color="#FFFFFF",
            width=140,
            height=38
        )
        self.header_pill.pack(side="right")

        # 2. Main Content (Two Columns)
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=16, pady=8)

        # ----------------- LEFT COLUMN (Preview & Status) -----------------
        left_col = ctk.CTkFrame(content_frame, corner_radius=12, fg_color="#18181C")
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=0)

        # Status Banner
        self.status_banner = ctk.CTkFrame(left_col, corner_radius=10, fg_color="#26262E", height=90)
        self.status_banner.pack(fill="x", padx=14, pady=12)
        self.status_banner.pack_propagate(False)

        self.banner_title = ctk.CTkLabel(
            self.status_banner,
            text="Ready to Monitor",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color="#FFFFFF"
        )
        self.banner_title.pack(pady=(12, 2))

        self.banner_subtitle = ctk.CTkLabel(
            self.status_banner,
            text="Click 'Start Monitoring' when your marathon lecture begins.",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color="#B0B0B0"
        )
        self.banner_subtitle.pack(pady=(0, 10))

        # Break Stopwatch Display (Hidden when lecturing)
        self.stopwatch_label = ctk.CTkLabel(
            left_col,
            text="",
            font=ctk.CTkFont(family="Segoe UI", size=32, weight="bold"),
            text_color="#FF9800"
        )
        self.stopwatch_label.pack(pady=(0, 6))

        # Live Video Preview Canvas
        preview_container = ctk.CTkFrame(left_col, corner_radius=10, fg_color="#101014")
        preview_container.pack(fill="both", expand=True, padx=14, pady=(0, 10))

        self.preview_label = ctk.CTkLabel(
            preview_container,
            text="No Video Feed\n(Start monitoring to preview screen)",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color="#606060"
        )
        self.preview_label.pack(fill="both", expand=True, padx=10, pady=10)

        # Region & Source Selector Bar
        source_bar = ctk.CTkFrame(left_col, fg_color="transparent")
        source_bar.pack(fill="x", padx=14, pady=(0, 14))

        self.region_info_label = ctk.CTkLabel(
            source_bar,
            text="Area: Full Primary Screen",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#888888"
        )
        self.region_info_label.pack(side="left", padx=4)

        btn_select_region = ctk.CTkButton(
            source_bar,
            text="✂️ Select Video Area",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            fg_color="#2E303E",
            hover_color="#3D4052",
            width=140,
            command=self._launch_region_selector
        )
        btn_select_region.pack(side="right", padx=4)

        btn_fullscreen = ctk.CTkButton(
            source_bar,
            text="🖥️ Full Screen",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            fg_color="#2E303E",
            hover_color="#3D4052",
            width=100,
            command=self._reset_to_fullscreen
        )
        btn_fullscreen.pack(side="right", padx=4)

        # ----------------- RIGHT COLUMN (Alerts & Settings) -----------------
        right_col = ctk.CTkScrollableFrame(content_frame, corner_radius=12, fg_color="#18181C", width=460)
        right_col.pack(side="right", fill="both", padx=(8, 0), pady=0)

        # CARD 1: Phone Push Notifications
        phone_card = ctk.CTkFrame(right_col, corner_radius=10, fg_color="#22222A")
        phone_card.pack(fill="x", padx=10, pady=(4, 10))

        p_header = ctk.CTkFrame(phone_card, fg_color="transparent")
        p_header.pack(fill="x", padx=12, pady=(12, 6))

        ctk.CTkLabel(
            p_header,
            text="📱 Mobile Phone Notification",
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            text_color="#FFFFFF"
        ).pack(side="left")

        self.switch_phone = ctk.CTkSwitch(
            p_header,
            text="",
            width=40,
            command=self._save_settings_from_ui
        )
        self.switch_phone.pack(side="right")

        ctk.CTkLabel(
            phone_card,
            text="Rings & vibrates your phone immediately when the teacher returns, so you can safely leave your desk.",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#A0A0A0",
            wraplength=420,
            justify="left"
        ).pack(anchor="w", padx=12, pady=(0, 8))

        topic_row = ctk.CTkFrame(phone_card, fg_color="transparent")
        topic_row.pack(fill="x", padx=12, pady=(0, 6))

        ctk.CTkLabel(topic_row, text="Topic Name:", font=ctk.CTkFont(family="Segoe UI", size=12)).pack(side="left", padx=(0, 8))
        self.entry_topic = ctk.CTkEntry(topic_row, height=32, font=ctk.CTkFont(family="Consolas", size=12))
        self.entry_topic.pack(side="left", fill="x", expand=True)
        self.entry_topic.bind("<KeyRelease>", lambda e: self._save_settings_from_ui())

        # Action row for Phone
        p_btn_row = ctk.CTkFrame(phone_card, fg_color="transparent")
        p_btn_row.pack(fill="x", padx=12, pady=(4, 12))

        btn_open_ntfy = ctk.CTkButton(
            p_btn_row,
            text="🔗 Open / Pair Phone",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            fg_color="#0288D1",
            hover_color="#039BE5",
            width=140,
            command=self._open_phone_pairing_link
        )
        btn_open_ntfy.pack(side="left", padx=(0, 6))

        btn_test_phone = ctk.CTkButton(
            p_btn_row,
            text="⚡ Test Phone Alert",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            fg_color="#2E303E",
            hover_color="#3D4052",
            width=140,
            command=self._test_phone_alert
        )
        btn_test_phone.pack(side="left")

        # CARD 2: PC Audio & Speech Alert
        pc_card = ctk.CTkFrame(right_col, corner_radius=10, fg_color="#22222A")
        pc_card.pack(fill="x", padx=10, pady=10)

        pc_header = ctk.CTkFrame(pc_card, fg_color="transparent")
        pc_header.pack(fill="x", padx=12, pady=(12, 6))

        ctk.CTkLabel(
            pc_header,
            text="🔊 PC Audio & Voice Alert",
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            text_color="#FFFFFF"
        ).pack(side="left")

        self.switch_pc_sound = ctk.CTkSwitch(
            pc_header,
            text="",
            width=40,
            command=self._save_settings_from_ui
        )
        self.switch_pc_sound.pack(side="right")

        self.switch_tts = ctk.CTkSwitch(
            pc_card,
            text="Speak voice announcement ('Teacher is back!')",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            command=self._save_settings_from_ui
        )
        self.switch_tts.pack(anchor="w", padx=12, pady=(2, 6))

        vol_row = ctk.CTkFrame(pc_card, fg_color="transparent")
        vol_row.pack(fill="x", padx=12, pady=(4, 6))

        ctk.CTkLabel(vol_row, text="Volume:", font=ctk.CTkFont(family="Segoe UI", size=12)).pack(side="left", padx=(0, 8))
        self.slider_vol = ctk.CTkSlider(vol_row, from_=0.0, to=1.0, command=lambda v: self._save_settings_from_ui())
        self.slider_vol.pack(side="left", fill="x", expand=True)

        btn_test_sound = ctk.CTkButton(
            pc_card,
            text="🔔 Test PC Chime & Voice",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            fg_color="#2E303E",
            hover_color="#3D4052",
            command=self._test_pc_alert
        )
        btn_test_sound.pack(fill="x", padx=12, pady=(4, 12))

        # CARD 3: Timing & Sensitivity
        timing_card = ctk.CTkFrame(right_col, corner_radius=10, fg_color="#22222A")
        timing_card.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(
            timing_card,
            text="⏱️ Timing & Smart Debounce",
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            text_color="#FFFFFF"
        ).pack(anchor="w", padx=12, pady=(12, 6))

        # Absence delay
        self.label_absence_delay = ctk.CTkLabel(
            timing_card,
            text="Break Detection Delay: 20 sec",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#CCCCCC"
        )
        self.label_absence_delay.pack(anchor="w", padx=12, pady=(2, 0))

        ctk.CTkLabel(
            timing_card,
            text="How long teacher must be away before declaring break (avoids false alarm if picking up marker).",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color="#888888",
            wraplength=420,
            justify="left"
        ).pack(anchor="w", padx=12, pady=(0, 4))

        self.slider_absence = ctk.CTkSlider(
            timing_card,
            from_=5,
            to=60,
            number_of_steps=55,
            command=self._on_absence_slider
        )
        self.slider_absence.pack(fill="x", padx=12, pady=(0, 10))

        # Presence confirm
        self.label_presence_confirm = ctk.CTkLabel(
            timing_card,
            text="Return Confirmation: 3 sec",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#CCCCCC"
        )
        self.label_presence_confirm.pack(anchor="w", padx=12, pady=(4, 0))

        ctk.CTkLabel(
            timing_card,
            text="Consecutive presence needed to confirm teacher is genuinely back.",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color="#888888",
            wraplength=420,
            justify="left"
        ).pack(anchor="w", padx=12, pady=(0, 4))

        self.slider_confirm = ctk.CTkSlider(
            timing_card,
            from_=1,
            to=10,
            number_of_steps=9,
            command=self._on_confirm_slider
        )
        self.slider_confirm.pack(fill="x", padx=12, pady=(0, 14))

        # CARD 4: Break Session History
        history_card = ctk.CTkFrame(right_col, corner_radius=10, fg_color="#22222A")
        history_card.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(
            history_card,
            text="📜 Session Break Log",
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            text_color="#FFFFFF"
        ).pack(anchor="w", padx=12, pady=(12, 6))

        self.history_box = ctk.CTkTextbox(
            history_card,
            height=100,
            font=ctk.CTkFont(family="Consolas", size=11),
            state="disabled",
            fg_color="#18181C"
        )
        self.history_box.pack(fill="x", padx=12, pady=(0, 12))

        # 3. Bottom Control Bar (START / STOP Button)
        bottom_bar = ctk.CTkFrame(self, corner_radius=10, fg_color="#1E1E24", height=70)
        bottom_bar.pack(fill="x", padx=16, pady=(4, 14))
        bottom_bar.pack_propagate(False)

        self.btn_toggle_monitor = ctk.CTkButton(
            bottom_bar,
            text="▶ START MONITORING LECTURE",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            fg_color="#00C853",
            hover_color="#00E676",
            height=48,
            command=self._toggle_monitoring
        )
        self.btn_toggle_monitor.pack(fill="both", expand=True, padx=14, pady=11)

    def _load_settings_to_ui(self):
        """Populates UI controls with saved settings."""
        self.entry_topic.delete(0, "end")
        self.entry_topic.insert(0, config.get("ntfy_topic", "study-alert"))

        if config.get("phone_alert_enabled", True):
            self.switch_phone.select()
        else:
            self.switch_phone.deselect()

        if config.get("pc_sound_enabled", True):
            self.switch_pc_sound.select()
        else:
            self.switch_pc_sound.deselect()

        if config.get("tts_enabled", True):
            self.switch_tts.select()
        else:
            self.switch_tts.deselect()

        vol = float(config.get("sound_volume", 0.8))
        self.slider_vol.set(vol)

        abs_delay = int(config.get("absence_delay_sec", 20))
        self.slider_absence.set(abs_delay)
        self.label_absence_delay.configure(text=f"Break Detection Delay: {abs_delay} sec")

        confirm_sec = int(config.get("presence_confirm_sec", 3))
        self.slider_confirm.set(confirm_sec)
        self.label_presence_confirm.configure(text=f"Return Confirmation: {confirm_sec} sec")

        reg = config.get("capture_region", None)
        if reg:
            self.region_info_label.configure(text=f"Area: {reg[2]}x{reg[3]} at ({reg[0]}, {reg[1]})")
        else:
            self.region_info_label.configure(text="Area: Full Primary Screen")

    def _save_settings_from_ui(self):
        """Saves current UI values to config file."""
        config.set("ntfy_topic", self.entry_topic.get().strip())
        config.set("phone_alert_enabled", bool(self.switch_phone.get()))
        config.set("pc_sound_enabled", bool(self.switch_pc_sound.get()))
        config.set("tts_enabled", bool(self.switch_tts.get()))
        config.set("sound_volume", float(self.slider_vol.get()))
        config.set("absence_delay_sec", int(self.slider_absence.get()))
        config.set("presence_confirm_sec", int(self.slider_confirm.get()))

    def _on_absence_slider(self, val):
        sec = int(val)
        self.label_absence_delay.configure(text=f"Break Detection Delay: {sec} sec")
        config.set("absence_delay_sec", sec)

    def _on_confirm_slider(self, val):
        sec = int(val)
        self.label_presence_confirm.configure(text=f"Return Confirmation: {sec} sec")
        config.set("presence_confirm_sec", sec)

    def _open_phone_pairing_link(self):
        topic = self.entry_topic.get().strip()
        url = notifier.get_ntfy_url(topic)
        webbrowser.open(url)

    def _test_phone_alert(self):
        self._save_settings_from_ui()
        def _bg():
            success = notifier.test_phone_alert()
            if success:
                self.after(0, lambda: self.banner_subtitle.configure(text="✅ Test notification sent to your phone! Check ntfy app/browser."))
            else:
                self.after(0, lambda: self.banner_subtitle.configure(text="❌ Failed to send phone alert. Check internet connection."))
        threading.Thread(target=_bg, daemon=True).start()

    def _test_pc_alert(self):
        self._save_settings_from_ui()
        notifier.play_pc_chime()
        if self.switch_tts.get():
            self.after(400, lambda: notifier.speak_tts("Teacher is back! Break ended."))

    def _launch_region_selector(self):
        def _on_done(region):
            config.set("capture_region", region)
            if region:
                self.region_info_label.configure(text=f"Area: {region[2]}x{region[3]} at ({region[0]}, {region[1]})")
            else:
                self.region_info_label.configure(text="Area: Full Primary Screen")
        RegionSelector(_on_done)

    def _reset_to_fullscreen(self):
        config.set("capture_region", None)
        self.region_info_label.configure(text="Area: Full Primary Screen")

    def _toggle_monitoring(self):
        if self.is_monitoring:
            self._stop_monitoring()
        else:
            self._start_monitoring()

    def _start_monitoring(self):
        self.is_monitoring = True
        self.btn_toggle_monitor.configure(
            text="⏹ STOP MONITORING",
            fg_color="#D32F2F",
            hover_color="#F44336"
        )
        state_machine.start()
        self.monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitor_thread.start()

    def _stop_monitoring(self):
        self.is_monitoring = False
        self.btn_toggle_monitor.configure(
            text="▶ START MONITORING LECTURE",
            fg_color="#00C853",
            hover_color="#00E676"
        )
        state_machine.stop()
        self._update_state_ui(GuardState.IDLE, {})
        self.stopwatch_label.configure(text="")

    def _on_state_changed(self, new_state: GuardState, old_state: GuardState, extra_data: dict):
        self.after(0, lambda: self._update_state_ui(new_state, extra_data))

    def _on_break_alert(self, duration_sec: float):
        # Trigger alerts via Notifier
        notifier.trigger_teacher_returned_alert(duration_sec)
        
        # Log to history
        now_str = datetime.datetime.now().strftime("%H:%M:%S")
        mins = int(duration_sec // 60)
        secs = int(duration_sec % 60)
        dur_str = f"{mins}m {secs}s" if mins > 0 else f"{secs}s"
        log_entry = f"[{now_str}] Break Completed: {dur_str}\n"

        def _log():
            self.history_box.configure(state="normal")
            self.history_box.insert("1.0", log_entry)
            self.history_box.configure(state="disabled")

        self.after(0, _log)

    def _update_state_ui(self, state: GuardState, extra_data: dict):
        if state == GuardState.IDLE:
            self.header_pill.configure(text="IDLE", fg_color="#333338")
            self.status_banner.configure(fg_color="#26262E")
            self.banner_title.configure(text="Monitoring Inactive", text_color="#FFFFFF")
            self.banner_subtitle.configure(text="Click 'Start Monitoring' to begin watching lecture.")
            self.stopwatch_label.configure(text="")

        elif state == GuardState.LECTURING:
            self.header_pill.configure(text="🟢 TEACHING", fg_color="#1B5E20")
            self.status_banner.configure(fg_color="#143D1A")
            self.banner_title.configure(text="Teacher Present on Screen", text_color="#00E676")
            self.banner_subtitle.configure(text="Lecture is actively underway. Monitoring continuously...")
            self.stopwatch_label.configure(text="")

        elif state == GuardState.ABSENCE_DEBOUNCE:
            rem = int(extra_data.get("absence_remaining", 0))
            self.header_pill.configure(text="🟡 CHECKING", fg_color="#E65100")
            self.status_banner.configure(fg_color="#4A2A06")
            self.banner_title.configure(text="Teacher Left Frame", text_color="#FFB74D")
            self.banner_subtitle.configure(text=f"Confirming absence ({rem}s remaining before break is declared)...")
            self.stopwatch_label.configure(text="")

        elif state == GuardState.ON_BREAK:
            self.header_pill.configure(text="🟠 ON BREAK", fg_color="#E65100")
            self.status_banner.configure(fg_color="#5C2508")
            self.banner_title.configure(text="☕ Break in Progress!", text_color="#FF9800")
            self.banner_subtitle.configure(text="Teacher is away. You can safely leave your desk — we will notify you.")

        elif state == GuardState.RETURN_CONFIRMING:
            rem = int(extra_data.get("confirm_remaining", 0))
            self.header_pill.configure(text="🔵 DETECTED", fg_color="#01579B")
            self.status_banner.configure(fg_color="#0A2C4A")
            self.banner_title.configure(text="Teacher Reappearing...", text_color="#29B6F6")
            self.banner_subtitle.configure(text=f"Confirming return ({rem}s)... Alert will sound shortly!")

        elif state == GuardState.ALERTING:
            self.header_pill.configure(text="🚨 RETURNED!", fg_color="#B71C1C")
            self.status_banner.configure(fg_color="#5C0D0D")
            self.banner_title.configure(text="🚨 TEACHER IS BACK!", text_color="#FF5252")
            self.banner_subtitle.configure(text="Alarm triggered! Push sent to phone. Return to your desk!")

    def _update_preview_image(self, bgr_frame):
        """Updates the video preview label with a resized frame."""
        if bgr_frame is None:
            return

        h, w = bgr_frame.shape[:2]
        # Target thumbnail width ~ 580px
        target_w = 580
        aspect = h / max(1, w)
        target_h = int(target_w * aspect)

        # Cap height to 340px
        if target_h > 340:
            target_h = 340
            target_w = int(target_h / aspect)

        resized = cv2.resize(bgr_frame, (target_w, target_h), interpolation=cv2.INTER_AREA)
        rgb_img = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb_img)
        ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(target_w, target_h))

        self.preview_label.configure(image=ctk_img, text="")
        self.preview_label.image = ctk_img

    def _monitoring_loop(self):
        """Background loop executing frame capture, YOLO inference, and state update."""
        detector = get_detector()

        while self.is_monitoring:
            t_start = time.time()

            try:
                # 1. Capture screen
                frame = capture.grab_frame()
                if frame is not None:
                    # 2. YOLO person detection
                    res = detector.detect(frame)
                    person_detected = res["detected"]
                    conf = res["max_conf"]
                    annotated_frame = res["annotated_frame"]

                    # 3. Update state machine
                    state_info = state_machine.update(person_detected, conf)

                    # 4. Schedule UI update
                    def _update_ui(f=annotated_frame, s_info=state_info):
                        if not self.is_monitoring:
                            return
                        self._update_preview_image(f)
                        st = s_info["state"]

                        if st in (GuardState.ON_BREAK, GuardState.RETURN_CONFIRMING):
                            dur = s_info["break_duration"]
                            m = int(dur // 60)
                            s = int(dur % 60)
                            self.stopwatch_label.configure(text=f"⏱️ Break Time: {m:02d}:{s:02d}")
                        elif st == GuardState.ABSENCE_DEBOUNCE:
                            rem = int(s_info.get("absence_remaining", 0))
                            self.banner_subtitle.configure(
                                text=f"Confirming absence ({rem}s remaining before break is declared)..."
                            )
                        elif st == GuardState.RETURN_CONFIRMING:
                            rem = int(s_info.get("confirm_remaining", 0))
                            self.banner_subtitle.configure(
                                text=f"Confirming return ({rem}s)... Alert will sound shortly!"
                            )

                    self.after(0, _update_ui)

            except Exception as e:
                print(f"[MonitoringLoop] Error: {e}")

            # Sleep interval
            interval = float(config.get("check_interval_sec", 1.5))
            elapsed = time.time() - t_start
            sleep_time = max(0.1, interval - elapsed)
            time.sleep(sleep_time)


def run_app():
    app = LectureBreakGuardApp()
    app.mainloop()


if __name__ == "__main__":
    run_app()
