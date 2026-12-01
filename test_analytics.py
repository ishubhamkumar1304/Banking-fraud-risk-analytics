import unittest
import pandas as pd
from tempfile import TemporaryDirectory
from pathlib import Path
from analytics import generate_data, analyze, publish

class AnalyticsTests(unittest.TestCase):
    def test_reproducible_fixture(self):
        data = generate_data()
        data = pd.concat([data, data.iloc[[0]]], ignore_index=True)
        metrics, tables = analyze(data)
        self.assertEqual(metrics["valid_rows"], 1200)
        self.assertEqual(metrics["rejected_rows"], 1)
        self.assertEqual(metrics["train_rows"] + metrics["test_rows"], 1200)
        self.assertEqual(sum(metrics[key] for key in ["tn","fp","fn","tp"]), 360)
        self.assertEqual(tables["monthly_summary"].transactions.sum(), 1200)
        self.assertEqual(tables["channel_summary"].transactions.sum(), 1200)
        with TemporaryDirectory() as path:
            root = Path(path)
            publish(metrics, tables, root/"outputs", root/"docs")
            self.assertTrue((root/"outputs/banking_analytics.xlsx").exists())
            self.assertTrue((root/"docs/data.js").exists())

if __name__ == "__main__":
    unittest.main()
