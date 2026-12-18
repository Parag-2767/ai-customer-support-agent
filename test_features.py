
import unittest

from src.features import (
    classify_intent,
    analyze_sentiment,
    should_escalate
)


class TestCustomerSupportFeatures(unittest.TestCase):

    # Test 1: Intent classification

    def test_complaint_intent(self):
        self.assertEqual(
            classify_intent("I am unhappy with your service."),
            "complaint"
        )

    def test_refund_intent(self):
        self.assertEqual(
            classify_intent("Where is my refund?"),
            "refund"
        )

    def test_return_intent(self):
        self.assertEqual(
            classify_intent("Can I return a product?"),
            "return"
        )

    def test_general_intent(self):
        self.assertEqual(
            classify_intent("Hello, how are you?"),
            "general"
        )

    # Test 2: Sentiment analysis

    def test_negative_sentiment(self):
        self.assertEqual(
            analyze_sentiment("I am very angry"),
            "negative"
        )

    def test_positive_sentiment(self):
        self.assertEqual(
            analyze_sentiment("Thank you, excellent service"),
            "positive"
        )

    def test_neutral_sentiment(self):
        self.assertEqual(
            analyze_sentiment("Where is my order?"),
            "neutral"
        )

    def test_delayed_delivery_is_negative(self):
        self.assertEqual(
            analyze_sentiment("My delivery is delayed"),
            "negative"
        )

    def test_late_delivery_is_negative(self):
        self.assertEqual(
            analyze_sentiment("My package is late"),
            "negative"
        )

    def test_unhappy_is_negative(self):
        self.assertEqual(
            analyze_sentiment("I am unhappy with the service"),
            "negative"
        )

    # Test 3: Human support escalation

    def test_complaint_escalation(self):
        self.assertTrue(
            should_escalate(
                "I am unhappy with your service.",
                "negative",
                "complaint"
            )
        )

    def test_human_support_request(self):
        self.assertTrue(
            should_escalate(
                "I want to speak to a human.",
                "neutral",
                "general"
            )
        )

    def test_no_escalation(self):
        self.assertFalse(
            should_escalate(
                "Where is my order?",
                "neutral",
                "delivery"
            )
        )

    def test_negative_delivery_escalation(self):
        self.assertTrue(
            should_escalate(
                "My delivery is delayed",
                "negative",
                "delivery"
            )
        )

    def test_human_request_escalation(self):
        self.assertTrue(
            should_escalate(
                "I want to speak to a human",
                "neutral",
                "general"
            )
        )

    def test_neutral_delivery_no_escalation(self):
        self.assertFalse(
            should_escalate(
                "Where is my order?",
                "neutral",
                "delivery"
            )
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
