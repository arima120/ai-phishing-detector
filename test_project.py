import unittest
from detector import train,classify
class TestDetector(unittest.TestCase):
    def test_score(self):
        r=classify(train(),'Aviso de seguridad de su cuenta')
        self.assertIn(r['label'],['phishing','legitimate']);self.assertTrue(0<=r['phishing_score']<=1)
    def test_empty(self): self.assertEqual(classify(train(),'')['matched_features'],0)
    def test_metrics(self):
        m=train()['metrics'];self.assertEqual(sum(map(sum,m['matrix'])),m['test'])
