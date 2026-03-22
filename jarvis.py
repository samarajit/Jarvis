"""
jarvis.py — Main entry point.

Run:   python jarvis.py          (voice mode)
       python jarvis.py --text   (text mode — no mic needed)

Requires:  pip install -r requirements.txt
           Add Gemini API key in config.py
"""

import sys
import time
import threading
import itertools
import os
from config import JARVIS_NAME, USER_NAME, WAKE_WORD, COL
from voice   import speak, listen, typed_input
from brain   import JarvisBrain
from actions import route


# ═══════════════════════════════════════════════════════════════════════════════
#  TERMINAL UI
# ═══════════════════════════════════════════════════════════════════════════════

BANNER = r"""
   ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗
   ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝
   ██║███████║██████╔╝██║   ██║██║███████╗
██ ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║
╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║
 ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝
"""

STATUS_LINE = f"  Just A Rather Very Intelligent System  •  Built with Python + Gemini AI"


def print_banner():
    os.system("cls" if os.name == "nt" else "clear")
    print(f"{COL['JARVIS']}{COL['BOLD']}{BANNER}{COL['RESET']}")
    print(f"{COL['DIM']}{STATUS_LINE}{COL['RESET']}\n")
    print(f"{COL['SYSTEM']}{'─' * 62}{COL['RESET']}\n")


def print_status(label: str, value: str, ok: bool = True):
    icon  = "✓" if ok else "✗"
    color = COL["SUCCESS"] if ok else COL["ERROR"]
    print(f"  {color}{icon}{COL['RESET']}  {COL['DIM']}{label:<20}{COL['RESET']}{value}")


def spinner(message: str, stop_event: threading.Event):
    """Animated dots while something loads."""
    frames = itertools.cycle(["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"])
    while not stop_event.is_set():
        print(f"\r  {COL['SYSTEM']}{next(frames)}  {message}{COL['RESET']}", end="", flush=True)
        time.sleep(0.08)
    print(f"\r{' ' * (len(message) + 10)}\r", end="")


# ═══════════════════════════════════════════════════════════════════════════════
#  BOOT SEQUENCE
# ═══════════════════════════════════════════════════════════════════════════════

def boot(text_mode: bool) -> tuple[JarvisBrain, bool]:
    """Initialise all systems and report status."""
    print_banner()
    print(f"  {COL['BOLD']}Initialising systems…{COL['RESET']}\n")

    brain = JarvisBrain()

    # ── Check AI brain ─────────────────────────────────────────────────────────
    stop = threading.Event()
    t    = threading.Thread(target=spinner, args=("Connecting to Gemini AI…", stop))
    t.start()
    ai_ok = brain.initialise()
    stop.set(); t.join()
    print_status("Gemini AI", "Connected" if ai_ok else "OFFLINE — check API key", ai_ok)

    # ── Check voice ────────────────────────────────────────────────────────────
    mic_ok = False
    if not text_mode:
        try:
            import speech_recognition as sr
            sr.Recognizer(); sr.Microphone()
            mic_ok = True
        except Exception:
            pass
    print_status("Microphone", "Ready" if mic_ok else ("Text mode" if text_mode else "Not found — use --text"), mic_ok or text_mode)
    print_status("TTS Voice",  "Ready")
    print_status("Action Engine", f"{sum(len(t) for t,_ in __import__('actions').INTENT_MAP)} triggers loaded")

    use_voice = mic_ok and not text_mode

    print(f"\n{COL['SYSTEM']}{'─' * 62}{COL['RESET']}\n")

    # ── Wake word or ready message ─────────────────────────────────────────────
    if use_voice:
        boot_msg = f"All systems online. Say '{WAKE_WORD}' followed by your command, {USER_NAME}."
    else:
        boot_msg = f"All systems online. Type your command, {USER_NAME}."

    speak(boot_msg)
    return brain, use_voice


# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN LOOP
# ═══════════════════════════════════════════════════════════════════════════════

def run(brain: JarvisBrain, use_voice: bool):
    mode_hint = (f"  {COL['DIM']}[voice mode — say '{WAKE_WORD} + command'  |  Ctrl+C to quit]{COL['RESET']}"
                 if use_voice else
                 f"  {COL['DIM']}[text mode — type command and press Enter  |  'quit' to exit]{COL['RESET']}")
    print(mode_hint + "\n")

    while True:
        try:
            # ── Get input ──────────────────────────────────────────────────────
            if use_voice:
                command = listen("Waiting… (say 'Jarvis, <command>')", require_wake_word=True)
            else:
                command = typed_input()

            if not command:
                continue

            command_clean = command.strip().lower()

            # ── Exit triggers ──────────────────────────────────────────────────
            if command_clean in ("exit", "quit", "goodbye", "bye", "shut down", "shutdown"):
                speak(f"Shutting down. Goodbye, {USER_NAME}.")
                break

            # ── Route to action or AI ──────────────────────────────────────────
            result = route(command_clean, brain)

            if result is not None:
                success, message = result
                if not success:
                    print(f"  {COL['ERROR']}  Action failed.{COL['RESET']}")
                speak(message)

            elif brain.ready:
                # Fall through to Gemini AI
                stop  = threading.Event()
                think = threading.Thread(
                    target=spinner,
                    args=(f"{JARVIS_NAME} is thinking…", stop)
                )
                think.start()
                reply = brain.ask(command_clean)
                stop.set(); think.join()
                speak(reply)

            else:
                speak("My AI brain isn't connected. Please add your Gemini API key in config.py.")

            print()   # breathing room between exchanges

        except KeyboardInterrupt:
            print()
            speak(f"Shutting down. Goodbye, {USER_NAME}.")
            break


# ═══════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    text_mode = "--text" in sys.argv or "-t" in sys.argv
    brain, use_voice = boot(text_mode)
    run(brain, use_voice)


if __name__ == "__main__":
    main()
