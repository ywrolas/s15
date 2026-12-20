import unittest
import pandas as pd
from app import recommend

class RecommendationTests(unittest.TestCase):
    def setUp(self):
        self.df = pd.DataFrame([
            {"name":"安靜點","area":"A","type":"自習空間","price_min":0,"price_max":50,
             "quiet":5,"lighting":3,"comfort":3,"wifi":1,"outlet":1,"discussion":1},
            {"name":"討論點","area":"A","type":"共享空間","price_min":100,"price_max":200,
             "quiet":2,"lighting":3,"comfort":4,"wifi":1,"outlet":1,"discussion":5},
        ])
        self.weights = {"quiet":5,"lighting":3,"comfort":3,"discussion":2}

    def test_budget_filter(self):
        out = recommend(self.df, 50, "安靜專心", False, False, "不限", self.weights)
        self.assertEqual(out["name"].tolist(), ["安靜點"])

    def test_wifi_filter(self):
        out = recommend(self.df, 200, "沒有特別偏好", True, False, "不限", self.weights)
        self.assertEqual(len(out), 2)

    def test_empty_result(self):
        out = recommend(self.df, 10, "安靜專心", False, False, "不存在區域", self.weights)
        self.assertTrue(out.empty)

if __name__ == "__main__":
    unittest.main()
