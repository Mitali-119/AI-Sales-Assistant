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
from tools import mock_lead_capture


# ---------------------------------------------------------------------------
# Known service and solution interests used by the sales bot demo
# ---------------------------------------------------------------------------
KNOWN_PLATFORMS = [
    "website", "web development", "website development",
    "mobile app", "mobile app development", "app development",
    "cloud hosting", "hosting",
    "enterprise software", "software solution", "custom software",
    "ai bot", "sales bot", "support bot", "customer care bot",
    "automation", "ai automation", "smart ai solution",
]

QUESTION_STARTERS = (
    "what", "why", "how", "when", "where", "who", "which",
    "can", "do", "does", "is", "are", "tell", "explain", "show",
)

END_COMMANDS = {
    "exit", "quit", "end", "stop", "bye", "goodbye", "close", "terminate",
    "end chat", "stop chat", "quit chat", "exit chat",
}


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
            "unknown_count": 0,
            "ended": False,
        }

    if _is_end_command(user_input):
        state["ended"] = True
        return (
            "Thanks for chatting. The sales conversation has ended. "
            "Start a new chat whenever you want to continue.",
            state,
        )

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
        "Hello! I'm an AI Sales Assistant. I can explain services, qualify your needs, "
        "answer pricing and implementation questions, handle common objections, and capture "
        "lead details for follow-up. What are you looking to build?"
    )


def _handle_product_query(user_input: str, state: dict) -> str:
    try:
        local_answer = _get_local_flowzint_answer(user_input)
        if local_answer:
            state["unknown_count"] = 0
            return local_answer

        from rag import get_answer

        answer = get_answer(user_input)

        fallback_phrases = ["I apologize", "I couldn't find", "I don't have"]
        is_fallback = any(phrase in answer for phrase in fallback_phrases)

        if answer and not is_fallback:
            return (
                f"{answer}\n\n"
                "Is there anything else you'd like to know?"
            )
        return (
            "Could you be more specific? For example, are you "
            "interested in websites, mobile apps, cloud hosting, enterprise software, AI bots, or sales automation?"
        )

    except Exception:
        return _get_helpful_fallback(user_input, state)


