import logging
import os
import time

import httpx

log = logging.getLogger(__name__)

_pause_until = 0.0          # after a 429, skip LLM calls until this time


def provider():
    if os.getenv("GROQ_API_KEY"):
        return "groq"
    if os.getenv("GEMINI_API_KEY"):
        return "gemini"
    return None


def complete(system, user, timeout=4, max_tokens=80):
    """Sync call. Returns text, or None on no key / timeout / rate limit / any error."""
    global _pause_until
    if time.monotonic() < _pause_until:
        return None

    p = provider()
    try:
        if p == "groq":
            r = httpx.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {os.environ['GROQ_API_KEY']}"},
                json={"model": os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
                      "messages": [{"role": "system", "content": system},
                                   {"role": "user", "content": user}],
                      "max_tokens": max(max_tokens, 400), "temperature": 0.6,
                      "reasoning_effort": "low"},
                timeout=timeout)
            r.raise_for_status()
            return (r.json()["choices"][0]["message"]["content"] or "").strip() or None
        if p == "gemini":
            model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
            r = httpx.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
                json={"systemInstruction": {"parts": [{"text": system}]},
                      "contents": [{"role": "user", "parts": [{"text": user}]}],
                      "generationConfig": {"maxOutputTokens": max_tokens, "temperature": 0.6}},
                timeout=timeout)
            r.raise_for_status()
            return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 429:
            wait = e.response.headers.get("retry-after", "")
            try:
                secs = float(wait)
            except ValueError:
                secs = 60
            _pause_until = time.monotonic() + max(secs, 30)
            log.warning("llm rate limited, pausing %ss", int(max(secs, 30)))
        else:
            log.warning("llm call failed: %s", e.response.status_code)
    except Exception as e:  # never let the LLM break anything
        log.warning("llm call failed: %s", e)
    return None