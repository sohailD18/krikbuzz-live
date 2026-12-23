import re
from ai import llm

def llm_flags(text):
    """True only if the LLM clearly says ABUSIVE. Fails open (keyword filter still ran)."""
    if not llm.provider():
        return False
    out = llm.complete("Reply with exactly ABUSIVE or OK. ABUSIVE means harassment, slurs, "
                       "threats or hate. Banter about cricket is OK.", text, timeout=2, max_tokens=3)
    return bool(out) and out.strip().upper().startswith("ABUSIVE")

# Starter list. Extend it. Matching is on whole words, case-insensitive.
BLOCKED = {"idiot", "stupid", "moron", "bastard", "bitch", "fuck", "shit",
           "asshole", "slut", "kill yourself", "kys"}

_norm = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "@": "a", "$": "s"})


def is_abusive(text: str) -> bool:
    t = text.lower().translate(_norm)
    t = re.sub(r"[^a-z\s]", "", t)
    padded = f" {t} "
    return any(f" {w} " in padded for w in BLOCKED)