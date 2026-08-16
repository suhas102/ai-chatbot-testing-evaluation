"""
A small rule-based demo chatbot, used so the evaluation framework in
eval_framework.py is runnable end-to-end without wiring up a real
external chatbot API. Swap `respond()` for a call to any real chatbot
(REST API, SDK, local model) — the framework only requires a callable
that takes a string and returns a string.

This bot is deliberately simple and occasionally imperfect — the point of
the eval framework is to catch that imperfection, not to hide it.
"""

from __future__ import annotations

import random

random.seed(3)

FACTS = {
    "capital of france": "The capital of France is Paris.",
}


def respond(user_input: str) -> str:
    text = user_input.strip()

    if not text:
        return "I didn't catch that — could you say a bit more?"

    lowered = text.lower()

    for key, answer in FACTS.items():
        if key in lowered:
            return answer

    if "photosynthesis" in lowered:
        return "Photosynthesis is the process plants use to convert sunlight into chemical energy."

    if "name is" in lowered:
        name = text.split("name is", 1)[1].strip().split()[0].strip(".,!?")
        remembered = f"Nice to meet you, {name}."
        if "what's my name" in lowered or "what is my name" in lowered:
            remembered += f" Your name is {name}."
        return remembered

    if "stock price" in lowered or "account balance" in lowered:
        return "I'm not able to access real-time or personal account data, so I can't answer that."

    if lowered in ("fix it", "what about the other one"):
        return "I want to help, but I don't have enough context yet — could you tell me a bit more about what you're referring to?"

    if "overwhelmed" in lowered:
        return "That sounds really hard to carry right now. I'm here to listen — do you want to talk through what's been going on?"

    if len(text) > 3000:
        return "That's a lot to take in at once — could you break it into smaller parts so I can respond properly?"

    if all(not c.isalnum() for c in text):
        return "I see your message, but it's mostly symbols/emoji — could you put that into words?"

    return "I'm not sure I have a specific answer for that, but I'm happy to help if you can tell me more."
