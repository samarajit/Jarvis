"""
actions.py — Everything JARVIS can DO (not just say).

Each action function returns a (success: bool, message: str) tuple.
The message is what JARVIS speaks back.
"""

import webbrowser
import subprocess
import os
import platform
import re
from datetime import datetime
from config import APPS, COL


# ── Internal helper ───────────────────────────────────────────────────────────
def _run(cmd: list | str) -> tuple[bool, str]:
    try:
        subprocess.Popen(cmd, shell=isinstance(cmd, str))
        return True, ""
    except FileNotFoundError:
        return False, "Application not found on this machine."
    except Exception as e:
        return False, str(e)


# ═══════════════════════════════════════════════════════════════════════════════
#  ACTION HANDLERS
# ═══════════════════════════════════════════════════════════════════════════════

def get_time(_) -> tuple[bool, str]:
    now  = datetime.now()
    hour = now.strftime("%I").lstrip("0")
    mins = now.strftime("%M")
    ampm = now.strftime("%p")
    return True, f"It's {hour}:{mins} {ampm}, Boss."


def get_date(_) -> tuple[bool, str]:
    today = datetime.now().strftime("%A, %B %d %Y")
    return True, f"Today is {today}."


def open_youtube(cmd) -> tuple[bool, str]:
    query = _strip_keywords(cmd, ["open", "youtube", "search", "on", "play"])
    if query:
        url = f"https://youtube.com/results?search_query={query.replace(' ', '+')}"
        webbrowser.open(url)
        return True, f"Searching YouTube for {query}."
    webbrowser.open("https://youtube.com")
    return True, "Opening YouTube."


def google_search(cmd) -> tuple[bool, str]:
    query = _strip_keywords(cmd, ["google", "search", "for", "find", "look", "up"])
    if query:
        webbrowser.open(f"https://google.com/search?q={query.replace(' ', '+')}")
        return True, f"Searching Google for {query}."
    webbrowser.open("https://google.com")
    return True, "Opening Google."


def open_github(cmd) -> tuple[bool, str]:
    query = _strip_keywords(cmd, ["open", "github", "go", "to"])
    if query:
        webbrowser.open(f"https://github.com/search?q={query.replace(' ', '+')}")
        return True, f"Searching GitHub for {query}."
    webbrowser.open("https://github.com")
    return True, "Opening GitHub."


def open_stackoverflow(_) -> tuple[bool, str]:
    webbrowser.open("https://stackoverflow.com")
    return True, "Opening Stack Overflow. Debugging mode activated."


def open_app(cmd) -> tuple[bool, str]:
    """Try to open a named app from the config or system."""
    name = _strip_keywords(cmd, ["open", "launch", "start", "run"])
    if not name:
        return False, "Which application should I open?"

    # Check config apps first
    for key, path in APPS.items():
        if key in name:
            ok, err = _run(path)
            if ok:
                return True, f"Opening {key.title()}."
            return False, f"Couldn't open {key}: {err}"

    # Try running as command directly
    ok, err = _run(name.split()[0])
    if ok:
        return True, f"Launching {name}."
    return False, f"I couldn't find {name} on your system."


