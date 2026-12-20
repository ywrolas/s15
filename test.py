import unittest
import csv
from tempfile import TemporaryDirectory
from pathlib import Path
from model import *

class StudySpotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=load_data()
        cls.byname={r["name"]:r for r in cls.rows}
    def test_real_dataset(self):
        self.assertEqual(len(self.rows),50)
        self.assertEqual(set(r["area"] for r in self.rows),set(AREAS))
        self.assertEqual(sum(r["type"]=="公共圖書館" for r in self.rows),30)
    def test_free_budget(self):
        g,p=rank(self.rows,budget=0)
        self.assertEqual(len(g),30)
        self.assertTrue(all(r["cost_ref"]==0 for r in g))
        self.assertTrue(all(r["cost_ref"] is None for r in p))
    def test_cats(self):
        g,p=rank(self.rows,budget=500,pet="店貓")
        self.assertTrue(g)
        self.assertTrue(all(r["cat"]=="是" for r in g))
        self.assertTrue(all(r["cat"]=="未知" or r["cost_ref"] is None for r in p))
    def test_both_animals(self):
        g,_=rank(self.rows,budget=500,pet="貓和狗都要")
        self.assertEqual([r["name"] for r in g],["雪咖啡 Yuki Coffee"])
    def test_unknown_price(self):
        g,p=rank([self.byname["極簡咖啡館"]],budget=500)
        self.assertEqual(g,[])
        self.assertIn("預算",p[0]["issues"])
    def test_unlimited(self):
        g,_=rank(self.rows,budget=500,day=2,unlimited=True)
        self.assertTrue(g)
        self.assertTrue(all(r["selected_limit"]=="不限時" for r in g))
    def test_weekend_budget(self):
        r=[self.byname["CE’ & LIB-RARY 天母店"]]
        self.assertEqual(len(rank(r,budget=200,day=2)[0]),1)
        self.assertEqual(len(rank(r,budget=200,day=5)[0]),0)
    def test_region(self):
        g,p=rank(self.rows,budget=500,area="文山區")
        self.assertTrue(g)
        self.assertTrue(all(r["area"]=="文山區" for r in g+p))
    def test_overnight(self):
        r=self.byname["Sugar Man Cafe"]
        self.assertTrue(hours_match(r,0,60,120))
        self.assertFalse(hours_match(r,0,180,120))
    def test_closed_and_duration(self):
        r=self.byname["雪咖啡 Yuki Coffee"]
        self.assertFalse(hours_match(r,0,900,120))
        g,p=rank([r],budget=500,day=5,check_time=True,start=900,duration=180)
        self.assertEqual((g,p),([],[]))
    def test_score(self):
        r=self.byname["浮光書店"]
        self.assertEqual(score(r,(5,2,2,0)),(100.,100.))
        self.assertEqual(score(r,(0,0,0,0)),(None,None))
        library=self.byname["北市圖・總館"]
        self.assertEqual(score(library,(1,1,1,1)),(25.,50.))
    def test_invalid_data(self):
        rows=[dict(self.rows[0],cost_weekday="-1")]
        with TemporaryDirectory() as t:
            p=Path(t)/"bad.csv"
            with p.open("w",encoding="utf-8-sig",newline="") as f:
                w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
            with self.assertRaises(ValueError): load_data(p)

if __name__=="__main__":
    unittest.main(verbosity=2)
