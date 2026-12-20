"""Generate Python reference score values for independent verification by R."""
from pathlib import Path
import csv
from model import load_data,score,VIBES
root=Path(__file__).parent
(root/"results").mkdir(exist_ok=True)
with (root/"results/score_reference.csv").open("w",newline="",encoding="utf-8") as f:
    w=csv.writer(f);w.writerow(["id","quiet_score","quiet_coverage"])
    for r in load_data():
        w.writerow([r["id"],*score(r,VIBES["安靜專心"])])
