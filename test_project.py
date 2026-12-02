import unittest
import run
class Tests(unittest.TestCase):
    def setUp(self):self.data=run.read(run.ROOT/'data.csv')
    def test_coverage_and_correlation(self):
        m=run.evaluate(self.data)
        self.assertEqual(dict(matched=296,pearson=-.488,spearman=-.442),m['epc_median_all'])
        self.assertEqual(dict(matched=296,pearson=-.407,spearman=-.332),m['epc_median_existing_houses'])
    def test_tied_ranks(self):self.assertEqual([1.5,3,1.5],run.ranks([10,12,10]))
    def test_anchor(self):
        island=next(r for r in self.data if r['code']=='E06000053')
        self.assertEqual(('175','1010','49'),(island['fuel_poor_households'],island['households'],island['epc_median_all']))
