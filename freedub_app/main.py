"""FreeDub main window."""
import copy
import os
import queue
import sys
import tempfile
import threading
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from tkinter import filedialog, messagebox

import customtkinter as ctk

from . import store
from . import theme as T
from .cards import VideoCard, open_path
from .panel import SettingsPanel
from .review import ReviewWindow
from .services import ASR, TRANSLATORS, ServicesWindow, label_of, model_text
from freedub import __version__, dub, tts, voices
from freedub.languages import LANGS
from freedub.util import CJK, Fatal, find_ffmpeg, parse_srt

REPO_URL = "https://github.com/Cazzidy007/FreeDub"
VIDEO_EXT = (".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".flv", ".ts")

try:                                               # drag and drop, when available
    from tkinterdnd2 import DND_FILES, TkinterDnD

    class Base(ctk.CTk, TkinterDnD.DnDWrapper):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self.TkdndVersion = TkinterDnD._require(self)
    DND = True
except Exception:                                  # noqa: BLE001
    Base, DND = ctk.CTk, False


class App(Base):
    def __init__(self):
        super().__init__()
        self.s = store.load()
        ctk.set_appearance_mode(self.s.get("appearance", "dark"))
        self.title(f"FreeDub by Cazzidy007  ·  v{__version__}")
        self.geometry("1280x820")
        self.minsize(1100, 700)
        self.configure(fg_color=T.BG)
        try:
            if sys.platform.startswith("win"):
                self.iconbitmap(os.path.join(store.ROOT, "assets", "freedub.ico"))
        except Exception:                          # noqa: BLE001
            pass
        self.rows, self.cards, self.order = {}, {}, []
        self.next_id = 1
        self.voice_ids = {}
        self.q = queue.Queue()
        self.pool = ThreadPoolExecutor(max_workers=3)
        self.running = False
        self.cancel = threading.Event()
        self._review_lock = threading.Lock()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self._header()
        self._body()
        self._footer()
        if DND:
            self.drop_target_register(DND_FILES)
            self.dnd_bind("<<Drop>>", lambda e: self.add_files(self.tk.splitlist(e.data)))
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.refresh_voices()
        self.refresh_service_summary()
        self.update_empty()
        self.after(80, self._drain)
        if not find_ffmpeg():
            self.after(600, lambda: messagebox.showwarning(
                "FreeDub", "ffmpeg wasn't found. Run Install.bat again, or install ffmpeg and restart FreeDub."))

    # ================================================================ layout
    def _header(self):
        h = ctk.CTkFrame(self, fg_color="transparent")
        h.grid(row=0, column=0, sticky="ew", padx=22, pady=(16, 6))
        h.grid_columnconfigure(1, weight=1)
        logo = ctk.CTkFrame(h, fg_color="transparent")
        logo.grid(row=0, column=0, sticky="w")
        try:
            from PIL import Image
            im = Image.open(os.path.join(store.ROOT, "assets", "freedub.png"))
            ctk.CTkLabel(logo, text="", image=ctk.CTkImage(im, im, size=(34, 34))).pack(side="left", padx=(0, 10))
        except Exception:                          # noqa: BLE001
            ctk.CTkLabel(logo, text="● ", font=T.font(26, "bold"), text_color=T.ACCENT).pack(side="left")
        ctk.CTkLabel(logo, text="FreeDub", font=T.font(26, "bold"), text_color=T.TEXT).pack(side="left")
        ctk.CTkLabel(logo, text=" by Cazzidy007", font=T.font(15, "bold"), text_color=T.ACCENT).pack(
            side="left", pady=(7, 0))
        ctk.CTkLabel(logo, text="    translate and dub videos, free", font=T.font(14), text_color=T.MUTED).pack(
            side="left", pady=(7, 0))
        right = ctk.CTkFrame(h, fg_color="transparent")
        right.grid(row=0, column=2, sticky="e")
        self.mode = ctk.CTkSwitch(right, text="Dark", font=T.font(12), text_color=T.MUTED, progress_color=T.ACCENT,
                                  command=self.toggle_mode)
        if self.s.get("appearance", "dark") == "dark":
            self.mode.select()
        self.mode.pack(side="left", padx=10)
        for text, cmd in (("🔑  Services & keys", self.open_services), ("❓  Help", lambda: webbrowser.open(REPO_URL + "/blob/main/TUTORIAL.md"))):
            ctk.CTkButton(right, text=text, height=34, fg_color=T.CHIP, hover_color=T.CHIP_HOVER, text_color=T.TEXT,
                          font=T.font(13), command=cmd).pack(side="left", padx=4)

    def _body(self):
        b = ctk.CTkFrame(self, fg_color="transparent")
        b.grid(row=1, column=0, sticky="nsew", padx=16)
        b.grid_columnconfigure(0, weight=1)
        b.grid_rowconfigure(0, weight=1)

        left = ctk.CTkFrame(b, fg_color=T.PANEL, corner_radius=16)
        left.grid(row=0, column=0, sticky="nsew", padx=(6, 10), pady=6)
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(1, weight=1)
        top = ctk.CTkFrame(left, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 6))
        top.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(top, text="Your videos", font=T.font(18, "bold"), text_color=T.TEXT).grid(row=0, column=0)
        self.count = ctk.CTkLabel(top, text="", font=T.font(13), text_color=T.MUTED)
        self.count.grid(row=0, column=1, sticky="w", padx=10)
        ctk.CTkButton(top, text="Clear finished", width=110, height=34, fg_color=T.CHIP, hover_color=T.CHIP_HOVER,
                      text_color=T.TEXT, font=T.font(12), command=self.clear_done).grid(row=0, column=2, padx=4)
        ctk.CTkButton(top, text="＋  Add videos", width=130, height=34, fg_color=T.ACCENT, hover_color=T.ACCENT_HOVER,
                      font=T.font(13, "bold"), command=self.pick_files).grid(row=0, column=3, padx=(4, 0))

        self.list = ctk.CTkScrollableFrame(left, fg_color="transparent")
        self.list.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 10))
        self.list.grid_columnconfigure(0, weight=1)
        self.empty = ctk.CTkFrame(self.list, fg_color=T.ACCENT_SOFT, corner_radius=18, border_width=2,
                                  border_color=T.ACCENT)
        ctk.CTkLabel(self.empty, text="🎬", font=T.font(46)).pack(pady=(40, 4))
        ctk.CTkLabel(self.empty, text="Drop videos here" if DND else "Add your videos",
                     font=T.font(20, "bold"), text_color=T.TEXT).pack()
        ctk.CTkLabel(self.empty, text="or click  ＋ Add videos  above. Add as many as you like.",
                     font=T.font(13), text_color=T.MUTED).pack(pady=(4, 14))
        tips = ("1.  Add videos     2.  Pick the languages and voice on the right     3.  Press Start\n\n"
                "Free by default. Already have subtitles? Put story_en.srt next to story.mp4 and FreeDub uses it.")
        ctk.CTkLabel(self.empty, text=tips, font=T.font(12), text_color=T.MUTED, justify="center").pack(pady=(0, 40))

        self.panel = SettingsPanel(b, self)
        self.panel.grid(row=0, column=1, sticky="nsew", padx=(0, 6), pady=6)

    def _footer(self):
        f = ctk.CTkFrame(self, fg_color=T.PANEL, corner_radius=16)
        f.grid(row=2, column=0, sticky="ew", padx=22, pady=(6, 16))
        f.grid_columnconfigure(1, weight=1)
        self.log_btn = ctk.CTkButton(f, text="Details ▾", width=90, height=30, fg_color="transparent",
                                     hover_color=T.CHIP_HOVER, text_color=T.MUTED, font=T.font(12),
                                     command=self.toggle_log)
        self.log_btn.grid(row=0, column=0, padx=(12, 6), pady=12)
        mid = ctk.CTkFrame(f, fg_color="transparent")
        mid.grid(row=0, column=1, sticky="ew", pady=10)
        mid.grid_columnconfigure(0, weight=1)
        self.status = ctk.CTkLabel(mid, text="Add videos to begin.", font=T.font(13), text_color=T.MUTED, anchor="w")
        self.status.grid(row=0, column=0, sticky="ew")
        self.total = ctk.CTkProgressBar(mid, height=8, progress_color=T.ACCENT)
        self.total.grid(row=1, column=0, sticky="ew", pady=(6, 0))
        self.total.set(0)
        self.stop_btn = ctk.CTkButton(f, text="Stop", width=90, height=44, fg_color=T.CHIP, hover_color=T.CHIP_HOVER,
                                      text_color=T.TEXT, font=T.font(14), state="disabled", command=self.stop)
        self.stop_btn.grid(row=0, column=2, padx=6)
        self.start_btn = ctk.CTkButton(f, text="Start  ▶", width=170, height=44, fg_color=T.ACCENT,
                                       hover_color=T.ACCENT_HOVER, font=T.font(16, "bold"), command=self.start)
        self.start_btn.grid(row=0, column=3, padx=(6, 14))
        self.log = ctk.CTkTextbox(f, height=150, font=ctk.CTkFont(family="Consolas", size=12), fg_color=T.CARD,
                                  border_width=1, border_color=T.CARD_BORDER)
        self.log_open = False

    # ================================================================ helpers
    def post(self, fn):
        self.q.put(fn)

    def _drain(self):
        try:
            for _ in range(200):
                fn = self.q.get_nowait()
                try:
                    fn()
                except Exception as e:             # noqa: BLE001
                    self.write_log(f"(screen update error: {e})")
        except queue.Empty:
            pass
        self.after(80, self._drain)

    def write_log(self, text):
        self.log.insert("end", text + "\n")
        self.log.see("end")

    def toggle_log(self):
        self.log_open = not self.log_open
        if self.log_open:
            self.log.grid(row=1, column=0, columnspan=4, sticky="ew", padx=12, pady=(0, 12))
        else:
            self.log.grid_forget()
        self.log_btn.configure(text="Details ▴" if self.log_open else "Details ▾")

    def toggle_mode(self):
        m = "dark" if self.mode.get() else "light"
        self.s["appearance"] = m
        ctk.set_appearance_mode(m)

    def save_settings(self):
        try:
            self.s["glossary"] = self.panel.gloss.get("1.0", "end").strip()
        except Exception:                          # noqa: BLE001
            pass
        store.save(self.s)

    def on_close(self):
        if self.running and not messagebox.askyesno("FreeDub", "Videos are still being made. Stop and quit?"):
            return
        self.cancel.set()
        self.save_settings()
        self.destroy()

    def open_services(self):
        ServicesWindow(self)

    def refresh_service_summary(self):
        a, t = self.s["asr"], self.s["translator"]
        free = a["provider"] == "whisper" and t["provider"] == "google"
        def line(name, table, kind, c):
            m = model_text(kind, c["provider"], c.get("model"))
            return f"{name}: {label_of(table, c['provider'])}" + (f"  ·  {m}" if m else "")
        txt = line("Speech to text", ASR, "asr", a) + "\n" + line("Translation", TRANSLATORS, "translator", t)
        if free:
            txt += "\nTip: a free Groq key and a free Gemini key make it faster and more natural."
        self.panel.services.configure(text=txt)

    def update_empty(self):
        n = len(self.order)
        if n:
            self.empty.grid_forget()
        else:
            self.empty.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        self.count.configure(text=f"{n} video{'s' if n != 1 else ''}" if n else "")
        if not self.running:
            self.status.configure(text="Ready. Press Start." if n else "Add videos to begin.")

    # ================================================================ queue
    def pick_files(self):
        ps = filedialog.askopenfilenames(title="Add videos",
                                         filetypes=[("Videos", " ".join("*" + e for e in VIDEO_EXT)), ("All files", "*.*")])
        self.add_files(ps)

    def add_files(self, paths):
        have = {r["video"] for r in self.rows.values()}
        for p in paths:
            p = os.path.abspath(str(p).strip("{}"))
            if os.path.isdir(p):
                self.add_files(sorted(os.path.join(p, f) for f in os.listdir(p) if f.lower().endswith(VIDEO_EXT)))
                continue
            if not p.lower().endswith(VIDEO_EXT) or p in have or not os.path.isfile(p):
                continue
            rid = self.next_id
            self.next_id += 1
            row = {"id": rid, "video": p, "srt": None, "source_srt": None, "music": None, "voice": None,
                   "state": "ready", "progress": 0.0}
            self.rows[rid] = row
            card = VideoCard(self.list, self, row)
            card.grid(row=len(self.order) + 1, column=0, sticky="ew", padx=6, pady=6)
            card.set_voice_choices(list(self.voice_ids))
            self.cards[rid] = card
            self.order.append(rid)
            have.add(p)
        self.update_empty()

    def remove(self, rid):
        if self.running and self.rows[rid]["state"] == "run":
            return
        self.cards.pop(rid).destroy()
        self.rows.pop(rid, None)
        self.order.remove(rid)
        self.regrid()

    def clear_done(self):
        for rid in [r for r in self.order if self.rows[r]["state"] == "done"]:
            self.cards.pop(rid).destroy()
            self.rows.pop(rid, None)
            self.order.remove(rid)
        self.regrid()

    def regrid(self):
        for i, rid in enumerate(self.order):
            self.cards[rid].grid(row=i + 1, column=0, sticky="ew", padx=6, pady=6)
        self.update_empty()

    def looks_translated(self, path):
        """Is this .srt already in the target language (use as is) or the original language?"""
        tgt = self.s["target_lang"]
        code = LANGS[tgt][0]
        name = os.path.basename(path).lower()
        if name.endswith((f"_{code}.srt", f".{code}.srt", f"_{tgt.lower()}.srt")) or (code == "en" and "_eng" in name):
            return True
        try:
            text = " ".join(t for _, _, t in parse_srt(path)[:30])
        except Exception:                          # noqa: BLE001
            return True
        return bool(CJK.search(text)) == (tgt in ("Chinese", "Japanese", "Korean"))

    # ================================================================ voices
    def refresh_voices(self):
        eng, lang, g = self.s["voice_engine"], self.s["target_lang"], self.s["gender"]

        def work():
            vs = voices.voices_for(eng, lang, g)
            self.post(lambda: self._show_voices(vs, eng))
        self.panel.voice.configure(values=["loading voices..."])
        self.pool.submit(work)

    def _show_voices(self, vs, eng):
        self.voice_ids = {lbl: vid for lbl, vid in vs}
        labels = list(self.voice_ids)
        auto = ["Automatic"] if eng in ("edge", "elevenlabs") else []
        self.panel.voice.configure(values=auto + labels or ["Paste a voice ID"])
        cur = self.s.get("voice", "")
        lbl = next((k for k, v in self.voice_ids.items() if v == cur), cur)
        if not lbl:
            lbl = auto[0] if auto else (labels[0] if labels else "")
            self.s["voice"] = "" if auto else self.voice_ids.get(lbl, "")
        self.panel.voice.set(lbl)
        for c in self.cards.values():
            c.set_voice_choices(labels)

    def voice_opts(self, override=None):
        s = self.s
        eng = s["voice_engine"]
        name = override or s.get("voice") or ""
        if not name and eng in ("google", "openai", "custom") and self.voice_ids:
            name = next(iter(self.voice_ids.values()))
        return {"provider": eng, "name": name, "gender": s["gender"], "rate": f"{int(s['voice_rate']):+d}%",
                "key": s["voice_keys"].get(eng, ""), "model": s["voice_model"].get(eng, ""),
                "base_url": s["voice_url"].get(eng, "")}

    def preview_voice(self):
        v = self.voice_opts()
        tgt = self.s["target_lang"]
        self.panel.preview.configure(state="disabled", text="…")

        def work():
            msg = None
            try:
                text = "Hey! This is how I will sound in your videos."
                if tgt != "English":
                    try:
                        from freedub.translate import google_free
                        text = google_free(text, "en", LANGS[tgt][1]) or text
                    except Exception:              # noqa: BLE001
                        pass
                name = v["name"]
                if v["provider"] == "edge":
                    name = tts.resolve_edge_voice(name or LANGS[tgt][3 if v["gender"] == "Male" else 4],
                                                  LANGS[tgt][2], v["gender"])
                ext = ".wav" if v["provider"] == "google" else ".mp3"
                path = os.path.join(tempfile.gettempdir(), "freedub_preview" + ext)
                tts.PROVIDERS[v["provider"]](text, name, v["rate"], path, key=v["key"], model=v["model"],
                                             base_url=v["base_url"])
                play(path)
            except Exception as e:                 # noqa: BLE001
                msg = str(e)
            self.post(lambda: self._preview_done(msg))
        self.pool.submit(work)

    def _preview_done(self, msg):
        self.panel.preview.configure(state="normal", text="▶  Hear it")
        if msg:
            messagebox.showerror("FreeDub", f"Couldn't play the voice:\n\n{msg}")

    # ================================================================ jobs
    def base_opts(self):
        s = self.s
        lg = {"path": s["logo_path"], "position": s["logo_position"], "size": s.get("logo_size", 0.12),
              "opacity": 0.9} if s.get("logo_path") else None
        return {"source_lang": s["source_lang"], "target_lang": s["target_lang"], "make": s.get("make", "dub"),
                "asr": dict(s["asr"]), "translator": dict(s["translator"]), "voice": self.voice_opts(),
                "fit": s["fit"], "background": s["background"], "bg_volume": None,
                "burn_subs": bool(s["burn_subs"]), "sub_size": int(s["sub_size"]), "sub_margin": int(s["sub_margin"]),
                "speed": float(s["speed"]), "height": 720 if s["height720"] else None,
                "glossary": s["glossary"].replace("\n", "; "), "clean": bool(s["clean"]), "logo": lg,
                "music_on_cpu": True, "workers": 4, "font": "Arial" if sys.platform.startswith("win") else "Noto Sans"}

    def start(self):
        if self.running:
            return
        todo = [self.rows[r] for r in self.order if self.rows[r]["state"] != "done"]
        if not todo:
            messagebox.showinfo("FreeDub", "Add a video first (or Clear finished and add new ones).")
            return
        if not find_ffmpeg():
            messagebox.showerror("FreeDub", "ffmpeg wasn't found. Run Install.bat again, then restart FreeDub.")
            return
        self.save_settings()
        base = self.base_opts()
        if base["clean"] and base["translator"]["provider"] in ("google", "deepl"):
            if not messagebox.askyesno("FreeDub", "Family-friendly mode needs an AI translator (like Gemini, free key). "
                                                  "Google can't do it.\n\nContinue without it?"):
                return
        self.running = True
        self.cancel = threading.Event()
        self.start_btn.configure(state="disabled", text="Working...")
        self.stop_btn.configure(state="normal")
        for r in todo:
            r["state"], r["progress"] = "wait", 0.0
            self.cards[r["id"]].lock(True)
            self.cards[r["id"]].set_status("Waiting for its turn", 0, "idle")
        self.status.configure(text=f"Working on {len(todo)} video{'s' if len(todo) > 1 else ''}...", text_color=T.TEXT)
        threading.Thread(target=self._run_all, args=(todo, base), daemon=True).start()

    def stop(self):
        self.cancel.set()
        self.stop_btn.configure(state="disabled")
        self.status.configure(text="Stopping after the current step...", text_color=T.WARN)

    def _run_all(self, todo, base):
        n = max(1, min(int(self.s.get("parallel", 2)), len(todo)))
        with ThreadPoolExecutor(max_workers=n) as ex:
            for f in [ex.submit(self._run_one, r, base) for r in todo]:
                f.result()
        self.post(self._finished)

    def _run_one(self, r, base):
        rid, name = r["id"], os.path.basename(r["video"])
        if self.cancel.is_set():
            self.post(lambda: self._set(rid, "Stopped. Press Start to continue.", None, "idle", "ready"))
            return
        o = copy.deepcopy(base)
        if r.get("srt"):
            o["srt"] = r["srt"]
        elif r.get("source_srt"):
            o["source_srt"] = r["source_srt"]
        if r.get("music"):
            o["background"] = r["music"]
        if r.get("voice"):
            o["voice"]["name"] = r["voice"]
        o["out_dir"] = self.s.get("out_dir") or os.path.join(os.path.dirname(r["video"]), "FreeDub output")
        if o["background"] == "original":
            o["bg_volume"] = round(self.s["music_volume"] * 0.4, 3)
        else:
            o["bg_volume"] = self.s["music_volume"]
        if self.s.get("review") and o["make"] != "srt":
            o["review"] = self._review_fn(name)

        def log(msg, progress=None):
            self.post(lambda: self._set(rid, msg, progress, "run", "run"))
            if progress is None:
                self.post(lambda: self.write_log(f"[{name}] {msg}"))

        self.post(lambda: self._set(rid, "Starting", 0.0, "run", "run"))
        try:
            res = dub(r["video"], o, log, self.cancel)
        except Fatal as e:
            self.post(lambda e=e: self._fail(rid, name, f"Check Services & keys: {e}"))
            return
        except Exception as e:                     # noqa: BLE001
            self.post(lambda e=e: self._fail(rid, name, str(e)))
            return
        if res is None:
            self.post(lambda: self._set(rid, "Stopped. Press Start to continue where it left off.", None, "idle", "ready"))
            return
        self.post(lambda: self._done(rid, name, res))

    def _review_fn(self, name):
        def review(lines, src):
            with self._review_lock:
                if self.cancel.is_set():
                    return None
                ev, box = threading.Event(), {}

                def done(res):
                    box["r"] = res
                    ev.set()
                self.post(lambda: ReviewWindow(self, name, lines, src, done))
                while not ev.wait(0.2):
                    if self.cancel.is_set():
                        return None
                return box.get("r")
        return review

    def _set(self, rid, msg, progress, kind, state):
        if rid not in self.rows:
            return
        r = self.rows[rid]
        r["state"] = state
        if progress is not None:
            r["progress"] = progress
        self.cards[rid].set_status(msg[:120], progress, kind)
        active = [self.rows[x] for x in self.order if self.rows[x]["state"] in ("run", "wait", "done")]
        if active:
            self.total.set(sum(1.0 if x["state"] == "done" else x["progress"] * 0.95 for x in active) / len(active))

    def _done(self, rid, name, res):
        st = res.get("stats", {})
        bits = []
        if st.get("length_out"):
            bits.append(f"{int(st['length_out'] // 60)}:{int(st['length_out'] % 60):02d} long")
        if st.get("stretched"):
            bits.append(f"slowed in {st['stretched']} spots")
        if st.get("voice_chars"):
            bits.append(f"{st['voice_chars']:,} voice characters")
        self._set(rid, "Done ✓  " + "  ·  ".join(bits), 1.0, "done", "done")
        self.cards[rid].show_results(res)
        self.write_log(f"[{name}] done: {res.get('video') or res.get('srt')}")

    def _fail(self, rid, name, msg):
        self._set(rid, "Failed: " + msg.splitlines()[0][:110], None, "fail", "fail")
        self.write_log(f"[{name}] FAILED: {msg}")
        if not self.log_open:
            self.toggle_log()

    def _finished(self):
        self.running = False
        self.start_btn.configure(state="normal", text="Start  ▶")
        self.stop_btn.configure(state="disabled")
        for c in self.cards.values():
            c.lock(False)
        done = sum(1 for r in self.rows.values() if r["state"] == "done")
        bad = sum(1 for r in self.rows.values() if r["state"] == "fail")
        txt = f"All done: {done} finished" + (f", {bad} failed (see Details)" if bad else "") + "."
        if self.cancel.is_set():
            txt = "Stopped. Press Start to continue where it left off."
        self.status.configure(text=txt, text_color=T.GOOD if not bad and not self.cancel.is_set() else T.WARN)
        try:
            import winsound
            winsound.MessageBeep()
        except Exception:                          # noqa: BLE001
            pass


def play(path):
    """Play a short audio clip without opening another app when possible."""
    ff = find_ffmpeg()
    if sys.platform.startswith("win"):
        import subprocess
        import winsound
        wav = os.path.splitext(path)[0] + "_play.wav"
        subprocess.run([ff, "-y", "-v", "error", "-i", path, wav], creationflags=0x08000000)
        winsound.PlaySound(wav, winsound.SND_FILENAME | winsound.SND_ASYNC)
        return
    import shutil
    import subprocess
    if shutil.which("ffplay"):
        subprocess.Popen(["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", path])
    else:
        open_path(path)


def run():
    T.setup()
    app = App()
    app.mainloop()


if __name__ == "__main__":
    run()
