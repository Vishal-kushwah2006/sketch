"""Main window: navigation, pages, background processing and export."""
import os
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, replace
from tkinter import filedialog, messagebox

import customtkinter as ctk
from PIL import Image
from tkinterdnd2 import DND_FILES, TkinterDnD

from .processing import STYLES, Settings, convert, load_image
from .widgets import CompareView

SIDE, CARD, ACCENT, HOVER = "#0c0d11", "#181a21", "#7c5cff", "#22b8e6"
NAV = [("⌂", "Home"), ("✎", "Photo to Sketch"), ("▦", "Sketch Styles"),
       ("◷", "Recent Projects"), ("⚙", "Settings"), ("ⓘ", "About")]


def button(master, text, command, primary=False, **kw):
    return ctk.CTkButton(master, text=text, command=command, corner_radius=10, height=36,
                         fg_color=ACCENT if primary else "#262936",
                         hover_color=HOVER if primary else "#353a4c", **kw)


def title(master, text):
    ctk.CTkLabel(master, text=text, font=("Segoe UI", 26, "bold")).pack(
        anchor="w", padx=24, pady=(20, 8))


class SketchStudio(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self):
        ctk.set_appearance_mode("dark")
        super().__init__(fg_color="#101116")
        self.TkdndVersion = TkinterDnD._require(self)
        self.title("Sketch Studio")
        self.geometry("1280x780")
        self.minsize(1040, 660)

        self.original = self.preview = self.result = self.project = None
        self.history = []
        self.settings = Settings()
        self.style = ctk.StringVar(value=STYLES[0])
        self.preview_size = ctk.StringVar(value="1400")
        self.export_dir = os.path.expanduser("~")
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.job, self._pending = 0, None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_sidebar()
        self.pages = {name: ctk.CTkFrame(self, fg_color="transparent") for _, name in NAV}
        for build in (self._home, self._studio, self._styles, self._recent,
                      self._prefs, self._about):
            build()
        self.drop_target_register(DND_FILES)
        self.dnd_bind("<<Drop>>", lambda e: self.load(self.tk.splitlist(e.data)[0]))
        self.bind("<Control-o>", lambda e: self.open_file())
        self.bind("<Control-s>", lambda e: self.export())
        self.show("Home")
        self.attributes("-alpha", 0.0)
        self._fade(0.0)

    def _fade(self, alpha):
        self.attributes("-alpha", min(alpha, 1.0))
        if alpha < 1:
            self.after(16, self._fade, alpha + 0.08)

    # ---------- layout ----------
    def _build_sidebar(self):
        bar = ctk.CTkFrame(self, width=210, fg_color=SIDE, corner_radius=0)
        bar.grid(row=0, column=0, sticky="ns")
        ctk.CTkLabel(bar, text="✐ Sketch Studio", text_color=ACCENT,
                     font=("Segoe UI", 20, "bold")).pack(padx=20, pady=(24, 24))
        self.nav = {}
        for icon, name in NAV:
            b = ctk.CTkButton(bar, text=f"  {icon}   {name}", anchor="w", width=186, height=40,
                              fg_color="transparent", hover_color="#262936",
                              command=lambda n=name: self.show(n))
            b.pack(padx=12, pady=3)
            self.nav[name] = b

    def show(self, name):
        for key, page in self.pages.items():
            page.grid_forget()
            self.nav[key].configure(fg_color="#2b2350" if key == name else "transparent")
        self.pages[name].grid(row=0, column=1, sticky="nsew")
        if name == "Sketch Styles":
            self._refresh_styles()
        elif name == "Recent Projects":
            self._refresh_recent()

    def _home(self):
        p = self.pages["Home"]
        box = ctk.CTkFrame(p, fg_color=CARD, corner_radius=24)
        box.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.75, relheight=0.6)
        for text, size in (("Welcome to Sketch Studio", 34),
                           ("Turn a photograph into a pencil drawing.\n"
                            "Drop an image anywhere in this window to begin.", 15)):
            ctk.CTkLabel(box, text=text, font=("Segoe UI", size)).pack(pady=(40, 0))
        button(box, "⤒  Open photo", self.open_file, True, width=220).pack(pady=36)

    def _studio(self):
        p = self.pages["Photo to Sketch"]
        p.grid_columnconfigure(0, weight=1)
        p.grid_rowconfigure(1, weight=1)
        top = ctk.CTkFrame(p, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=14, pady=12)
        button(top, "⤒ Open photo", self.open_file, True, width=120).pack(side="left")
        mode = ctk.CTkSegmentedButton(top, values=["Slider", "Side by side"],
                                      selected_color=ACCENT, command=self._set_mode)
        mode.set("Slider")
        mode.pack(side="left", padx=10)
        for text, cmd in (("−", lambda: self.view.zoom_by(0.8)),
                          ("+", lambda: self.view.zoom_by(1.25)),
                          ("⛶", self.fullscreen)):
            button(top, text, cmd, width=40).pack(side="left", padx=3)
        button(top, "Clear all", self.clear, width=80).pack(side="right")

        self.view = CompareView(p)
        self.view.grid(row=1, column=0, sticky="nsew", padx=14)
        self.view.drop_target_register(DND_FILES)
        self.view.dnd_bind("<<Drop>>", lambda e: self.load(self.tk.splitlist(e.data)[0]))
        self.progress = ctk.CTkProgressBar(p, mode="indeterminate", progress_color=HOVER)
        self.status = ctk.CTkLabel(p, text="Open a photo to start.", text_color="#9a9cab")
        self.status.grid(row=3, column=0, pady=4)

        panel = ctk.CTkScrollableFrame(p, width=250, fg_color=CARD, corner_radius=16)
        panel.grid(row=0, column=1, rowspan=4, sticky="ns", padx=(0, 14), pady=14)
        ctk.CTkLabel(panel, text="Sketch style").pack(anchor="w")
        ctk.CTkOptionMenu(panel, values=STYLES, variable=self.style, fg_color="#262936",
                          button_color=ACCENT, command=lambda _: self.render()).pack(fill="x")
        self.sliders = {}
        for key, value in asdict(Settings()).items():
            label = {"edges": "Edge detection", "detail": "Detail enhancement",
                     "intensity": "Sketch intensity"}.get(key, key.title())
            ctk.CTkLabel(panel, text=label).pack(anchor="w", pady=(10, 0))
            sl = ctk.CTkSlider(panel, from_=0, to=100, progress_color=ACCENT,
                               button_color=HOVER, command=lambda v, k=key: self._slide(k, v))
            sl.set(value)
            sl.pack(fill="x")
            self.sliders[key] = sl
        button(panel, "↺ Reset settings", self.reset).pack(fill="x", pady=14)
        self.quality_label = ctk.CTkLabel(panel, text="JPG quality: 95")
        self.quality_label.pack(anchor="w")
        self.quality = ctk.CTkSlider(
            panel, from_=50, to=100, progress_color=ACCENT,
            command=lambda v: self.quality_label.configure(text=f"JPG quality: {int(v)}"))
        self.quality.set(95)
        self.quality.pack(fill="x")
        button(panel, "⤓ Download sketch", self.export, True).pack(fill="x", pady=14)

    def _styles(self):
        p = self.pages["Sketch Styles"]
        title(p, "Sketch styles")
        grid = ctk.CTkFrame(p, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=16)
        self.cards = {}
        for i, name in enumerate(STYLES):
            grid.grid_columnconfigure(i % 4, weight=1)
            card = button(grid, name, lambda n=name: self._pick(n), compound="top")
            card.configure(height=220)
            card.grid(row=i // 4, column=i % 4, padx=8, pady=8, sticky="ew")
            self.cards[name] = card

    def _refresh_styles(self):
        if self.preview is None:
            return
        small = self.preview.copy()
        small.thumbnail((420, 420))
        for name, card in self.cards.items():
            img = convert(small, name, self.settings)
            scale = min(180 / img.width, 160 / img.height)
            size = (int(img.width * scale), int(img.height * scale))
            card.configure(image=ctk.CTkImage(img, size=size))

    def _recent(self):
        p = self.pages["Recent Projects"]
        title(p, "Recent projects (this session)")
        self.recent_list = ctk.CTkScrollableFrame(p, fg_color="transparent")
        self.recent_list.pack(fill="both", expand=True, padx=16, pady=8)

    def _refresh_recent(self):
        for child in self.recent_list.winfo_children():
            child.destroy()
        if not self.history:
            ctk.CTkLabel(self.recent_list, text="Photos you open will appear here.").pack(pady=30)
        for item in reversed(self.history):
            icon = ctk.CTkImage(item["thumb"], size=item["thumb"].size)
            button(self.recent_list, f"  {os.path.basename(item['path'])}  ({item['style']})",
                   lambda i=item: self.load(i["path"], i), image=icon, anchor="w"
                   ).pack(fill="x", pady=4)

    def _prefs(self):
        p = self.pages["Settings"]
        title(p, "Settings")
        ctk.CTkLabel(p, text="Preview size in pixels (export is always full resolution)").pack(
            anchor="w", padx=24)
        ctk.CTkOptionMenu(p, values=["900", "1400", "2000"], variable=self.preview_size,
                          command=lambda _: self._make_preview()).pack(anchor="w", padx=24, pady=8)
        self.dir_label = ctk.CTkLabel(p, text=f"Save folder: {self.export_dir}")
        self.dir_label.pack(anchor="w", padx=24, pady=(16, 4))
        button(p, "Choose folder", self._choose_dir).pack(anchor="w", padx=24)

    def _about(self):
        p = self.pages["About"]
        title(p, "About")
        ctk.CTkLabel(p, justify="left", text=(
            "Sketch Studio 1.0\nBuilt with Python, CustomTkinter, OpenCV, Pillow and NumPy.\n"
            "Your photos are processed on this computer and never uploaded.\n\n"
            "Ctrl+O opens a photo. Ctrl+S saves the sketch.\n"
            "Scroll to zoom, drag to pan, drag the handle to compare.")).pack(anchor="w", padx=24)

    # ---------- actions ----------
    def open_file(self):
        path = filedialog.askopenfilename(
            filetypes=[("Images", "*.jpg *.jpeg *.png *.webp")])
        if path:
            self.load(path)

    def load(self, path, item=None):
        try:
            image = load_image(path)
        except Exception as exc:
            messagebox.showerror("Could not open image", str(exc))
            return
        self.original = image
        if item:
            self.project = item
            self.style.set(item["style"])
            self.settings = replace(item["settings"])
        else:
            thumb = image.copy()
            thumb.thumbnail((56, 56))
            self.project = {"path": path, "thumb": thumb, "style": self.style.get(),
                            "settings": replace(self.settings)}
            self.history.append(self.project)
        for key, slider in self.sliders.items():
            slider.set(getattr(self.settings, key))
        self.show("Photo to Sketch")
        self._make_preview()

    def _make_preview(self):
        if self.original is None:
            return
        size = int(self.preview_size.get())
        self.preview = self.original.copy()
        self.preview.thumbnail((size, size))
        self.result = None
        self.view.zoom, self.view.pan = 1.0, [0, 0]
        self.render()

    def _slide(self, key, value):
        setattr(self.settings, key, value)
        if self._pending:
            self.after_cancel(self._pending)
        self._pending = self.after(200, self.render)

    def _busy(self, text):
        self.status.configure(text=text)
        self.progress.grid(row=2, column=0, sticky="ew", padx=14, pady=(8, 0))
        self.progress.start()

    def _idle(self, text):
        self.progress.stop()
        self.progress.grid_forget()
        self.status.configure(text=text)

    def _run(self, work, done):
        """Run work off the UI thread and poll, since Tk is not thread-safe."""
        future = self.pool.submit(work)

        def poll():
            if not future.done():
                self.after(60, poll)
            elif future.exception():
                self._idle("Processing failed.")
                messagebox.showerror("Processing failed", str(future.exception()))
            else:
                done(future.result())
        poll()

    def render(self):
        if self.preview is None:
            return
        self.job += 1
        job, image, style = self.job, self.preview, self.style.get()
        settings = replace(self.settings)
        self.project.update(style=style, settings=settings)
        self._busy("Drawing your sketch…")

        def done(result):
            if job == self.job and result is not None:  # ignore stale jobs
                self.result = result
                self.view.set_images(image, result)
                w, h = self.original.size
                self._idle(f"{style}, original {w} × {h} px")
        # Skip queued work that a newer change has already replaced
        self._run(lambda: convert(image, style, settings) if job == self.job else None, done)

    def export(self):
        if self.result is None:
            messagebox.showinfo("Nothing to save", "Open a photo first.")
            return
        stem = os.path.splitext(os.path.basename(self.project["path"]))[0]
        path = filedialog.asksaveasfilename(
            initialdir=self.export_dir, initialfile=f"{stem}_sketch.png",
            defaultextension=".png", filetypes=[("PNG", "*.png"), ("JPG", "*.jpg *.jpeg")])
        if not path:
            return
        if not path.lower().endswith((".png", ".jpg", ".jpeg")):
            messagebox.showerror("Unsupported format", "Save as .png or .jpg.")
            return
        image, style = self.original, self.style.get()
        settings, quality = replace(self.settings), int(self.quality.get())

        def work():
            out = convert(image, style, settings)
            options = {} if path.lower().endswith(".png") else {"quality": quality}
            out.save(path, **options)
            return path
        self._busy("Saving at full resolution…")
        self._run(work, lambda p: self._idle(f"Saved to {p}"))

    def _set_mode(self, mode):
        self.view.mode = mode
        self.view.redraw()

    def fullscreen(self):
        if self.result is None:
            return
        win = ctk.CTkToplevel(self)
        win.title("Preview (Esc to close)")
        view = CompareView(win)
        view.mode = self.view.mode
        view.pack(fill="both", expand=True)
        view.set_images(self.view.before, self.view.after_img, keep_view=False)
        win.bind("<Escape>", lambda e: win.destroy())
        win.after(200, lambda: (win.attributes("-fullscreen", True), win.focus_force()))

    def _pick(self, name):
        self.style.set(name)
        self.show("Photo to Sketch")
        self.render()

    def reset(self):
        self.settings = Settings()
        for key, slider in self.sliders.items():
            slider.set(getattr(self.settings, key))
        self.render()

    def _choose_dir(self):
        folder = filedialog.askdirectory(initialdir=self.export_dir)
        if folder:
            self.export_dir = folder
            self.dir_label.configure(text=f"Save folder: {folder}")

    def clear(self):
        self.job += 1
        self.original = self.preview = self.result = self.project = None
        self.history.clear()
        self.view.set_images(None, None, keep_view=False)
        for card in self.cards.values():
            card.configure(image=None)
        self.reset()
        self._idle("Open a photo to start.")
