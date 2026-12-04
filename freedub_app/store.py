"""Settings saved next to the app (keys never leave this computer)."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "freedub_settings.json")

DEFAULTS = {
    "make": "dub", "source_lang": "Auto-detect", "target_lang": "English",
    "voice_engine": "edge", "gender": "Male", "voice": "", "voice_rate": 0,
    "fit": "slow", "speed": 1.0, "background": "music", "music_volume": 0.35,
    "burn_subs": True, "sub_size": 13, "sub_margin": 40, "height720": True,
    "logo_path": "", "logo_position": "top right", "logo_size": 0.12,
    "clean": False, "glossary": "", "review": False,
    "out_dir": "", "parallel": 2, "appearance": "dark",
    "asr": {"provider": "whisper", "key": "", "model": "small", "base_url": ""},
    "translator": {"provider": "google", "key": "", "model": "", "base_url": ""},
    "voice_keys": {"google": "", "elevenlabs": "", "openai": "", "custom": ""},
    "voice_model": {"elevenlabs": "", "openai": "", "custom": ""},
    "voice_url": {"custom": ""},
    "provider_keys": {},
}


def load():
    s = json.loads(json.dumps(DEFAULTS))
    try:
        with open(PATH, encoding="utf-8") as f:
            saved = json.load(f)
        for k, v in saved.items():
            if isinstance(v, dict) and isinstance(s.get(k), dict):
                s[k].update(v)
            else:
                s[k] = v
    except (OSError, ValueError):
        pass
    return s


def save(s):
    try:
        with open(PATH, "w", encoding="utf-8") as f:
            json.dump(s, f, indent=1, ensure_ascii=False)
    except OSError:
        pass
