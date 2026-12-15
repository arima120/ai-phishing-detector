import unittest
from detector import train, classify

class TestDetector(unittest.TestCase):
    def test_score_range(self):
        result = classify(train(), "team meeting tomorrow")
        self.assertIn(result["label"], ["phishing", "legitimate"])
        self.assertTrue(0 <= result["phishing_score"] <= 1)

    def test_training_examples(self):
        model = train()
        self.assertEqual(classify(model, "urgent verify your account password now")["label"], "phishing")
