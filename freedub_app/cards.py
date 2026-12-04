"""One card per video in the queue."""
import os
import subprocess
import sys
import tempfile
from tkinter import filedialog

import customtkinter as ctk

from . import theme as T

SUB_AUTO = "Subtitles: make them"
SUB_PICK = "Choose a file..."
MUSIC_SAME = "Background: as settings"
MUSIC_CHOICES = [MUSIC_SAME, "Keep music (remove voices)", "Original sound, quiet", "Voice only",
                 "Choose a music file..."]
MUSIC_IDS = {"Keep music (remove voices)": "music", "Original sound, quiet": "original", "Voice only": "none"}
VOICE_SAME = "Voice: as settings"


def open_path(p):
    try:
        if sys.platform.startswith("win"):
            os.startfile(p)                                  # noqa: S606
        elif sys.platform == "darwin":
            subprocess.Popen(["open", p])
        else:
            subprocess.Popen(["xdg-open", p])
    except OSError:
        pass


def nice_time(sec):
    sec = int(sec or 0)
    return f"{sec // 60}:{sec % 60:02d}"


def srt_files_for(video):
    d, stem = os.path.dirname(video), os.path.splitext(os.path.basename(video))[0]
    try:
        return sorted(f for f in os.listdir(d) if f.lower().endswith(".srt") and f.startswith(stem))
    except OSError:
        return []


def chip_menu(master, values, command, width=190):
    return ctk.CTkOptionMenu(master, values=values, command=command, width=width, height=28,
                             font=T.font(12), dropdown_font=T.font(12), fg_color=T.CHIP,
                             button_color=T.CHIP, button_hover_color=T.CHIP_HOVER, text_color=T.TEXT,
                             dynamic_resizing=False)


