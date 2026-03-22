"""
voice.py — Crystal-clear neural TTS via Microsoft Edge + speech recognition.

Replaces pyttsx3 (robotic) with edge-tts (human-quality neural voices).
Requires: pip install edge-tts pygame SpeechRecognition pyaudio
"""

import asyncio
import tempfile
import os
import sys
import threading
import speech_recognition as sr
import edge_tts
import pygame

from config import (
    LISTEN_TIMEOUT, PHRASE_TIMEOUT, WAKE_WORD, COL
)

# ── Voice options — uncomment the one you want ────────────────────────────────
#
# 🏆 BEST PICKS:
#   en-GB-RyanNeural        ← Deep, calm British male (most JARVIS-like) ✅ DEFAULT
#   en-US-GuyNeural         ← Clear confident American male
#   en-US-ChristopherNeural ← Warm authoritative American male
#   en-GB-ThomasNeural      ← Young crisp British male
#   en-US-EricNeural        ← Smooth friendly American male
#
VOICE       = "en-GB-RyanNeural"
VOICE_RATE  = "-5%"     # Slightly slower = more deliberate / JARVIS-like
VOICE_PITCH = "-4Hz"    # Slightly lower = deeper, more authoritative

# ─────────────────────────────────────────────────────────────────────────────
pygame.mixer.init()
_recogniser                          = sr.Recognizer()
_recogniser.energy_threshold         = 300
_recogniser.dynamic_energy_threshold = True
_recogniser.pause_threshold          = 0.8


# ── Core async TTS ────────────────────────────────────────────────────────────
async def _synthesise(text: str, filepath: str):
    """Convert text → MP3 file using Edge neural voice."""
    communicate = edge_tts.Communicate(
        text,
        voice = VOICE,
        rate  = VOICE_RATE,
        pitch = VOICE_PITCH,
    )
    await communicate.save(filepath)


def _play_audio(filepath: str):
    """Play an MP3 file and block until done."""
    pygame.mixer.music.load(filepath)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)
    pygame.mixer.music.unload()


# ── Public: speak ─────────────────────────────────────────────────────────────
def speak(text: str, print_text: bool = True):
    """
    Speak text using Microsoft Edge neural TTS.
    Falls back to print-only if audio fails.
    """
    if print_text:
        print(f"\n{COL['JARVIS']}{COL['BOLD']}  JARVIS ▶  {COL['RESET']}"
              f"{COL['JARVIS']}{text}{COL['RESET']}\n")

    # Write to temp file, play, delete
    tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
    tmp.close()

    try:
        # Run async synthesis in a clean event loop
        loop = asyncio.new_event_loop()
        loop.run_until_complete(_synthesise(text, tmp.name))
        loop.close()

        _play_audio(tmp.name)

    except Exception as e:
        print(f"{COL['ERROR']}  ✗ TTS error: {e}{COL['RESET']}")
        print(f"{COL['SYSTEM']}  (Audio unavailable — text shown above){COL['RESET']}")
    finally:
        try:
            os.unlink(tmp.name)
        except Exception:
            pass


# ── Public: listen ────────────────────────────────────────────────────────────
def listen(prompt: str = "Listening…", require_wake_word: bool = False) -> str:
    """
    Listen via microphone and return transcribed text.
    If require_wake_word=True, returns empty string unless WAKE_WORD heard.
    """
    print(f"\r{COL['SYSTEM']}  ● {prompt}{COL['RESET']}", end="", flush=True)

    try:
        with sr.Microphone() as source:
            _recogniser.adjust_for_ambient_noise(source, duration=0.3)
            audio = _recogniser.listen(
                source,
                timeout          = LISTEN_TIMEOUT,
                phrase_time_limit= PHRASE_TIMEOUT
            )

        text = _recogniser.recognize_google(audio).lower().strip()
        print(f"\r{COL['USER']}{COL['BOLD']}  YOU  ▶  {COL['RESET']}"
              f"{COL['USER']}{text}{COL['RESET']}  ")

        if require_wake_word and WAKE_WORD not in text:
            return ""

        # Strip wake word from command
        if WAKE_WORD in text:
            text = text.replace(WAKE_WORD, "").strip().lstrip(",").strip()

        return text

    except sr.WaitTimeoutError:
        print(f"\r{COL['SYSTEM']}  ○ No speech detected.{COL['RESET']}  ", end="")
        return ""
    except sr.UnknownValueError:
        print(f"\r{COL['SYSTEM']}  ○ Couldn't understand.{COL['RESET']}  ", end="")
        return ""
    except sr.RequestError as e:
        print(f"\r{COL['ERROR']}  ✗ Network error: {e}{COL['RESET']}  ")
        return ""
    except OSError:
        print(f"\r{COL['ERROR']}  ✗ Microphone not found. Run with --text flag.{COL['RESET']}  ")
        return ""


# ── Public: typed input fallback ──────────────────────────────────────────────
def typed_input(prompt: str = "") -> str:
    """Fallback for when voice isn't available."""
    try:
        raw = input(f"{COL['USER']}{COL['BOLD']}  YOU  ▶  {COL['RESET']}"
                    f"{COL['USER']}{prompt}").strip()
        print(COL['RESET'], end="")
        return raw.lower()
    except (EOFError, KeyboardInterrupt):
        return "exit"
