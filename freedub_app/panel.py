"""The settings panel on the right of the main window."""
import os
from tkinter import filedialog

import customtkinter as ctk

from . import theme as T
from freedub.languages import SOURCE_LANGS, TARGET_LANGS

MAKE = {"Dubbed video": "dub", "Subtitles only": "subs", "Just .srt": "srt"}
ENGINES = {"Free (Edge)": "edge", "Google": "google", "ElevenLabs": "elevenlabs", "OpenAI": "openai", "Custom": "custom"}
FIT = {"Slow the video": "slow", "Speed up voice": "speed"}
BG = {"Keep music": "music", "Original, quiet": "original", "Voice only": "none"}


def rev(d, v):
    return next((k for k, x in d.items() if x == v), next(iter(d)))


def seg(master, values, command):
    return ctk.CTkSegmentedButton(master, values=values, command=command, height=32, font=T.font(12),
                                  selected_color=T.ACCENT, selected_hover_color=T.ACCENT_HOVER,
                                  unselected_color=T.CHIP, unselected_hover_color=T.CHIP_HOVER,
                                  text_color=("#16171C", "#ECEDF2"), fg_color=T.CHIP)


def menu(master, values, command, width=150):
    return ctk.CTkOptionMenu(master, values=values, command=command, width=width, height=32, font=T.font(13),
                             dropdown_font=T.font(13), fg_color=T.CHIP, button_color=T.CHIP,
                             button_hover_color=T.CHIP_HOVER, text_color=T.TEXT, dynamic_resizing=False)


