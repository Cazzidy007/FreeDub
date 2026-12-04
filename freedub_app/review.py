"""Check-the-translation window, shown before any voice is made."""
import customtkinter as ctk

from . import theme as T
from freedub.util import ts

PER_PAGE = 12


class ReviewWindow(ctk.CTkToplevel):
    """Edit lines page by page. on_done(lines) with the edited lines, or on_done(None) to skip the video."""

    def __init__(self, app, name, lines, src, on_done):
        super().__init__(app)
        self.lines = [list(x) for x in lines]
        self.src = src
        self.on_done = on_done
        self.page = 0
        self.pages = max(1, -(-len(lines) // PER_PAGE))
        self.title(f"Check the translation: {name}")
        self.geometry("1000x720")
        self.minsize(820, 560)
        self.configure(fg_color=T.BG)
        self.protocol("WM_DELETE_WINDOW", self.skip)

        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=20, pady=(16, 4))
        ctk.CTkLabel(head, text="Check the translation", font=T.font(20, "bold"), text_color=T.TEXT).pack(side="left")
        ctk.CTkLabel(head, text=f"  {name}  ·  {len(lines)} line{'s' if len(lines) != 1 else ''}", font=T.font(13), text_color=T.MUTED).pack(side="left")
        ctk.CTkLabel(self, text="Fix names or anything that sounds off. Nothing is voiced until you press Continue.",
                     font=T.font(13), text_color=T.MUTED).pack(anchor="w", padx=20)

        self.body = ctk.CTkScrollableFrame(self, fg_color=T.PANEL, corner_radius=14)
        self.body.pack(fill="both", expand=True, padx=16, pady=10)

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=16, pady=(0, 14))
        self.prev = ctk.CTkButton(bar, text="◀  Previous", width=120, height=36, fg_color=T.CHIP,
                                  hover_color=T.CHIP_HOVER, text_color=T.TEXT, command=lambda: self.go(-1))
        self.prev.pack(side="left")
        self.where = ctk.CTkLabel(bar, text="", font=T.font(13), text_color=T.MUTED, width=120)
        self.where.pack(side="left", padx=8)
        self.next = ctk.CTkButton(bar, text="Next  ▶", width=120, height=36, fg_color=T.CHIP,
                                  hover_color=T.CHIP_HOVER, text_color=T.TEXT, command=lambda: self.go(1))
        self.next.pack(side="left")
        ctk.CTkButton(bar, text="Continue to voice  ✓", width=200, height=38, fg_color=T.ACCENT,
                      hover_color=T.ACCENT_HOVER, font=T.font(14, "bold"), command=self.done).pack(side="right")
        ctk.CTkButton(bar, text="Skip this video", width=130, height=38, fg_color=T.CHIP, hover_color=T.CHIP_HOVER,
                      text_color=T.TEXT, command=self.skip).pack(side="right", padx=8)
        self.entries = []
        self.show()
        self.after(150, self.focus_force)

    def store(self):
        for i, var in self.entries:
            self.lines[i][2] = var.get()

    def show(self):
        for w in self.body.winfo_children():
            w.destroy()
        self.entries = []
        a = self.page * PER_PAGE
        for i in range(a, min(len(self.lines), a + PER_PAGE)):
            s, e, t = self.lines[i]
            row = ctk.CTkFrame(self.body, fg_color=T.CARD, corner_radius=10, border_width=1, border_color=T.CARD_BORDER)
            row.pack(fill="x", padx=6, pady=4)
            ctk.CTkLabel(row, text=f"{i + 1}   {ts(s)[:8]}", font=T.font(12, "bold"), text_color=T.ACCENT,
                         width=110, anchor="w").grid(row=0, column=0, rowspan=2, sticky="nw", padx=(12, 6), pady=8)
            if self.src and i < len(self.src):
                ctk.CTkLabel(row, text=self.src[i], font=T.font(12), text_color=T.MUTED, wraplength=760,
                             justify="left", anchor="w").grid(row=0, column=1, sticky="w", padx=(0, 12), pady=(8, 0))
            var = ctk.StringVar(value=t)
            ctk.CTkEntry(row, textvariable=var, height=34, font=T.font(13)).grid(
                row=1, column=1, sticky="ew", padx=(0, 12), pady=(4, 10))
            row.grid_columnconfigure(1, weight=1)
            self.entries.append((i, var))
        self.where.configure(text=f"Page {self.page + 1} of {self.pages}")
        self.prev.configure(state="normal" if self.page > 0 else "disabled")
        self.next.configure(state="normal" if self.page < self.pages - 1 else "disabled")
        try:
            self.body._parent_canvas.yview_moveto(0)
        except Exception:                              # noqa: BLE001
            pass

    def go(self, d):
        self.store()
        self.page = max(0, min(self.pages - 1, self.page + d))
        self.show()

    def done(self):
        self.store()
        cb, self.on_done = self.on_done, None
        self.destroy()
        if cb:
            cb([tuple(x) for x in self.lines])

    def skip(self):
        cb, self.on_done = self.on_done, None
        self.destroy()
        if cb:
            cb(None)
