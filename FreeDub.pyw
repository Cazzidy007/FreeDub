"""Double-click FreeDub.bat (Windows) or run: python FreeDub.pyw"""
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from freedub_app.main import run
except Exception:                                   # noqa: BLE001
    msg = traceback.format_exc()
    try:
        import tkinter as tk
        from tkinter import messagebox
        tk.Tk().withdraw()
        messagebox.showerror("FreeDub", "FreeDub couldn't start. Run Install.bat again.\n\n" + msg[-800:])
    except Exception:                               # noqa: BLE001
        print(msg)
    sys.exit(1)
run()
