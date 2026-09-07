import tkinter as tk
from typing import Callable, Optional


class RegionSelector:
    """
    Creates a semi-transparent full-screen overlay allowing the user
    to click and drag a rectangle to select a monitoring region.
    """

    def __init__(self, on_selected: Callable[[Optional[list]], None]):
        self.on_selected = on_selected
        self.root = tk.Toplevel()
        self.root.title("LectureBreakGuard - Select Video Area")
        self.root.attributes("-fullscreen", True)
        self.root.attributes("-alpha", 0.35)
        self.root.attributes("-topmost", True)
        self.root.config(bg="black", cursor="cross")

        self.canvas = tk.Canvas(self.root, cursor="cross", bg="black", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Instructions label
        self.inst = tk.Label(
            self.root,
            text="🎯 Click and drag around the YouTube Lecture / Video Player\nPress ESC to cancel or use Full Screen",
            font=("Segoe UI", 16, "bold"),
            fg="#00E676",
            bg="black"
        )
        self.inst.place(relx=0.5, rely=0.08, anchor=tk.CENTER)

        self.start_x = 0
        self.start_y = 0
        self.rect_id = None
        self.text_id = None

        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.root.bind("<Escape>", self._on_escape)

    def _on_press(self, event):
        self.start_x = event.x
        self.start_y = event.y
        if self.rect_id:
            self.canvas.delete(self.rect_id)
        if self.text_id:
            self.canvas.delete(self.text_id)
        self.rect_id = self.canvas.create_rectangle(
            self.start_x, self.start_y, self.start_x, self.start_y,
            outline="#00E676", width=3, fill="#00E676", stipple="gray25"
        )

    def _on_drag(self, event):
        cur_x, cur_y = event.x, event.y
        self.canvas.coords(self.rect_id, self.start_x, self.start_y, cur_x, cur_y)
        w = abs(cur_x - self.start_x)
        h = abs(cur_y - self.start_y)
        if self.text_id:
            self.canvas.delete(self.text_id)
        self.text_id = self.canvas.create_text(
            max(self.start_x, cur_x) - 40,
            max(self.start_y, cur_y) + 20,
            text=f"{w} x {h} px",
            font=("Segoe UI", 12, "bold"),
            fill="#FFFFFF"
        )

    def _on_release(self, event):
        end_x, end_y = event.x, event.y
        x = min(self.start_x, end_x)
        y = min(self.start_y, end_y)
        w = abs(end_x - self.start_x)
        h = abs(end_y - self.start_y)

        self.root.destroy()
        # Only select if region has significant size (e.g. > 50x50 px)
        if w > 50 and h > 50:
            self.on_selected([x, y, w, h])
        else:
            self.on_selected(None)

    def _on_escape(self, event):
        self.root.destroy()
        self.on_selected(None)
