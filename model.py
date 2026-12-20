"""StudySpot Finder: validation, filters, evidence-weighted ranking. Standard library only."""
from __future__ import annotations
import csv
import re
from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "study_spots.csv"
DAYS = ("mon","tue","wed","thu","fri","sat","sun")
FEATURES = ("quiet","bright","cozy","discussion")
AREAS = ("松山區","信義區","大安區","中山區","中正區","大同區","萬華區","文山區","南港區","內湖區","士林區","北投區")
VIBES = {
    "不限氛圍": (0,0,0,0),
    "安靜專心": (5,2,2,0),
    "明亮舒適": (1,5,4,0),
    "咖啡廳氣氛": (2,1,5,0),
    "多人討論": (0,1,2,5),
}
REQUIRED = set("id name area type address cost_weekday cost_weekend cost_note wifi outlet cat dog limit_weekday limit_weekend limit_note mon tue wed thu fri sat sun hours_note quiet bright cozy discussion vibe_note source_kind source_urls checked_date".split())

def minutes(s):
    h,m=map(int,s.split(":"))
    if not (0 <= h <24 and 0<=m<60):
        raise ValueError("Invalid time: "+s)
    return 60*h+m

def period(s):
    """None=unknown; empty tuple=closed; otherwise minutes from service-day midnight."""
    if not s or s=="未知": return None
    if s=="休": return ()
    if not re.fullmatch(r"\d{2}:\d{2}-\d{2}:\d{2}",s): raise ValueError("Invalid hours: "+s)
    a,b=map(minutes,s.split("-"))
    if b==a: raise ValueError("Ambiguous hours: "+s)
    if b<a: b+=1440
    return (a,b)

def load_data(path=DATA):
    with open(path,encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        if not REQUIRED.issubset(reader.fieldnames or []): raise ValueError("CSV 欄位缺失: "+str(REQUIRED-set(reader.fieldnames or [])))
        rows=list(reader)
    if not rows: raise ValueError("沒有資料")
    for unique in ("id","name","address"):
        if len({r[unique] for r in rows})!=len(rows): raise ValueError(unique+" 有重複")
    for r in rows:
        if r["area"] not in AREAS: raise ValueError("不在臺北市行政區範圍")
        for k in ("id","name","address","cost_note","hours_note","limit_note","vibe_note","source_kind","source_urls","checked_date"):
            if not r[k].strip(): raise ValueError(r["name"]+": 缺少 "+k)
        date.fromisoformat(r["checked_date"])
        if not all(u.strip().startswith("https://") for u in r["source_urls"].split(" | ")): raise ValueError("來源應為 https 網址")
        for k in ("cost_weekday","cost_weekend"):
            if r[k] and (not r[k].isdigit() or int(r[k])<0): raise ValueError("價格應非負整數或空字串")
        for k in ("wifi","outlet","cat","dog"):
            if r[k] not in ("是","否","未知"): raise ValueError("設備或動物狀態錯誤")
        for k in FEATURES:
            if r[k] not in ("0","1",""): raise ValueError("氛圍需為 0、1 或空字串")
        for k in ("limit_weekday","limit_weekend"):
            if r[k] not in ("不限時","有限時","依館規","未知") and (not r[k].isdigit() or int(r[k])<=0): raise ValueError("限時格式錯誤")
        for k in DAYS: period(r[k])
    return rows

def day_key(day):
    return "weekend" if day >= 5 else "weekday"

def hours_match(r,day,start,duration):
    """True/False/None; normal opening hours, not live or holiday verification."""
    curr=period(r[DAYS[day]])
    prev=period(r[DAYS[(day-1)%7]])
    end=start+duration
    # Use current day's normal hours or previous day's overnight opening.
    if curr and curr[0]<=start and end<=curr[1]:
        return True
    if prev and prev[1]>1440 and end<=prev[1]-1440:
        return True
    if curr is None or (prev is None and start<6*60): return None
    return False

def score(row,weights):
    total=sum(weights)
    if total==0: return None,None
    points=sum(w for k,w in zip(FEATURES,weights) if row[k]=="1")
    observed=sum(w for k,w in zip(FEATURES,weights) if row[k]!="")
    return 100*points/total,100*observed/total

def rank(rows,budget=250,day=0,area="不限",types=None,required=(),pet="不限",
         unlimited=False,check_time=False,start=14*60,duration=120,
         weights=VIBES["安靜專心"],vibe="不限氛圍"):
    """Return confirmed and uncertain matches, without converting unknowns to false."""
    confirmed=[]; pending=[]
    key=day_key(day)
    if budget<0 or duration<=0 or not 0<=day<7 or len(weights)!=4 or any(w<0 for w in weights): raise ValueError("Invalid preferences")
    for r in rows:
        if area!="不限" and r["area"]!=area: continue
        if types is not None and r["type"] not in types: continue
        if vibe=="咖啡廳氣氛" and r["type"]=="公共圖書館": continue
        cost=r["cost_"+key]
        missing=[]; fail=False
        if cost=="":
            missing.append("預算參考價未確認")
        elif int(cost)>budget: continue
        for k in required:
            if r[k]=="否": fail=True
            elif r[k]=="未知": missing.append(("Wi-Fi" if k=="wifi" else "插座")+"未確認")
        if fail: continue
        petkeys={"店貓":["cat"],"店狗":["dog"],"貓或狗皆可":["cat","dog"],"貓和狗都要":["cat","dog"]}.get(pet,[])
        if petkeys:
            vals=[r[k] for k in petkeys]
            if pet=="貓或狗皆可":
                if "是" not in vals:
                    if all(v=="否" for v in vals): continue
                    missing.append("是否有店貓或店狗未確認")
            else:
                if "否" in vals: continue
                if "未知" in vals: missing.append("指定店內動物未確認")
        limit=r["limit_"+key]
        if unlimited and limit!="不限時":
            if limit=="未知": missing.append("不限時政策未確認")
            else: continue
        if check_time:
            available=hours_match(r,day,start,duration)
            if available is False: continue
            if available is None: missing.append("營業時間未確認")
            # After-midnight entries may be from previous service day; require check
            # when the two days have different price or time-limit policies.
            prev=period(r[DAYS[(day-1)%7]])
            if prev and prev[1]>1440 and start<prev[1]-1440 and day_key((day-1)%7)!=key:
                if (r["cost_"+day_key((day-1)%7)]!=cost or r["limit_"+day_key((day-1)%7)]!=limit):
                    missing.append("跨日價格及限時規則需確認")
            if limit.isdigit() and int(limit)<duration: continue
            if limit in ("有限時","未知","依館規"): missing.append("指定停留長度需確認店家或館方規則")
        if check_time and r["name"].startswith("CBC SPACE") and start>=18*60: continue
        s,c=score(r,weights)
        item=dict(r,score=s,coverage=c,cost_ref=int(cost) if cost else None,
                  selected_limit=limit,issues="；".join(missing))
        (pending if missing else confirmed).append(item)
    def order(r):
        return (-(r["score"] if r["score"] is not None else 0),
                -(r["coverage"] if r["coverage"] is not None else 0),
                r["cost_ref"] if r["cost_ref"] is not None else float("inf"),r["id"])
    return sorted(confirmed,key=order), sorted(pending,key=order)

if __name__=="__main__":
    d=load_data()
    print(f"資料檢查通過：{len(d)} 筆，{len(set(r['area'] for r in d))} 區")
