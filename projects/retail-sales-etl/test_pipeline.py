import unittest, tempfile
from pathlib import Path
from pipeline import run, ROOT
class PipelineTest(unittest.TestCase):
    def test_sample_and_repeat(self):
        with tempfile.TemporaryDirectory() as d:
            for _ in range(2):
                clean, rejected, report=run(ROOT/"sales.csv",Path(d))
                self.assertEqual((len(clean),len(rejected)),(8,4))
                self.assertEqual(sum(x[3] for x in report),950000)
                self.assertTrue((Path(d)/"sales.sqlite").exists())
if __name__=="__main__": unittest.main()
