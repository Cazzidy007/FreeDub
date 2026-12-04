"""The Services & keys window."""
import threading
import webbrowser

import customtkinter as ctk

from freedub import models as M
from . import theme as T

ASR = [
    ("whisper", "Whisper on this PC", "Free, no key. Runs on your computer. Slower without an NVIDIA graphics card.", None),
    ("groq", "Groq", "Free key. Very accurate and super fast. Recommended.", "https://console.groq.com/keys"),
    ("elevenlabs", "ElevenLabs Scribe", "Paid key. Excellent for Chinese.", "https://elevenlabs.io/app/settings/api-keys"),
    ("deepgram", "Deepgram", "Key with free starter credit.", "https://console.deepgram.com/"),
    ("openai", "OpenAI Whisper", "Paid key.", "https://platform.openai.com/api-keys"),
    ("custom", "Custom (OpenAI-compatible)", "Any /audio/transcriptions endpoint: base URL, key and model.", None),
]
TRANSLATORS = [
    ("google", "Google Translate", "Free, no key. Works fine, sometimes stiff.", None),
    ("gemini", "Gemini", "Free key. Natural, story-like lines. Follows your names and family-friendly mode. Recommended.",
     "https://aistudio.google.com/apikey"),
    ("groq", "Groq", "Free key. Fast. Pick Llama, GPT-OSS, Kimi or Qwen below.", "https://console.groq.com/keys"),
    ("deepseek", "DeepSeek", "Cheap key. Great with Chinese.", "https://platform.deepseek.com/api_keys"),
    ("openai", "OpenAI", "Paid key.", "https://platform.openai.com/api-keys"),
    ("openrouter", "OpenRouter", "Free key. One key, hundreds of models, many free (the ones ending in :free).",
     "https://openrouter.ai/keys"),
    ("deepl", "DeepL", "Free key, 500K characters a month. Fewer languages.", "https://www.deepl.com/your-account/keys"),
    ("custom", "Custom or Ollama", "Any OpenAI-compatible chat endpoint. Local Ollama: http://localhost:11434/v1", None),
]
VOICES = [
    ("edge", "Free (Edge)", "Free, no key, 25+ languages.", None),
    ("google", "Google Chirp 3 HD", "Key with the Text-to-Speech API on. 1M characters a month free.",
     "https://console.cloud.google.com/apis/library/texttospeech.googleapis.com"),
    ("elevenlabs", "ElevenLabs", "Paid key. Then pick or paste a voice ID in the main window.",
     "https://elevenlabs.io/app/settings/api-keys"),
    ("openai", "OpenAI", "Paid key.", "https://platform.openai.com/api-keys"),
    ("custom", "Custom (OpenAI-compatible)", "Any /audio/speech endpoint: base URL, key and model.", None),
]
AUTO_LABEL = "Automatic (recommended)"


def model_label(m):
    return m if m else AUTO_LABEL


def model_value(label):
    label = (label or "").strip()
    return "" if label in ("", AUTO_LABEL) else label


def model_text(kind, pid, model):
    """Short 'which model' text for summaries."""
    if not M.has_models(kind, pid):
        return ""
    m = model or M.default(kind, pid)
    return m if m else "automatic"


def label_of(table, pid):
    return next((lbl for p, lbl, _, _ in table if p == pid), table[0][1])


def id_of(table, label):
    return next((p for p, lbl, _, _ in table if lbl == label), table[0][0])


class KeyEntry(ctk.CTkFrame):
    """Password-style entry with a show/hide button."""

    def __init__(self, master, value=""):
        super().__init__(master, fg_color="transparent")
        self.var = ctk.StringVar(value=value)
        self.e = ctk.CTkEntry(self, textvariable=self.var, show="•", height=34, font=T.font(13))
        self.e.pack(side="left", fill="x", expand=True)
        self.b = ctk.CTkButton(self, text="Show", width=64, height=34, fg_color=T.CHIP, hover_color=T.CHIP_HOVER,
                               text_color=T.TEXT, command=self.toggle)
        self.b.pack(side="left", padx=(6, 0))

    def toggle(self):
        hidden = self.e.cget("show") == "•"
        self.e.configure(show="" if hidden else "•")
        self.b.configure(text="Hide" if hidden else "Show")

    def get(self):
        return self.var.get().strip()