class VideoCard(ctk.CTkFrame):
    def __init__(self, master, app, row):
        super().__init__(master, fg_color=T.CARD, corner_radius=14, border_width=1, border_color=T.CARD_BORDER)
        self.app, self.row = app, row
        self.grid_columnconfigure(1, weight=1)

        self.thumb = ctk.CTkLabel(self, text="🎬", width=128, height=72, fg_color=T.CHIP, corner_radius=10,
                                  font=T.font(24))
        self.thumb.grid(row=0, column=0, rowspan=2, padx=(12, 12), pady=(12, 0), sticky="nw")

        name = os.path.basename(row["video"])
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.grid(row=0, column=1, sticky="ew", padx=(0, 10), pady=(14, 0))
        top.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(top, text=name if len(name) < 48 else name[:45] + "...", font=T.font(14, "bold"),
                     text_color=T.TEXT, anchor="w").grid(row=0, column=0, sticky="w")
        self.close = ctk.CTkButton(top, text="✕", width=28, height=28, fg_color="transparent",
                                   hover_color=T.CHIP_HOVER, text_color=T.MUTED, command=lambda: app.remove(row["id"]))
        self.close.grid(row=0, column=1, sticky="e")
        self.meta = ctk.CTkLabel(self, text="reading video...", font=T.font(12), text_color=T.MUTED, anchor="w")
        self.meta.grid(row=1, column=1, sticky="nw", pady=(0, 2))

        chips = ctk.CTkFrame(self, fg_color="transparent")
        chips.grid(row=2, column=0, columnspan=2, sticky="ew", padx=12, pady=(10, 0))
        chips.grid_columnconfigure((0, 1, 2), weight=1, uniform="c")
        found = srt_files_for(row["video"])
        self.sub_values = [SUB_AUTO] + [f"Use {f}" for f in found] + [SUB_PICK]
        self.sub = chip_menu(chips, self.sub_values, self.on_sub, 150)
        self.sub.grid(row=0, column=0, padx=(0, 6), sticky="ew")
        self.music = chip_menu(chips, MUSIC_CHOICES, self.on_music, 150)
        self.music.grid(row=0, column=1, padx=(0, 6), sticky="ew")
        self.voice = chip_menu(chips, [VOICE_SAME], self.on_voice, 150)
        self.voice.grid(row=0, column=2, sticky="ew")
        self.sub.set(self.sub_values[1] if found else SUB_AUTO)
        self.on_sub(self.sub.get(), quiet=True)
        self.music.set(MUSIC_SAME)

        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.grid(row=3, column=0, columnspan=2, sticky="ew", padx=12, pady=(4, 12))
        bottom.grid_columnconfigure(0, weight=1)
        self.status = ctk.CTkLabel(bottom, text="Ready", font=T.font(12), text_color=T.MUTED, anchor="w")
        self.status.grid(row=0, column=0, sticky="ew")
        self.actions = ctk.CTkFrame(bottom, fg_color="transparent", width=1, height=1)
        self.bar = ctk.CTkProgressBar(bottom, height=6, progress_color=T.ACCENT)
        self.bar.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        self.bar.set(0)
        self.load_info()

    # ------------------------------------------------------------ chips
    def on_sub(self, value, quiet=False):
        r = self.row
        r["srt"] = r["source_srt"] = None
        if value == SUB_PICK:
            p = filedialog.askopenfilename(title="Subtitles for " + os.path.basename(r["video"]),
                                           filetypes=[("Subtitles", "*.srt"), ("All files", "*.*")],
                                           initialdir=os.path.dirname(r["video"]))
            if not p:
                self.sub.set(SUB_AUTO)
                return
            label = f"Use {os.path.basename(p)}"
            if label not in self.sub_values:
                self.sub_values.insert(-1, label)
                self.sub.configure(values=self.sub_values)
            self.sub.set(label)
            value = label
            r["_picked_" + label] = p
        if value.startswith("Use "):
            p = r.get("_picked_" + value) or os.path.join(os.path.dirname(r["video"]), value[4:])
            if self.app.looks_translated(p):
                r["srt"] = p
            else:
                r["source_srt"] = p

    def on_music(self, value):
        r = self.row
        if value == "Choose a music file...":
            p = filedialog.askopenfilename(title="Background music",
                                           filetypes=[("Audio", "*.mp3 *.wav *.m4a *.aac *.flac *.ogg"),
                                                      ("All files", "*.*")])
            if not p:
                self.music.set(MUSIC_SAME)
                r["music"] = None
                return
            label = "🎵 " + os.path.basename(p)[:24]
            self.music.configure(values=[label] + MUSIC_CHOICES)
            self.music.set(label)
            r["music"] = p
        elif value == MUSIC_SAME:
            r["music"] = None
        elif value in MUSIC_IDS:
            r["music"] = MUSIC_IDS[value]

    def on_voice(self, value):
        self.row["voice"] = None if value == VOICE_SAME else self.app.voice_ids.get(value, value)

    def set_voice_choices(self, labels):
        cur = self.voice.get()
        self.voice.configure(values=[VOICE_SAME] + labels)
        if cur not in labels:
            self.voice.set(VOICE_SAME)
            self.row["voice"] = None

    # ------------------------------------------------------------ info
    def load_info(self):
        def work():
            from freedub.util import find_ffmpeg, media_seconds, video_info, run
            ff = find_ffmpeg()
            if not ff:
                self.app.post(lambda: self.meta.configure(text="ffmpeg not found"))
                return
            dur = media_seconds(ff, self.row["video"]) or 0
            w, h, _ = video_info(ff, self.row["video"])
            size = os.path.getsize(self.row["video"]) / 1e6
            self.row["duration"] = dur
            png = os.path.join(tempfile.gettempdir(), f"freedub_thumb_{abs(hash(self.row['video']))}.png")
            run([ff, "-y", "-v", "error", "-ss", f"{max(0.0, dur * 0.15):.1f}", "-i", self.row["video"],
                 "-frames:v", "1", "-vf", "scale=320:-2", png], capture_output=True)
            self.app.post(lambda: self.show_info(dur, w, h, size, png))
        self.app.pool.submit(work)

    def show_info(self, dur, w, h, size, png):
        self.meta.configure(text=f"{nice_time(dur)}  ·  {w}x{h}  ·  {size:.0f} MB")
        try:
            from PIL import Image
            im = Image.open(png)
            im.load()
            ratio = im.width / max(1, im.height)
            tw, th = (128, int(128 / ratio)) if ratio >= 16 / 9 else (int(72 * ratio), 72)
            self.thumb.configure(image=ctk.CTkImage(light_image=im, dark_image=im, size=(tw, th)), text="")
        except Exception:                                    # noqa: BLE001
            pass

    # ------------------------------------------------------------ status
    def set_status(self, text, progress=None, kind="run"):
        color = {"run": T.TEXT, "done": T.GOOD, "fail": T.BAD, "idle": T.MUTED, "wait": T.WARN}.get(kind, T.TEXT)
        self.status.configure(text=text, text_color=color)
        if progress is not None:
            self.bar.set(max(0.0, min(1.0, progress)))
        if kind == "done":
            self.bar.configure(progress_color=T.GOOD)
            self.bar.set(1)
        elif kind == "fail":
            self.bar.configure(progress_color=T.BAD)
        else:
            self.bar.configure(progress_color=T.ACCENT)

    def show_results(self, result):
        for w in self.actions.winfo_children():
            w.destroy()
        self.actions.grid(row=0, column=1, sticky="e")
        if result.get("video"):
            ctk.CTkButton(self.actions, text="▶ Play", width=70, height=26, fg_color=T.ACCENT, hover_color=T.ACCENT_HOVER,
                          font=T.font(12, "bold"), command=lambda: open_path(result["video"])).pack(side="left", padx=3)
        folder = os.path.dirname(result.get("video") or result.get("srt") or self.row["video"])
        ctk.CTkButton(self.actions, text="📁 Folder", width=80, height=26, fg_color=T.CHIP, hover_color=T.CHIP_HOVER,
                      text_color=T.TEXT, font=T.font(12), command=lambda: open_path(folder)).pack(side="left", padx=3)

    def lock(self, on):
        st = "disabled" if on else "normal"
        for w in (self.sub, self.music, self.voice, self.close):
            w.configure(state=st)
