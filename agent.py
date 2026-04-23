#!/usr/bin/env python3
"""
Conversational AI Agent - Main Agent Logic

Orchestrates intent classification, RAG knowledge retrieval,
and lead-capture tool execution.

Requirements: Python 3.9+
"""

import re
from typing import Tuple, Dict, Any

from intent import classify_intent, extract_entities
from rag import get_answer
from tools import mock_lead_capture


# ---------------------------------------------------------------------------
# Known platforms
# ---------------------------------------------------------------------------
KNOWN_PLATFORMS = [
    "youtube", "instagram", "twitter", "x",
    "linkedin", "tiktok", "facebook", "twitch",
    "snapchat", "pinterest", "threads",
]


# ---------------------------------------------------------------------------
# Core message processor
# ---------------------------------------------------------------------------

def process_message(user_input: str, state: dict) -> Tuple[str, dict]:
    if not state:
        state = {
            "name":       "",
            "email":      "",
            "platform":   "",
            "intent":     "",
            "lead_stage": "initial",
        }

    # Skip intent detection when mid lead-capture
    mid_capture_stages = {"collecting_name", "collecting_email", "collecting_platform"}
    if state.get("lead_stage") in mid_capture_stages:
        return _handle_high_intent(user_input, state), state

    # Normal intent flow
    intent = classify_intent(user_input)
    state["intent"] = intent

    if intent == "greeting":
        response = _handle_greeting(user_input, state)
    elif intent == "product_query":
        response = _handle_product_query(user_input, state)
    elif intent == "high_intent":
        response = _handle_high_intent(user_input, state)
    else:
        response = _handle_default_query(user_input, state)

    return response, state


# ---------------------------------------------------------------------------
# Intent handlers
# ---------------------------------------------------------------------------

def _handle_greeting(user_input: str, state: dict) -> str:
    return (
        "Hello! I'm here to help you learn about AutoStream, our automated "
        "video editing platform for content creators. What would you like to know?"
    )


def _handle_product_query(user_input: str, state: dict) -> str:
    try:
        answer = get_answer(user_input)

        fallback_phrases = ["I apologize", "I couldn't find", "I don't have"]
        is_fallback = any(phrase in answer for phrase in fallback_phrases)

        if answer and not is_fallback:
            return (
                f"{answer}\n\n"
                "Is there anything else about AutoStream you'd like to know?"
            )
        return (
            "Could you be more specific? For example, are you "
            "interested in our pricing plans, features, or refund policy?"
        )

    except Exception:
        return (
            "I'm here to help with AutoStream! What specific aspect "
            "would you like to learn about?"
        )


def _handle_high_intent(user_input: str, state: dict) -> str:
    lead_stage = state.get("lead_stage", "initial")

    # Step 0: kick off collection
    if lead_stage == "initial":
        state["lead_stage"] = "collecting_name"
        return (
            "Great to hear you're interested in AutoStream! "
            "To get you started, could you please tell me your name?"
        )

    # Step 1: collect name
    elif lead_stage == "collecting_name":
        name = _extract_name_from_input(user_input)
        if name:
            state["name"] = name
            state["lead_stage"] = "collecting_email"
            return (
                f"Nice to meet you, {name}! "
                "What's your email address so we can send you plan details?"
            )
        return "I didn't catch your name. Could you please tell me your name?"

    # Step 2: collect email
    elif lead_stage == "collecting_email":
        email = _extract_email_from_input(user_input)
        if email:
            state["email"] = email
            state["lead_stage"] = "collecting_platform"
            return (
                f"Perfect! Thanks, {state['name']}. "
                "Last question — which platform do you create content on? "
                "(YouTube, Instagram, TikTok, LinkedIn, etc.)"
            )
        return (
            "That doesn't look like a valid email address. "
            "Please enter a valid email. (e.g. name@example.com)"
        )

    # Step 3: collect platform
    elif lead_stage == "collecting_platform":
        platform = _extract_platform_from_input(user_input)
        if platform:
            state["platform"] = platform
            state["lead_stage"] = "complete"

            # All fields collected — fire the tool
            mock_lead_capture(state["name"], state["email"], state["platform"])

            return (
                f"You're all set, {state['name']}! 🎉 "
                f"We've captured your details and will reach out to {state['email']} "
                f"with everything you need to get started on {state['platform']}. "
                "Is there anything else you'd like to know about AutoStream?"
            )

        return (
            "Could you let me know which platform you use? "
            "For example: YouTube, Instagram, TikTok, LinkedIn."
        )

    # Already complete
    elif lead_stage == "complete":
        return (
            f"Thanks for your interest, {state['name']}! "
            "Is there anything specific about AutoStream you'd like to know?"
        )

    return (
        "I'm here to help you with AutoStream! "
        "What would you like to know about our platform?"
    )


def _handle_default_query(user_input: str, state: dict) -> str:
    return (
        "I'm here to help you learn about AutoStream! "
        "I can tell you about our features, pricing, and how to get started. "
        "What would you like to know?"
    )


# ---------------------------------------------------------------------------
# Helper extractors
# ---------------------------------------------------------------------------

def _extract_name_from_input(user_input: str) -> str:
    text = user_input.strip()

    for phrase in ["my name is", "i'm", "i am", "call me", "it's", "its"]:
        text = re.sub(re.escape(phrase), "", text, flags=re.IGNORECASE).strip()

    words = text.split()

    # FIX: only accept alphabetic words as name — rejects "dippsi-aiewjo", "123" etc.
    if len(words) >= 2 and all(w.isalpha() for w in words[:2]):
        return " ".join(words[:2]).title()
    if len(words) == 1 and words[0].isalpha() and len(words[0]) > 1:
        return words[0].title()

    return ""


def _extract_email_from_input(user_input: str) -> str:
    """Extract and validate email using strict regex."""
    pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'
    matches = re.findall(pattern, user_input)
    return matches[0] if matches else ""


def _extract_platform_from_input(user_input: str) -> str:
    lower = user_input.lower()
    for platform in KNOWN_PLATFORMS:
        if platform in lower:
            return platform.title()
    return ""


# ---------------------------------------------------------------------------
# ConversationalAgent class
# ---------------------------------------------------------------------------

class ConversationalAgent:
    """
    Stateful wrapper around process_message.
    Maintains conversation state across multiple turns.
    """

    def __init__(self):
        self.state: dict = {}

    def process_message(self, user_message: str) -> str:
        response, self.state = process_message(user_message, self.state)
        return response

    def get_conversation_context(self) -> Dict[str, Any]:
        return self.state.copy()

    def reset(self) -> None:
        self.state = {}