def _handle_high_intent(user_input: str, state: dict) -> str:
    lead_stage = state.get("lead_stage", "initial")

    # Step 0: kick off collection
    if lead_stage == "initial":
        state["lead_stage"] = "collecting_name"
        return (
            "Great, I can capture that as a qualified sales lead. "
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
                "What's your email address so we can send you service details?"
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
                "Last question - which service or solution are you interested in? "
                "(Website development, mobile app development, cloud hosting, enterprise software, AI bot, etc.)"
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

            # All fields collected - fire lead capture and email workflow.
            lead_result = mock_lead_capture(
                state["name"],
                state["email"],
                state["platform"],
            )
            email_delivery = lead_result.get("email_delivery", {})
            email_note = _format_email_delivery_note(email_delivery)

            return (
                f"You're all set, {state['name']}! "
                f"We've captured your details and will reach out to {state['email']} "
                f"with the right information for {state['platform']}. "
                f"{email_note} "
                "Is there anything else you'd like to know?"
            )

        return (
            "Could you let me know which service you need? "
            "For example: website development, mobile app development, cloud hosting, enterprise software, or AI bot."
        )

    # Already complete
    elif lead_stage == "complete":
        return (
            f"Thanks for your interest, {state['name']}! "
            "Is there anything specific you'd like to know?"
        )

    return (
        "I'm here to help with sales discovery and lead qualification. "
        "What would you like to know?"
    )


def _handle_default_query(user_input: str, state: dict) -> str:
    local_answer = _get_local_flowzint_answer(user_input)
    if local_answer:
        state["unknown_count"] = 0
        return local_answer

    text = user_input.lower().strip()
    if text.endswith("?") or text.startswith(QUESTION_STARTERS):
        return _get_helpful_fallback(user_input, state)

    return _get_helpful_fallback(user_input, state)


def _get_local_flowzint_answer(user_input: str) -> str:
    text = user_input.lower().strip()

    if any(phrase in text for phrase in ["who are you", "what are you", "your role"]):
        return (
            "I'm an AI Sales Assistant built to answer buyer questions, recommend suitable "
            "services, qualify intent, collect lead details, and support follow-up workflows. "
            "This demo uses real FlowZint service categories as its business data."
        )

    if any(word in text for word in ["service", "services", "what do you do", "offer", "provide", "sell"]):
        return (
            "This sales bot can discuss website development, mobile app development, cloud hosting, "
            "enterprise software solutions, and AI bot or automation projects using FlowZint service data. "
            "If you tell me what you want to build, I can guide you to the right service."
        )

    if any(word in text for word in ["website", "web development", "landing page"]):
        return (
            "For website development, the best fit is a modern business website, "
            "startup sites, landing pages, and product showcase pages. "
            "To capture this as a lead, say 'I want to get started with website development'."
        )

    if any(word in text for word in ["mobile app", "app development", "android", "ios"]):
        return (
            "For mobile app development, this is a good fit when a business needs a "
            "customer-facing app, internal workflow app, or startup product app. "
            "I can capture your details if you want the team to follow up."
        )

    if any(word in text for word in ["cloud", "hosting", "deploy", "deployment"]):
        return (
            "For cloud hosting, the sales fit is a team that needs websites or software projects "
            "online and available to users. Pricing depends on the project and hosting needs."
        )

    if any(word in text for word in ["enterprise", "custom software", "dashboard", "workflow"]):
        return (
            "Enterprise software is useful for custom internal tools, "
            "dashboards, workflow systems, and automation-backed business software."
        )

    if any(word in text for word in ["sales bot", "support bot", "customer care bot", "ai bot", "automation"]):
        return (
            "AI bot options include Sales Bots, Support Chat Bots, Customer Care Bots, "
            "AI automation systems, and smart AI solutions. This project best fits the Sales Bot "
            "track because it answers buyer questions, qualifies intent, and captures leads."
        )

    if any(word in text for word in ["qualify", "qualification", "lead score", "lead scoring", "hot lead", "cold lead"]):
        return (
            "A sales bot qualifies leads by checking intent, need, budget or scope, timeline, "
            "contact details, and service fit. In this project, high-intent messages trigger a "
            "simple qualification flow that captures name, email, and service interest."
        )

    if any(word in text for word in ["follow up", "follow-up", "next step", "next steps", "after lead"]):
        return (
            "After capturing a lead, a sales bot should confirm the request, store the lead, "
            "recommend a follow-up action, and route the user to the right team or service. "
            "This project logs leads locally and can be extended to CRM, email, or WhatsApp workflows."
        )

    if any(word in text for word in ["objection", "expensive", "too costly", "trust", "why should", "benefit", "benefits"]):
        return (
            "For objections, a good sales bot should acknowledge the concern, explain value, "
            "avoid overpromising, and offer a low-friction next step. For example, if pricing is a concern, "
            "it can explain that cost depends on scope and offer to collect details for an accurate quote."
        )

    if any(word in text for word in ["industry", "industries", "use case", "use cases", "business type"]):
        return (
            "This sales bot pattern can work for SaaS, agencies, education, healthcare, real estate, "
            "e-commerce, local services, and B2B companies. The knowledge base can be swapped for any "
            "company's real services, pricing rules, FAQs, and lead workflow."
        )

    if any(word in text for word in ["crm", "whatsapp", "email", "integration", "integrate", "webhook"]):
        return (
            "This project currently captures leads locally, but the architecture can be extended with "
            "WhatsApp webhooks, CRM sync, email notifications, Google Sheets logging, or dashboard routing."
        )

    if any(word in text for word in ["resume", "github", "portfolio", "project"]):
        return (
            "For a resume, describe this as an AI Sales Bot or Lead Qualification Agent. "
            "Mention RAG-based answers, intent detection, stateful lead capture, service recommendation, "
            "and extensible CRM or WhatsApp integration."
        )

    if "hackathon" in text or any(word in text for word in ["prize", "winner", "credits", "certificate", "internship"]):
        return (
            "The FlowZint AI Hackathon 2026 has a prize pool of Rs. 3,00,000. "
            "Participants receive 5000 FlowZint Credits and a verified certificate. "
            "Top winners receive cash prizes, internship opportunities, and extra FlowZint Credits."
        )

    if any(word in text for word in ["evaluation", "evaluated", "evaluate", "criteria", "marks", "score", "judging"]):
        return (
            "The hackathon evaluation criteria are: Model Innovation & Novelty 30%, "
            "Real-World Applicability 25%, Technical Architecture 25%, and Documentation Clarity 20%."
        )

    if any(word in text for word in ["price", "pricing", "cost", "quote", "quotation", "package"]):
        return (
            "The available FlowZint service data does not list fixed pricing. "
            "Pricing depends on the selected service and project scope. I can capture your "
            "name, email, and service interest so the team can follow up with a relevant quote."
        )

    return ""


def _get_helpful_fallback(user_input: str, state: dict | None = None) -> str:
    fallbacks = [
        (
            "I did not fully understand that. You can ask me about service recommendations, "
            "pricing guidance, lead qualification, AI bot use cases, CRM integration, or follow-up workflows."
        ),
        (
            "I may need a little more context. Tell me your business goal, for example: "
            "'I need a website', 'I want a sales bot', 'How do you qualify leads?', or 'Can this connect to CRM?'"
        ),
        (
            "I can help best when the question is about a sales workflow, service need, or buyer concern. "
            "Try asking about websites, mobile apps, cloud hosting, enterprise software, objections, pricing, or lead capture."
        ),
        (
            "That looks outside my current sales-assistant knowledge. I can still help you choose a service, "
            "prepare a quote request, qualify a lead, or explain how this bot can be used in a real business."
        ),
    ]

    if state is None:
        return fallbacks[0]

    count = int(state.get("unknown_count", 0))
    state["unknown_count"] = count + 1
    return fallbacks[count % len(fallbacks)]


def _is_end_command(user_input: str) -> bool:
    cleaned = re.sub(r"[^a-z\s]", "", user_input.lower()).strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned in END_COMMANDS


def _format_email_delivery_note(email_delivery: Dict[str, Any]) -> str:
    if email_delivery.get("sent"):
        return "I've also sent service details to your email."

    status = email_delivery.get("status", "")
    if status == "queued_no_smtp_config":
        return (
            "Email sending is not configured yet, so I saved the service-details "
            "email in the local outbox for this demo."
        )

    if status == "smtp_failed":
        return (
            "I tried to send the email, but SMTP failed, so I saved the email "
            "in the local outbox for retry."
        )

    return "I've prepared the service-details email for follow-up."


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