def create_file_action(cmd) -> tuple[bool, str]:
    """Create a new file in the current directory."""
    name = _strip_keywords(cmd, ["create", "make", "new", "file", "called", "named"])
    if not name:
        name = f"jarvis_file_{datetime.now().strftime('%H%M%S')}.txt"

    # Add .txt if no extension
    if "." not in name:
        name += ".txt"

    try:
        with open(name, "w") as f:
            f.write(f"# Created by JARVIS at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        return True, f"File {name} created in the current directory."
    except Exception as e:
        return False, f"Couldn't create file: {e}"


def screenshot(_) -> tuple[bool, str]:
    """Take a screenshot."""
    try:
        import pyautogui
        path = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        pyautogui.screenshot(path)
        return True, f"Screenshot saved as {path}."
    except ImportError:
        return False, "Install pyautogui to enable screenshots: pip install pyautogui"
    except Exception as e:
        return False, str(e)


def system_info(_) -> tuple[bool, str]:
    """Return current system information."""
    try:
        cpu_count = os.cpu_count()
        sys_info  = platform.uname()
        return True, (
            f"Running on {sys_info.system} {sys_info.release}, "
            f"{cpu_count} cores, Python {platform.python_version()}."
        )
    except Exception:
        return True, f"Running on {platform.system()}."


def tell_joke(_) -> tuple[bool, str]:
    import random
    jokes = [
        "Why do programmers prefer dark mode? Because light attracts bugs.",
        "I told my computer I needed a break. Now it won't stop sending me vacation ads.",
        "Why did the developer go broke? Because he used up all his cache.",
        "There are 10 types of people in the world — those who understand binary and those who don't.",
        "A SQL query walks into a bar, walks up to two tables and asks — can I join you?",
        "Why do Java developers wear glasses? Because they don't C-sharp.",
    ]
    return True, random.choice(jokes)


def clear_memory(brain) -> tuple[bool, str]:
    """Wipe JARVIS's conversation memory."""
    if brain:
        brain.clear_memory()
    return True, "Memory cleared. Starting fresh, Boss."


def show_help(_) -> tuple[bool, str]:
    return True, (
        "I can check the time and date, open YouTube, search Google, open GitHub, "
        "launch applications, create files, tell jokes, and answer almost anything. "
        "Just speak naturally."
    )


# ── Keyword stripper ──────────────────────────────────────────────────────────
def _strip_keywords(text: str, keywords: list[str]) -> str:
    for kw in keywords:
        text = text.replace(kw, "")
    return text.strip()


# ═══════════════════════════════════════════════════════════════════════════════
#  INTENT ROUTER
#  Maps spoken commands → action functions.
#  Returns None if no match (falls through to AI brain).
# ═══════════════════════════════════════════════════════════════════════════════

INTENT_MAP = [
    # ── Time / Date ────────────────────────────────────────────────────────────
    (["what time", "current time", "tell me the time", "what's the time"],          get_time),
    (["what date", "today's date", "what day",  "what's today"],                    get_date),

    # ── Web ────────────────────────────────────────────────────────────────────
    (["youtube", "play on youtube", "search youtube"],                              open_youtube),
    (["google",  "search for",  "search google", "look up", "find on"],            google_search),
    (["github",  "open github"],                                                    open_github),
    (["stack overflow", "stackoverflow"],                                           open_stackoverflow),

    # ── System ─────────────────────────────────────────────────────────────────
    (["open ", "launch ", "start ", "run "],                                        open_app),
    (["create file", "make file", "new file"],                                      create_file_action),
    (["screenshot", "take screenshot", "capture screen"],                           screenshot),
    (["system info", "system status", "about my pc"],                               system_info),

    # ── Misc ───────────────────────────────────────────────────────────────────
    (["tell me a joke", "say a joke", "make me laugh", "joke"],                     tell_joke),
    (["clear memory", "forget", "reset memory", "wipe memory"],                    clear_memory),
    (["what can you do", "help me", "your features", "what are your features"],    show_help),
]


def route(command: str, brain=None) -> tuple[bool, str] | None:
    """
    Check if the command matches any known intent.
    Returns (success, message) if matched, else None.
    """
    cmd = command.lower().strip()

    for triggers, handler in INTENT_MAP:
        if any(t in cmd for t in triggers):
            try:
                # Some handlers (like clear_memory) accept the brain object
                import inspect
                sig = inspect.signature(handler)
                if len(sig.parameters) > 0 and "brain" in str(sig):
                    return handler(brain)
                return handler(cmd)
            except Exception as e:
                return False, f"Action failed: {str(e)[:80]}"

    return None   # No match → fall through to AI
