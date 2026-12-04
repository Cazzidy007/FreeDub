"""Colors and fonts. Every color is (light, dark)."""
import customtkinter as ctk

ACCENT = "#7C5CFF"
ACCENT_HOVER = "#6846F5"
ACCENT_SOFT = ("#ECE7FF", "#2A2342")
BG = ("#F6F6F9", "#111216")
PANEL = ("#FFFFFF", "#1A1B21")
CARD = ("#FFFFFF", "#202128")
CARD_BORDER = ("#E4E4EC", "#2C2D36")
TEXT = ("#16171C", "#ECEDF2")
MUTED = ("#6B6F7B", "#9095A3")
GOOD = "#22C55E"
BAD = "#EF4444"
WARN = "#F59E0B"
CHIP = ("#F0F0F5", "#2A2B33")
CHIP_HOVER = ("#E4E4EC", "#34353F")


def font(size=13, weight="normal"):
    return ctk.CTkFont(family="Segoe UI", size=size, weight=weight)


def setup():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
