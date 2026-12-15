import unittest
from streamlit.testing.v1 import AppTest

class DashboardTests(unittest.TestCase):
    def test_prediction(self):
        app=AppTest.from_file("app.py",default_timeout=30).run()
        app.button[0].click().run()
        self.assertEqual(len(app.exception),0)
        self.assertIn("Prediction",[m.label for m in app.metric])

    def test_empty_message(self):
        app=AppTest.from_file("app.py",default_timeout=30).run()
        app.text_input[0].set_value("")
        app.text_area[0].set_value("")
        app.button[0].click().run()
        self.assertEqual(len(app.exception),0)
        self.assertEqual(app.error[0].value,"Enter a message.")