class ServicesWindow(ctk.CTkToplevel):
    def __init__(self, app):
        super().__init__(app)
        self.app, s = app, app.s
        self.title("Services & keys")
        self.geometry("680x600")
        self.minsize(600, 540)
        self.configure(fg_color=T.BG)
        self.transient(app)
        self.after(100, self.lift)

        ctk.CTkLabel(self, text="Services & keys", font=T.font(20, "bold"), text_color=T.TEXT).pack(
            anchor="w", padx=22, pady=(18, 2))
        ctk.CTkLabel(self, text="Everything works free with no keys. Free keys from Groq and Gemini make it "
                                "faster and more natural. Keys stay on this computer.",
                     font=T.font(13), text_color=T.MUTED, wraplength=620, justify="left").pack(anchor="w", padx=22)

        tabs = ctk.CTkTabview(self, fg_color=T.PANEL, segmented_button_selected_color=T.ACCENT,
                              segmented_button_selected_hover_color=T.ACCENT_HOVER)
        tabs.pack(fill="both", expand=True, padx=18, pady=12)
        self.parts = {}
        for name, table, key in (("Speech to text", ASR, "asr"), ("Translation", TRANSLATORS, "translator")):
            self._provider_tab(tabs.add(name), table, key)
        self._voice_tab(tabs.add("Voices"))

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=18, pady=(0, 16))
        ctk.CTkButton(bar, text="Save", width=120, height=38, fg_color=T.ACCENT, hover_color=T.ACCENT_HOVER,
                      font=T.font(14, "bold"), command=self.save).pack(side="right")
        ctk.CTkButton(bar, text="Cancel", width=100, height=38, fg_color=T.CHIP, hover_color=T.CHIP_HOVER,
                      text_color=T.TEXT, command=self.destroy).pack(side="right", padx=8)

    # ---------------------------------------------------------------- tabs
    def _row(self, parent, label):
        ctk.CTkLabel(parent, text=label, font=T.font(13, "bold"), text_color=T.TEXT).pack(anchor="w", padx=14, pady=(10, 4))

    def _provider_tab(self, tab, table, key):
        cur = self.app.s[key]
        keys = self.app.s.setdefault("provider_keys", {})
        mem = self.app.s.setdefault("provider_models", {})
        self._row(tab, "Service")
        pv = ctk.StringVar(value=label_of(table, cur.get("provider")))
        menu = ctk.CTkOptionMenu(tab, variable=pv, values=[t[1] for t in table], height=34, font=T.font(13),
                                 fg_color=T.CHIP, button_color=T.ACCENT, button_hover_color=T.ACCENT_HOVER,
                                 text_color=T.TEXT, dropdown_font=T.font(13))
        menu.pack(fill="x", padx=14)
        desc = ctk.CTkLabel(tab, text="", font=T.font(12), text_color=T.MUTED, wraplength=580, justify="left")
        desc.pack(anchor="w", padx=14, pady=(6, 0))
        link = ctk.CTkButton(tab, text="Get a key  ↗", width=130, height=30, fg_color=T.ACCENT_SOFT,
                             hover_color=T.CHIP_HOVER, text_color=T.ACCENT)
        self._row(tab, "API key")
        ke = KeyEntry(tab, cur.get("key", ""))
        ke.pack(fill="x", padx=14)

        mbox = ctk.CTkFrame(tab, fg_color="transparent")
        mbox.pack(fill="x")
        ctk.CTkLabel(mbox, text="Model", font=T.font(13, "bold"), text_color=T.TEXT).pack(anchor="w", padx=14, pady=(10, 4))
        mrow = ctk.CTkFrame(mbox, fg_color="transparent")
        mrow.pack(fill="x", padx=14)
        mv = ctk.StringVar()
        combo = ctk.CTkComboBox(mrow, variable=mv, values=[], height=34, font=T.font(13), dropdown_font=T.font(13),
                                button_color=T.ACCENT, button_hover_color=T.ACCENT_HOVER)
        combo.pack(side="left", fill="x", expand=True)
        load = ctk.CTkButton(mrow, text="↻  Load list from my key", width=190, height=34, fg_color=T.CHIP,
                             hover_color=T.CHIP_HOVER, text_color=T.TEXT)
        load.pack(side="left", padx=(6, 0))
        mnote = ctk.CTkLabel(mbox, text="", font=T.font(12), text_color=T.MUTED, wraplength=580, justify="left")
        mnote.pack(anchor="w", padx=14, pady=(6, 0))
        nomodel = ctk.CTkLabel(tab, text="", font=T.font(12), text_color=T.MUTED, wraplength=580, justify="left")

        ubox = ctk.CTkFrame(tab, fg_color="transparent")
        ctk.CTkLabel(ubox, text="Base URL", font=T.font(13, "bold"), text_color=T.TEXT).pack(anchor="w", padx=14, pady=(10, 4))
        uv = ctk.StringVar(value=cur.get("base_url", ""))
        ctk.CTkEntry(ubox, textvariable=uv, height=34, font=T.font(13),
                     placeholder_text="https://.../v1").pack(fill="x", padx=14)
        state = {"pid": cur.get("provider"), "extra": {}}

        def show_note(*_):
            pid = state["pid"]
            m = model_value(mv.get())
            n = M.note(key, pid, m)
            if m and m == M.default(key, pid):
                n = (n + ". " if n else "") + "Default."
            if not n and pid == "custom":
                n = "Type the model name your service uses, or press Load list."
            mnote.configure(text=n, text_color=T.MUTED)

        def fill(pid, model):
            ids = [x for x, _ in M.choices(key, pid)] + [x for x in state["extra"].get(pid, [])
                                                          if x not in dict(M.choices(key, pid))]
            combo.configure(values=[model_label(x) for x in ids] or [""])
            mv.set(model_label(model if model or not ids else ids[0]) if ids else model)
            show_note()

        def refresh(*_):
            old = state["pid"]
            if ke.get():
                keys[f"{key}:{old}"] = ke.get()
            if old:
                mem[f"{key}:{old}"] = model_value(mv.get())
            pid = id_of(table, pv.get())
            state["pid"] = pid
            _, _, d, url = next(t for t in table if t[0] == pid)
            desc.configure(text=d)
            ke.var.set(keys.get(f"{key}:{pid}", cur.get("key", "") if pid == cur.get("provider") else ""))
            free = pid in ("whisper", "google")
            ke.e.configure(state="disabled" if free else "normal")
            ke.b.configure(state="disabled" if free else "normal")
            if free:
                ke.var.set("")
            if url:
                link.configure(command=lambda u=url: webbrowser.open(u))
                link.pack(anchor="w", padx=14, pady=(8, 0), after=desc)
            else:
                link.pack_forget()
            if M.has_models(key, pid):
                nomodel.pack_forget()
                mbox.pack(fill="x", after=ke)
                saved = mem.get(f"{key}:{pid}", cur.get("model", "") if pid == cur.get("provider") else None)
                fill(pid, M.default(key, pid) if saved is None else saved)
                load.configure(state="normal" if M.can_fetch(key, pid) else "disabled",
                               text="↻  Load list from my key" if M.can_fetch(key, pid) else "Built-in list")
            else:
                mbox.pack_forget()
                nomodel.configure(text="This service has no models to pick from.")
                nomodel.pack(anchor="w", padx=14, pady=(10, 0), after=ke)
                mv.set("")
            if pid == "custom":
                ubox.pack(fill="x", after=mbox)
            else:
                ubox.pack_forget()

        def load_list():
            pid, k, u = state["pid"], ke.get(), uv.get().strip()
            load.configure(state="disabled", text="Loading...")
            mnote.configure(text="Asking the service for its current models...", text_color=T.MUTED)

            def work():
                try:
                    ids = M.fetch_models(key, pid, k, u)
                    err = None
                except Exception as e:                 # noqa: BLE001
                    ids, err = [], str(e).split(" for url")[0][:160]

                def done():
                    if not self.winfo_exists() or state["pid"] != pid:
                        return
                    load.configure(state="normal", text="↻  Load list from my key")
                    if err:
                        mnote.configure(text=f"Couldn't load the list: {err}", text_color=T.BAD)
                        return
                    state["extra"][pid] = ids
                    keep = model_value(mv.get())
                    fill(pid, keep)
                    mnote.configure(text=f"Found {len(ids)} models. Open the list to pick one, or type a name.",
                                    text_color=T.MUTED)
                self.after(0, done)
            threading.Thread(target=work, daemon=True).start()

        menu.configure(command=refresh)
        combo.configure(command=show_note)
        mv.trace_add("write", lambda *_: show_note())
        load.configure(command=load_list)
        refresh()
        self.parts[key] = (table, pv, ke, mv, uv, state)

    def _voice_tab(self, tab):
        s = self.app.s
        ctk.CTkLabel(tab, text="Pick the voice engine in the main window. Add keys here for the paid ones.",
                     font=T.font(12), text_color=T.MUTED, wraplength=580, justify="left").pack(anchor="w", padx=14, pady=(8, 0))
        sc = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        sc.pack(fill="both", expand=True)
        self.voice_entries = {}
        for pid, lbl, d, url in VOICES[1:]:
            box = ctk.CTkFrame(sc, fg_color=T.CARD, corner_radius=12, border_width=1, border_color=T.CARD_BORDER)
            box.pack(fill="x", padx=6, pady=6)
            top = ctk.CTkFrame(box, fg_color="transparent")
            top.pack(fill="x", padx=12, pady=(10, 0))
            ctk.CTkLabel(top, text=lbl, font=T.font(14, "bold"), text_color=T.TEXT).pack(side="left")
            if url:
                ctk.CTkButton(top, text="Get a key  ↗", width=110, height=26, fg_color=T.ACCENT_SOFT,
                              hover_color=T.CHIP_HOVER, text_color=T.ACCENT,
                              command=lambda u=url: webbrowser.open(u)).pack(side="right")
            ctk.CTkLabel(box, text=d, font=T.font(12), text_color=T.MUTED, wraplength=560,
                         justify="left").pack(anchor="w", padx=12)
            ke = KeyEntry(box, s["voice_keys"].get(pid, ""))
            ke.pack(fill="x", padx=12, pady=(6, 4))
            mv = uv = None
            if pid in ("elevenlabs", "openai", "custom"):
                mv = ctk.StringVar(value=s["voice_model"].get(pid, ""))
                ph = {"elevenlabs": "model (default eleven_multilingual_v2)", "openai": "model (default gpt-4o-mini-tts)",
                      "custom": "model"}[pid]
                ctk.CTkEntry(box, textvariable=mv, height=30, placeholder_text=ph, font=T.font(12)).pack(
                    fill="x", padx=12, pady=(0, 4))
            if pid == "custom":
                uv = ctk.StringVar(value=s["voice_url"].get("custom", ""))
                ctk.CTkEntry(box, textvariable=uv, height=30, placeholder_text="base URL, e.g. http://localhost:8880/v1",
                             font=T.font(12)).pack(fill="x", padx=12, pady=(0, 4))
            ctk.CTkFrame(box, height=6, fg_color="transparent").pack()
            self.voice_entries[pid] = (ke, mv, uv)

    # ---------------------------------------------------------------- save
    def save(self):
        s = self.app.s
        keys = s.setdefault("provider_keys", {})
        mem = s.setdefault("provider_models", {})
        for key, (table, pv, ke, mv, uv, state) in self.parts.items():
            pid = id_of(table, pv.get())
            model = model_value(mv.get()) if M.has_models(key, pid) else ""
            s[key] = {"provider": pid, "key": ke.get(), "model": model, "base_url": uv.get().strip()}
            mem[f"{key}:{pid}"] = model
            if ke.get():
                keys[f"{key}:{pid}"] = ke.get()
        for pid, (ke, mv, uv) in self.voice_entries.items():
            s["voice_keys"][pid] = ke.get()
            if mv is not None:
                s["voice_model"][pid] = mv.get().strip()
            if uv is not None:
                s["voice_url"][pid] = uv.get().strip()
        self.app.save_settings()
        self.app.refresh_service_summary()
        self.destroy()
