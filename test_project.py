import unittest
from detector import train,classify
class TestDetector(unittest.TestCase):
    def test_score(self):
        r=classify(train(),'Aviso de seguridad de su cuenta')
        self.assertIn(r['label'],['phishing','legitimate']);self.assertTrue(0<=r['phishing_score']<=1)
    def test_empty(self): self.assertEqual(classify(train(),'')['matched_features'],0)
    def test_metrics(self):
        m=train()['metrics'];self.assertEqual(sum(map(sum,m['matrix'])),m['test'])

    def test_case_insensitive(self):
        m=train()
        self.assertEqual(classify(m,"Aviso de seguridad"),classify(m,"AVISO DE SEGURIDAD"))

    def test_unknown_features(self):
        m=train()
        r=classify(m,"zzqxvvunknownfeature")
        self.assertEqual(r["matched_features"],0)
        self.assertEqual(r,classify(m,""))

    def test_model_dimensions(self):
        m=train()
        self.assertEqual(len(m["idf"]),len(m["weights"]))
        self.assertEqual(set(m["vocabulary"].values()),set(range(len(m["idf"]))))

    def test_report_consistency(self):
        m=train()["metrics"]
        (tn,fp),(fn,tp)=m["matrix"]
        report=m["report"]
        self.assertAlmostEqual(report["accuracy"],(tn+tp)/(tn+fp+fn+tp))
        self.assertAlmostEqual(report["1"]["precision"],tp/(tp+fp))
        self.assertAlmostEqual(report["1"]["recall"],tp/(tp+fn))
        self.assertAlmostEqual(report["1"]["f1-score"],2*tp/(2*tp+fp+fn))

    def test_long_message(self):
        r=classify(train(),"Verifique su cuenta "*1000)
        self.assertTrue(0<=r["phishing_score"]<=1)
