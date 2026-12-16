import unittest
import pandas as pd
from train_model import load_dataset
from eml_inspector import inspect_email


class DatasetValidationTests(unittest.TestCase):
    def frame(self):
        return pd.DataFrame({
            "subject": [f"subject {i}" for i in range(12)],
            "body": [f"body {i}" for i in range(12)],
            "Label": [0] * 6 + [1] * 6
        })

    def test_valid_dataset(self):
        self.assertEqual(len(load_dataset(self.frame())), 12)

    def test_missing_columns(self):
        with self.assertRaisesRegex(ValueError, "missing required columns"):
            load_dataset(pd.DataFrame({"subject": ["a"], "Label": [0]}))

    def test_invalid_labels(self):
        df = self.frame()
        df.loc[0, "Label"] = 2
        with self.assertRaisesRegex(ValueError, "only the two classes"):
            load_dataset(df)

    def test_missing_label(self):
        df = self.frame()
        df.loc[0, "Label"] = None
        with self.assertRaisesRegex(ValueError, "without missing"):
            load_dataset(df)

    def test_too_few_examples(self):
        df = pd.concat([self.frame().iloc[:4], self.frame().iloc[6:10]], ignore_index=True)
        with self.assertRaisesRegex(ValueError, "At least five"):
            load_dataset(df)

    def test_empty_text_removed(self):
        df = self.frame()
        df.loc[0, ["subject", "body"]] = ["", ""]
        self.assertEqual(len(load_dataset(df)), 11)


class EmailInspectionTests(unittest.TestCase):
    def test_extracts_headers_body_and_url(self):
        raw = b"From: Security <alerts@example.com>\nSubject: Verify account\nContent-Type: text/plain; charset=utf-8\n\nVisit https://example.test/login"
        result = inspect_email(raw)
        self.assertEqual(result["subject"], "Verify account")
        self.assertEqual(result["urls"][0]["host"], "example.test")
        self.assertFalse(result["sender_reply_mismatch"])

    def test_detects_reply_to_mismatch(self):
        raw = b"From: Security <alerts@example.com>\nReply-To: attacker@other.test\nContent-Type: text/plain\n\nMessage"
        self.assertTrue(inspect_email(raw)["sender_reply_mismatch"])

    def test_attachment_metadata_only(self):
        raw = (b"From: sender@example.com\nMIME-Version: 1.0\nContent-Type: multipart/mixed; boundary=x\n\n"
               b"--x\nContent-Type: text/plain\n\nHello\n"
               b"--x\nContent-Type: application/octet-stream\nContent-Disposition: attachment; filename=sample.bin\n\nabc\n--x--")
        result = inspect_email(raw)
        self.assertEqual(result["attachments"][0]["filename"], "sample.bin")
        self.assertEqual(result["attachments"][0]["type"], "application/octet-stream")

    def test_rejects_oversized_file(self):
        with self.assertRaisesRegex(ValueError, "2 MB"):
            inspect_email(b"x" * 2_000_001)

    def test_rejects_non_bytes(self):
        with self.assertRaises(TypeError):
            inspect_email("not bytes")


if __name__ == "__main__":
    unittest.main()
