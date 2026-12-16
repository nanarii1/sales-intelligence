import csv
from pathlib import Path
import tempfile
import unittest
from pipeline import summarize,build
ROOT=Path(__file__).parents[1]
class PipelineTests(unittest.TestCase):
    def test_fixture(self):
        report=summarize(ROOT/"data/opportunities.csv")
        self.assertEqual(report["accepted"],240)
        self.assertEqual(report["rejected"],0)
        self.assertEqual(sum(r["deals"] for r in report["rows"]),240)
    def test_aggregation_and_rejection(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"test.csv"
            with p.open("w",newline="") as f:
                w=csv.writer(f);w.writerow(["id","date","channel","product","stage","value_cents"])
                w.writerows([["1","2026-01-01","Inbound","Cloud","Won",100],["2","2026-01-02","Inbound","Cloud","Won",200],["2","2026-01-02","Inbound","Cloud","Won",200],["3","invalid","Inbound","Cloud","Won",50]])
            r=summarize(p)
            self.assertEqual(r["accepted"],2);self.assertEqual(r["rejected"],2)
            self.assertEqual(r["rows"][0]["value_cents"],300)
    def test_portable_dashboard(self):
        with tempfile.TemporaryDirectory() as d:
            build(ROOT/"data/opportunities.csv",d)
            html=(Path(d)/"index.html").read_text()
            self.assertIn("Pipeline overview",html)
            self.assertNotIn("__REPORT_JSON__",html)
            self.assertTrue((Path(d)/"report.json").exists())
if __name__=="__main__":unittest.main()
