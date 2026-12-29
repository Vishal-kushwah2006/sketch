"""Before/after canvas with split slider, side-by-side, zoom and pan."""
import tkinter as tk
from PIL import Image, ImageTk

BG, ACCENT = "#101116", "#7c5cff"


class CompareView(tk.Canvas):
    def __init__(self, master, **kw):
        super().__init__(master, bg=BG, highlightthickness=0, **kw)
        self.before = self.after_img = None
        self.mode, self.split, self.zoom, self.pan = "Slider", 0.5, 1.0, [0, 0]
        self._photos, self._last = [], (0, 0)
        self.bind("<Configure>", lambda e: self.redraw())
        self.bind("<Button-1>", self._press)
        self.bind("<B1-Motion>", self._drag)
        self.bind("<MouseWheel>", lambda e: self.zoom_by(1.15 if e.delta > 0 else 1 / 1.15))
        self.bind("<Button-4>", lambda e: self.zoom_by(1.15))
        self.bind("<Button-5>", lambda e: self.zoom_by(1 / 1.15))

    def set_images(self, before, after, keep_view=True):
        self.before, self.after_img = before, after
        if not keep_view:
            self.zoom, self.pan = 1.0, [0, 0]
        self.redraw()

    def zoom_by(self, factor):
        self.zoom = min(8.0, max(1.0, self.zoom * factor))
        if self.zoom == 1:
            self.pan = [0, 0]
        self.redraw()

    def _press(self, e):
        self._last = (e.x, e.y)
        self._on_handle = (self.mode == "Slider"
                           and abs(e.x - self.split * self.winfo_width()) < 25)

    def _drag(self, e):
        if self._on_handle:
            self.split = min(1, max(0, e.x / self.winfo_width()))
        else:
            self.pan[0] += e.x - self._last[0]
            self.pan[1] += e.y - self._last[1]
            self._last = (e.x, e.y)
        self.redraw()

    def _render(self, img, w, h):
        """Render only the visible part of img into a w x h pane."""
        scale = min(w / img.width, h / img.height) * self.zoom
        x0 = (w - img.width * scale) / 2 + self.pan[0]
        y0 = (h - img.height * scale) / 2 + self.pan[1]
        pane = Image.new("RGB", (w, h), BG)
        left, top = max(0, -x0 / scale), max(0, -y0 / scale)
        right = min(img.width, (w - x0) / scale)
        bottom = min(img.height, (h - y0) / scale)
        if right > left and bottom > top:
            size = (max(1, round((right - left) * scale)), max(1, round((bottom - top) * scale)))
            part = img.resize(size, Image.BILINEAR, box=(left, top, right, bottom))
            pane.paste(part, (round(max(0, x0)), round(max(0, y0))))
        return pane

    def _show(self, img, x):
        photo = ImageTk.PhotoImage(img)
        self._photos.append(photo)
        self.create_image(x, 0, image=photo, anchor="nw")

    def redraw(self):
        self.delete("all")
        self._photos = []
        w, h = self.winfo_width(), self.winfo_height()
        if w < 20 or h < 20:
            return
        if self.before is None:
            self.create_text(w / 2, h / 2, fill="#9a9cab", font=("Segoe UI", 16),
                             justify="center", text="⤓\nDrop a photo here\nor choose Open photo")
            return
        if self.mode == "Side by side":
            self._show(self._render(self.before, w // 2 - 2, h), 0)
            self._show(self._render(self.after_img, w // 2 - 2, h), w // 2 + 2)
        else:
            x = int(w * self.split)
            view = self._render(self.after_img, w, h)
            if x > 0:
                view.paste(self._render(self.before, w, h).crop((0, 0, x, h)), (0, 0))
            self._show(view, 0)
            self.create_line(x, 0, x, h, fill=ACCENT, width=3)
            self.create_oval(x - 14, h / 2 - 14, x + 14, h / 2 + 14, fill=ACCENT, outline="white")
            self.create_text(x, h / 2, text="↔", fill="white")
        for text, tx, anchor in (("Original", 12, "nw"), ("Sketch", w - 12, "ne")):
            self.create_text(tx, 10, text=text, anchor=anchor, fill=ACCENT,
                             font=("Segoe UI", 12, "bold"))
