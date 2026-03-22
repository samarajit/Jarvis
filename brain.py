"""
brain.py — Groq AI integration with full conversation memory.
Switched from Gemini to Groq: free, no billing, faster responses.
"""

from groq import Groq
from config import (
    GROQ_API_KEY, GROQ_MODEL, MAX_HISTORY,
    AI_TEMPERATURE, SYSTEM_PROMPT, COL
)


class JarvisBrain:
    """
    Wraps the Groq client with conversation history so JARVIS
    actually remembers what you said earlier in the session.
    """

    def __init__(self):
        self._ready   = False
        self._client  = None
        self._history = []   # list of {role, content} dicts

    # ── Setup ─────────────────────────────────────────────────────────────────
    def initialise(self) -> bool:
        """Connect to Groq. Returns True on success."""
        if GROQ_API_KEY == "YOUR_GROQ_API_KEY_HERE":
            print(f"{COL['ERROR']}  ✗ Add your Groq API key in config.py{COL['RESET']}")
            print(f"{COL['SYSTEM']}    Get a free key at: console.groq.com{COL['RESET']}")
            return False
        try:
            self._client = Groq(api_key=GROQ_API_KEY)
            # Quick test call to verify key works
            self._client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[{"role": "user", "content": "hi"}],
                max_tokens=5
            )
            self._ready = True
            return True
        except Exception as e:
            print(f"{COL['ERROR']}  ✗ Groq init failed: {e}{COL['RESET']}")
            return False

    @property
    def ready(self) -> bool:
        return self._ready

    # ── Ask ───────────────────────────────────────────────────────────────────
    def ask(self, user_text: str, context: str = "") -> str:
        """
        Send a message to Groq and return the response string.
        context: optional extra info injected before the user message.
        """
        if not self._ready:
            return "My AI module isn't connected. Please check your Groq API key."

        prompt = f"{context}\n{user_text}" if context else user_text

        # Build messages: system prompt + history + new message
        messages = (
            [{"role": "system", "content": SYSTEM_PROMPT}]
            + self._history
            + [{"role": "user", "content": prompt}]
        )

        try:
            response = self._client.chat.completions.create(
                model       = GROQ_MODEL,
                messages    = messages,
                temperature = AI_TEMPERATURE,
                max_tokens  = 256,
            )
            reply = response.choices[0].message.content.strip()

            # Save to history
            self._history.append({"role": "user",      "content": prompt})
            self._history.append({"role": "assistant", "content": reply})

            # Trim history to avoid token bloat
            if len(self._history) > MAX_HISTORY * 2:
                self._history = self._history[-(MAX_HISTORY * 2):]

            return reply

        except Exception as e:
            return f"I encountered an issue: {str(e)[:120]}"

    # ── Memory ────────────────────────────────────────────────────────────────
    def clear_memory(self):
        """Wipe conversation history — fresh start."""
        self._history = []

    def memory_size(self) -> int:
        """Return number of stored exchanges."""
        return len(self._history) // 2