class SettingsPanel(ctk.CTkScrollableFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=T.PANEL, corner_radius=16, width=390)
        self.app, s = app, app.s
        self.grid_columnconfigure(0, weight=1)
        self._r = 0

        # what to make
        self.section("What to make")
        self.make = seg(self, list(MAKE), lambda v: self.put("make", MAKE[v]))
        self.make.set(rev(MAKE, s.get("make", "dub")))
        self.add(self.make)

        # languages
        self.section("Languages")
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid_columnconfigure((0, 2), weight=1)
        self.src = menu(row, SOURCE_LANGS, lambda v: self.put("source_lang", v), 150)
        self.src.set(s["source_lang"])
        self.src.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(row, text="→", font=T.font(18, "bold"), text_color=T.ACCENT).grid(row=0, column=1, padx=8)
        self.tgt = menu(row, TARGET_LANGS, self.on_target, 150)
        self.tgt.set(s["target_lang"])
        self.tgt.grid(row=0, column=2, sticky="ew")
        self.add(row)
        self.hint("Original language  →  New language")

        # voice
        self.section("Voice")
        self.engine = seg(self, list(ENGINES), self.on_engine)
        self.engine.set(rev(ENGINES, s["voice_engine"]))
        self.add(self.engine)
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid_columnconfigure(1, weight=1)
        self.gender = seg(row, ["Male", "Female"], self.on_gender)
        self.gender.set(s["gender"])
        self.gender.grid(row=0, column=0, padx=(0, 8))
        self.voice = ctk.CTkComboBox(row, values=["Automatic"], command=self.on_voice, height=32, font=T.font(12),
                                     dropdown_font=T.font(12), button_color=T.CHIP, border_color=T.CARD_BORDER)
        self.voice.grid(row=0, column=1, sticky="ew")
        self.voice.bind("<FocusOut>", lambda e: self.on_voice(self.voice.get()))
        self.voice.bind("<Return>", lambda e: self.on_voice(self.voice.get()))
        self.add(row, pady=(8, 0))
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid_columnconfigure(1, weight=1)
        self.preview = ctk.CTkButton(row, text="▶  Hear it", width=96, height=30, fg_color=T.ACCENT_SOFT,
                                     hover_color=T.CHIP_HOVER, text_color=T.ACCENT, font=T.font(12, "bold"),
                                     command=app.preview_voice)
        self.preview.grid(row=0, column=0, padx=(0, 10))
        self.rate_lbl = ctk.CTkLabel(row, text="", font=T.font(12), text_color=T.MUTED, width=90, anchor="w")
        self.rate_lbl.grid(row=0, column=2)
        self.rate = ctk.CTkSlider(row, from_=-20, to=40, number_of_steps=12, command=self.on_rate,
                                  button_color=T.ACCENT, button_hover_color=T.ACCENT_HOVER, progress_color=T.ACCENT)
        self.rate.set(s["voice_rate"])
        self.rate.grid(row=0, column=1, sticky="ew")
        self.on_rate(s["voice_rate"])
        self.add(row, pady=(8, 0))

        # timing
        self.section("When the new voice runs long")
        self.fit = seg(self, list(FIT), lambda v: self.put("fit", FIT[v]))
        self.fit.set(rev(FIT, s["fit"]))
        self.add(self.fit)
        self.hint("Slow the video keeps the voice natural (like pyVideoTrans).")
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(row, text="Video speed", font=T.font(13), text_color=T.TEXT).grid(row=0, column=0, padx=(0, 10))
        self.speed = ctk.CTkSlider(row, from_=1.0, to=1.3, number_of_steps=6, command=self.on_speed,
                                   button_color=T.ACCENT, button_hover_color=T.ACCENT_HOVER, progress_color=T.ACCENT)
        self.speed.set(s["speed"])
        self.speed.grid(row=0, column=1, sticky="ew")
        self.speed_lbl = ctk.CTkLabel(row, text="", font=T.font(12, "bold"), text_color=T.ACCENT, width=50)
        self.speed_lbl.grid(row=0, column=2)
        self.on_speed(s["speed"])
        self.add(row, pady=(10, 0))

        # sound
        self.section("Background sound")
        self.bg = seg(self, list(BG), lambda v: self.put("background", BG[v]))
        self.bg.set(rev(BG, s["background"]))
        self.add(self.bg)
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(row, text="Volume", font=T.font(13), text_color=T.TEXT).grid(row=0, column=0, padx=(0, 10))
        self.vol = ctk.CTkSlider(row, from_=0.05, to=0.8, command=lambda v: self.put("music_volume", round(float(v), 2)),
                                 button_color=T.ACCENT, button_hover_color=T.ACCENT_HOVER, progress_color=T.ACCENT)
        self.vol.set(s["music_volume"])
        self.vol.grid(row=0, column=1, sticky="ew")
        self.add(row, pady=(8, 0))
        self.hint("Keep music removes the original voices and keeps music and sound effects.")

        # subtitles & look
        self.section("Subtitles and look")
        self.burn = self.switch("Subtitles on the video", "burn_subs")
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(row, text="Size", font=T.font(13), text_color=T.TEXT).grid(row=0, column=0, padx=(0, 10))
        self.size = ctk.CTkSlider(row, from_=8, to=26, number_of_steps=18, command=lambda v: self.put("sub_size", int(v)),
                                  button_color=T.ACCENT, button_hover_color=T.ACCENT_HOVER, progress_color=T.ACCENT)
        self.size.set(s["sub_size"])
        self.size.grid(row=0, column=1, sticky="ew")
        ctk.CTkLabel(row, text="Height", font=T.font(13), text_color=T.TEXT).grid(row=1, column=0, padx=(0, 10), pady=(6, 0))
        self.margin = ctk.CTkSlider(row, from_=10, to=200, command=lambda v: self.put("sub_margin", int(v)),
                                    button_color=T.ACCENT, button_hover_color=T.ACCENT_HOVER, progress_color=T.ACCENT)
        self.margin.set(s["sub_margin"])
        self.margin.grid(row=1, column=1, sticky="ew", pady=(6, 0))
        self.add(row, pady=(6, 0))
        self.small = self.switch("Smaller file (720p)", "height720")
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid_columnconfigure(0, weight=1)
        self.logo_btn = ctk.CTkButton(row, text="", height=30, fg_color=T.CHIP, hover_color=T.CHIP_HOVER,
                                      text_color=T.TEXT, font=T.font(12), command=self.pick_logo, anchor="w")
        self.logo_btn.grid(row=0, column=0, sticky="ew")
        self.logo_pos = menu(row, ["top right", "top left", "bottom right", "bottom left"],
                             lambda v: self.put("logo_position", v), 120)
        self.logo_pos.set(s["logo_position"])
        self.logo_pos.grid(row=0, column=1, padx=(6, 0))
        self.add(row, pady=(8, 0))
        self.show_logo()

        # translation
        self.section("Translation")
        self.clean = self.switch("Family-friendly (safe for TikTok, needs an AI translator)", "clean")
        self.review = self.switch("Let me check the translation before voicing", "review")
        ctk.CTkLabel(self, text="Names that must stay the same (original = new, one per line)",
                     font=T.font(12), text_color=T.MUTED, anchor="w").grid(row=self.nr(), column=0, sticky="w", padx=16, pady=(8, 2))
        self.gloss = ctk.CTkTextbox(self, height=70, font=T.font(12), border_width=1, border_color=T.CARD_BORDER,
                                    fg_color=T.CARD)
        self.gloss.insert("1.0", s["glossary"].replace("; ", "\n"))
        self.gloss.bind("<FocusOut>", lambda e: self.put("glossary", self.gloss.get("1.0", "end").strip()))
        self.add(self.gloss, pady=(0, 0))

        # services
        self.section("Services")
        self.services = ctk.CTkLabel(self, text="", font=T.font(12), text_color=T.MUTED, justify="left", anchor="w",
                                     wraplength=330)
        self.add(self.services, pady=(0, 6))
        self.add(ctk.CTkButton(self, text="🔑  Services & keys", height=34, fg_color=T.ACCENT_SOFT,
                               hover_color=T.CHIP_HOVER, text_color=T.ACCENT, font=T.font(13, "bold"),
                               command=app.open_services))

        # output
        self.section("Output")
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid_columnconfigure(0, weight=1)
        self.out_btn = ctk.CTkButton(row, text="", height=30, fg_color=T.CHIP, hover_color=T.CHIP_HOVER,
                                     text_color=T.TEXT, font=T.font(12), anchor="w", command=self.pick_out)
        self.out_btn.grid(row=0, column=0, sticky="ew")
        self.add(row)
        self.show_out()
        row = ctk.CTkFrame(self, fg_color="transparent")
        ctk.CTkLabel(row, text="Videos at once", font=T.font(13), text_color=T.TEXT).pack(side="left", padx=(0, 10))
        self.par = seg(row, ["1", "2", "3", "4"], lambda v: self.put("parallel", int(v)))
        self.par.set(str(s["parallel"]))
        self.par.pack(side="left")
        self.add(row, pady=(10, 16))

    # -------------------------------------------------------------- layout helpers
    def nr(self):
        self._r += 1
        return self._r

    def add(self, w, pady=(6, 0)):
        w.grid(row=self.nr(), column=0, sticky="ew", padx=16, pady=pady)

    def section(self, title):
        ctk.CTkLabel(self, text=title.upper(), font=T.font(11, "bold"), text_color=T.MUTED, anchor="w").grid(
            row=self.nr(), column=0, sticky="w", padx=16, pady=(18 if self._r > 1 else 14, 2))

    def hint(self, text):
        ctk.CTkLabel(self, text=text, font=T.font(11), text_color=T.MUTED, anchor="w", wraplength=340,
                     justify="left").grid(row=self.nr(), column=0, sticky="w", padx=16, pady=(4, 0))

    def switch(self, text, key):
        var = ctk.BooleanVar(value=bool(self.app.s.get(key)))
        sw = ctk.CTkSwitch(self, text=text, variable=var, font=T.font(13), text_color=T.TEXT,
                           progress_color=T.ACCENT, command=lambda: self.put(key, bool(var.get())))
        self.add(sw, pady=(8, 0))
        return sw

    def put(self, key, value):
        self.app.s[key] = value

    # -------------------------------------------------------------- events
    def on_target(self, v):
        self.put("target_lang", v)
        self.app.refresh_voices()

    def on_engine(self, v):
        self.put("voice_engine", ENGINES[v])
        self.put("voice", "")
        self.app.refresh_voices()

    def on_gender(self, v):
        self.put("gender", v)
        self.put("voice", "")
        self.app.refresh_voices()

    def on_voice(self, label):
        label = (label or "").strip()
        vid = self.app.voice_ids.get(label, "" if label in ("", "Automatic") else label)
        self.put("voice", vid)

    def on_rate(self, v):
        v = int(round(float(v) / 5) * 5)
        self.put("voice_rate", v)
        self.rate_lbl.configure(text=f"speed {v:+d}%")

    def on_speed(self, v):
        v = round(float(v) * 20) / 20
        self.put("speed", v)
        self.speed_lbl.configure(text=f"{v:.2f}x")

    def pick_logo(self):
        if self.app.s.get("logo_path"):
            self.put("logo_path", "")
        else:
            p = filedialog.askopenfilename(title="Your logo (PNG with a transparent background looks best)",
                                           filetypes=[("Images", "*.png *.jpg *.jpeg *.webp")])
            if p:
                self.put("logo_path", p)
        self.show_logo()

    def show_logo(self):
        p = self.app.s.get("logo_path")
        self.logo_btn.configure(text=f"✕  Logo: {os.path.basename(p)[:22]}" if p else "＋  Add your logo (optional)")

    def pick_out(self):
        p = filedialog.askdirectory(title="Where to save finished videos")
        self.put("out_dir", p or "")
        self.show_out()

    def show_out(self):
        p = self.app.s.get("out_dir")
        self.out_btn.configure(text=f"📁  {p[-38:]}" if p else "📁  'FreeDub output' folder next to each video")
