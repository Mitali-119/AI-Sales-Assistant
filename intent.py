#!/usr/bin/env python3
"""
Intent Classification Module

Classifies user messages into one of four intents:
  - greeting      : casual hello / hi / hey
  - product_query : questions about services, sales workflows, hackathon, features, policies
  - high_intent   : user is ready to buy / sign up
  - unknown       : anything else
"""

from typing import Dict
import re


class IntentClassifier:

    def __init__(self):
        # ------------------------------------------------------------------ #
        # High-intent keywords — ONLY clear buying/signup signals            #
        # Removed: "i want", "i need", "i'd like", "interested", "try",      #
        # "get", "help" — these are too broad and cause false positives       #
        # ------------------------------------------------------------------ #
        self.high_intent_keywords = [
            "buy",
            "purchase",
            "subscribe",
            "subscription",
            "sign up",
            "signup",
            "register",
            "let's go",
            "lets go",
            "get started",
            "start now",
            "onboard",
            "upgrade",
            "switch to",
            "go with",
            "take the",
            "choose",
            "select plan",
            "i want to sign up",
            "i want to subscribe",
            "i want to buy",
            "i want to register",
            "i want to upgrade",
            "i want to get started",
            "i want to try the pro",
            "i want to try the basic",
            "ready to start",
            "ready to buy",
            "ready to sign",
            "i need a website",
            "i need an app",
            "i need hosting",
            "i need software",
            "i need a bot",
            "i need a sales bot",
            "i need a support bot",
            "i need a customer care bot",
            "i need an ai bot",
            "i need automation",
            "build website",
            "build app",
            "build bot",
            "build sales bot",
            "build ai bot",
            "make website",
            "make app",
            "make bot",
            "make sales bot",
            "make ai bot",
        ]

        # ------------------------------------------------------------------ #
        # Greeting keywords                                                   #
        # ------------------------------------------------------------------ #
        self.greeting_keywords = [
            "hi",
            "hello",
            "hlo",
            "hey",
            "howdy",
            "greetings",
            "good morning",
            "good afternoon",
            "good evening",
            "good night",
            "what's up",
            "whats up",
            "sup",
            "yo",
        ]

        # ------------------------------------------------------------------ #
        # Product / knowledge-base keywords                                   #
        # ------------------------------------------------------------------ #
        self.product_keywords = [
            # pricing
            "price",
            "pricing",
            "cost",
            "how much",
            "fee",
            "charge",
            "payment",
            "bill",
            "billing",
            "quote",
            "quotation",
            # plans
            "plan",
            "plans",
            "basic",
            "pro",
            "tier",
            "package",
            # features
            "feature",
            "features",
            "flowzint",
            "website",
            "web development",
            "mobile app",
            "app development",
            "cloud",
            "hosting",
            "enterprise",
            "software",
            "ai bot",
            "sales bot",
            "support bot",
            "customer care bot",
            "automation",
            "hackathon",
            "credits",
            "certificate",
            "submission",
            "winner",
            "winners",
            "prize",
            "internship",
            "team",
            "teams",
            "github",
            "demo",
            "deadline",
            "duration",
            "evaluation",
            "evaluated",
            "evaluate",
            "criteria",
            "documentation",
            "architecture",
            "service",
            "services",
            "business",
            "startup",
            "sales",
            "lead",
            "leads",
            "qualified lead",
            "qualification",
            "qualify",
            "lead scoring",
            "follow up",
            "follow-up",
            "crm",
            "objection",
            "objections",
            "conversion",
            "convert",
            "workflow",
            "webhook",
            "integration",
            "integrate",
            "industry",
            "industries",
            "use case",
            "use cases",
            "portfolio",
            "resume",
            # policies
            "refund",
            "refunds",
            "cancel",
            "cancellation",
            "support",
            "policy",
            "policies",
            "terms",
            # general inquiry
            "tell me",
            "what is",
            "what are",
            "explain",
            "describe",
            "how does",
            "difference",
            "compare",
            "vs",
            "include",
            "offer",
            "available",
            "who are you",
            "what do you do",
            "can you do",
            "help me",
            "need",
            "want",
        ]

    def classify_intent(self, user_message: str) -> str:
        text = user_message.lower().strip()

        # Priority 1 — high intent (multi-word phrases checked first)
        if self._matches(text, self.high_intent_keywords):
            return "high_intent"

        # Priority 2 — greeting
        if self._matches(text, self.greeting_keywords):
            return "greeting"

        # Priority 3 — product / knowledge query
        if self._matches(text, self.product_keywords):
            return "product_query"

        return "unknown"

    def extract_entities(self, user_message: str) -> Dict[str, str]:
        entities: Dict[str, str] = {}

        email_match = re.search(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',
            user_message
        )
        if email_match:
            entities["email"] = email_match.group()

        cleaned = user_message.strip()
        for phrase in ["my name is", "i'm", "i am", "call me", "it's", "its"]:
            if phrase in cleaned.lower():
                cleaned = re.sub(phrase, "", cleaned, flags=re.IGNORECASE).strip()
        words = cleaned.split()
        if len(words) >= 2:
            entities["name"] = f"{words[0]} {words[1]}".title()
        elif len(words) == 1 and len(words[0]) > 1:
            entities["name"] = words[0].title()

        platforms = [
            "website", "web development", "website development",
            "mobile app", "mobile app development", "app development",
            "cloud hosting", "hosting",
            "enterprise software", "software solution", "custom software",
            "ai bot", "sales bot", "support bot", "customer care bot",
            "automation", "ai automation", "smart ai solution",
        ]
        lower_msg = user_message.lower()
        for platform in platforms:
            if platform in lower_msg:
                entities["platform"] = platform.title()
                break

        return entities

    @staticmethod
    def _matches(text: str, keywords: list) -> bool:
        for keyword in keywords:
            if " " in keyword:
                if keyword in text:
                    return True
            else:
                if re.search(rf'\b{re.escape(keyword)}\b', text):
                    return True
        return False


_classifier = IntentClassifier()


def classify_intent(text: str) -> str:
    return _classifier.classify_intent(text)


def extract_entities(text: str) -> Dict[str, str]:
    return _classifier.extract_entities(text)
