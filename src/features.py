
import re


def classify_intent(message):
    text = message.lower()

    keywords = {
        "delivery": [
            "delivery", "shipping", "tracking",
            "delivered", "shipment", "delayed",
            "late delivery", "missing package",
            "lost package"
        ],
        "refund": [
            "refund", "money back",
            "reimburse", "payment returned"
        ],
        "order": [
            "order", "cancel",
            "cancellation", "purchase"
        ],
        "complaint": [
            "damaged", "broken", "bad service",
            "complaint", "angry", "wrong product",
            "not working", "unhappy",
            "dissatisfied", "poor service",
            "frustrated", "terrible service"
        ],
        "return": [
            "return", "return policy",
            "return product", "send it back",
            "original packaging"
        ]
    }

    scores = {}

    for intent, words in keywords.items():
        scores[intent] = sum(
            1 for word in words if word in text
        )

    best_intent = max(scores, key=scores.get)

    if scores[best_intent] == 0:
        return "general"

    return best_intent


def analyze_sentiment(message):
    """Basic keyword-based sentiment detection."""

    text = message.lower()

    negative_words = [
        "angry", "terrible", "bad", "broken",
        "damaged", "disappointed", "frustrated",
        "unacceptable", "worst", "not working",
        "unhappy", "dissatisfied", "poor",
        "hate", "upset", "delayed", "delay",
        "late", "missing", "lost", "never arrived",
        "not received", "waiting too long",
        "taking too long", "unresolved"
    ]

    positive_words = [
        "thank you", "great", "excellent",
        "good", "happy", "wonderful",
        "satisfied", "appreciate"
    ]

    def contains_keyword(keyword):
        pattern = r"\b" + re.escape(keyword) + r"\b"
        return bool(re.search(pattern, text))

    negative_score = sum(
        1 for word in negative_words
        if contains_keyword(word)
    )

    positive_score = sum(
        1 for word in positive_words
        if contains_keyword(word)
    )

    if negative_score > positive_score:
        return "negative"

    if positive_score > negative_score:
        return "positive"

    return "neutral"



def should_escalate(message, sentiment, intent):
    """Decide whether a message needs human support."""

    text = message.lower()

    escalation_phrases = [
        "speak to a human",
        "talk to an agent",
        "human support",
        "supervisor",
        "payment dispute",
        "legal action",
        "speak to someone",
        "talk to someone",
        "real person"
    ]

    # Escalate when the customer requests human support
    if any(phrase in text for phrase in escalation_phrases):
        return True

    # Escalate negative complaints
    if sentiment == "negative" and intent == "complaint":
        return True

    # Escalate serious delivery problems
    if sentiment == "negative" and intent == "delivery":
        return True

    return False
