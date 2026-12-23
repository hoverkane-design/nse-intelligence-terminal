"""
Desktop Launcher for Kenya NSE Live Intelligence & Forensic Terminal (no console window).

Behavior on double-click:
1. Checks if the local terminal server is already running on http://127.0.0.1:5055.
   - If YES: immediately opens the live terminal in your default browser (no duplicate server error).
   - If NO: starts `app.py` cleanly in the background with UTF-8 logging to `logs/server.log`,
     shows a compact dark splash status window while the 7-Yr Audited Vault initializes (~8-12s),
     and opens http://127.0.0.1:5055 the moment the server is ready.
2. Never leaves a black CMD window open, and shows a clear error popup if startup ever fails.
"""

from __future__ import annotations

import ctypes
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
APP_SCRIPT = APP_DIR / "app.py"
LOG_DIR = APP_DIR / "logs"
LOG_FILE = LOG_DIR / "server.log"
HOST = "127.0.0.1"
PORT = 5055
URL = f"http://{HOST}:{PORT}"
STARTUP_TIMEOUT_SEC = 60.0


def _set_windows_app_id() -> None:
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "NSE.LiveIntelligenceTerminal.Desktop.1"
        )
    except Exception:
        pass


def _show_error(title: str, message: str) -> None:
    try:
        ctypes.windll.user32.MessageBoxW(0, str(message), str(title), 0x10)
    except Exception:
        pass


def _is_port_open(host: str = HOST, port: int = PORT, timeout: float = 0.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def _is_http_ready(url: str = f"{URL}/api/kmd/status", timeout: float = 1.5) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return 200 <= getattr(resp, "status", 200) < 500
    except Exception:
        return False


def _resolve_python_exe() -> str:
    """Resolve python.exe corresponding to current interpreter (works under pythonw.exe too)."""
    exe = Path(sys.executable)
    if exe.name.lower() == "pythonw.exe":
        sibling = exe.with_name("python.exe")
        if sibling.exists():
            return str(sibling)
    return str(exe)


def _start_background_server() -> subprocess.Popen:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    # Keep log file reasonably bounded
    if LOG_FILE.exists() and LOG_FILE.stat().st_size > 3 * 1024 * 1024:
        backup = LOG_DIR / "server.log.1"
        try:
            if backup.exists():
                backup.unlink()
            LOG_FILE.rename(backup)
        except Exception:
            pass

    log_handle = LOG_FILE.open("a", encoding="utf-8", errors="replace")
    log_handle.write(f"\n=== Launching NSE Live Intelligence Terminal at {time.strftime('%Y-%m-%d %H:%M:%S')} ===\n")
    log_handle.flush()

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"

    # CREATE_NO_WINDOW + CREATE_NEW_PROCESS_GROUP hides the console cleanly while allowing file redirection
    creationflags = (
        getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
    )

    proc = subprocess.Popen(
        [_resolve_python_exe(), str(APP_SCRIPT)],
        cwd=str(APP_DIR),
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=log_handle,
        stderr=subprocess.STDOUT,
        creationflags=creationflags,
        close_fds=True,
    )
    return proc


def _read_log_tail(max_lines: int = 18) -> str:
    try:
        lines = LOG_FILE.read_text(encoding="utf-8", errors="replace").splitlines()
        return "\n".join(lines[-max_lines:])
    except Exception:
        return "(Log unavailable)"


def _launch_with_splash(proc: subprocess.Popen) -> None:
    """Show a tiny sleek dark splash while waiting for Flask on 127.0.0.1:5055."""
    state = {"ready": False, "error": None}

    def _wait_worker() -> None:
        deadline = time.monotonic() + STARTUP_TIMEOUT_SEC
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                state["error"] = (
                    f"Server exited unexpectedly (code {proc.returncode}).\n\n"
                    f"Recent log ({LOG_FILE}):\n{_read_log_tail()}"
                )
                return
            if _is_port_open() and _is_http_ready():
                state["ready"] = True
                return
            time.sleep(0.35)
        state["error"] = (
            f"Timed out waiting for {URL} after {int(STARTUP_TIMEOUT_SEC)}s.\n\n"
            f"Check log: {LOG_FILE}"
        )

    worker = threading.Thread(target=_wait_worker, daemon=True)
    worker.start()

    try:
        import tkinter as tk

        root = tk.Tk()
        root.title("NSE Live Intelligence Terminal")
        root.overrideredirect(True)
        root.configure(bg="#0b1120")
        root.attributes("-topmost", True)

        w, h = 420, 126
        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        root.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")

        frame = tk.Frame(root, bg="#0b1120", highlightbackground="#10b981", highlightthickness=1)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text="NSE LIVE INTELLIGENCE TERMINAL",
            bg="#0b1120",
            fg="#10b981",
            font=("Segoe UI", 11, "bold"),
        ).pack(pady=(18, 4))

        status_var = tk.StringVar(value="Starting local server & 7-Year Audited Vault...")
        tk.Label(
            frame,
            textvariable=status_var,
            bg="#0b1120",
            fg="#cbd5e1",
            font=("Segoe UI", 9),
        ).pack(pady=(0, 8))

        dots_var = tk.StringVar(value="● ○ ○")
        tk.Label(
            frame,
            textvariable=dots_var,
            bg="#0b1120",
            fg="#38bdf8",
            font=("Segoe UI", 10, "bold"),
        ).pack()

        tick = {"n": 0}
        patterns = ["● ○ ○", "○ ● ○", "○ ○ ●"]

        def _poll_ui() -> None:
            if state["ready"] or state["error"]:
                root.destroy()
                return
            tick["n"] += 1
            dots_var.set(patterns[tick["n"] % len(patterns)])
            root.after(280, _poll_ui)

        root.after(250, _poll_ui)
        root.mainloop()
    except Exception:
        worker.join()

    if state["ready"]:
        webbrowser.open(URL)
    elif state["error"]:
        _show_error("NSE Live Intelligence Terminal — Startup Error", state["error"])


def main() -> None:
    _set_windows_app_id()
    os.chdir(APP_DIR)

    if not APP_SCRIPT.exists():
        _show_error("NSE Live Intelligence Terminal", f"Could not find {APP_SCRIPT}")
        return

    # If already running, just open the browser immediately!
    if _is_port_open():
        webbrowser.open(URL)
        return

    try:
        proc = _start_background_server()
    except Exception as exc:
        _show_error("NSE Live Intelligence Terminal — Launch Error", str(exc))
        return

    _launch_with_splash(proc)


if __name__ == "__main__":
    main()
