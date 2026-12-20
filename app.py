import csv
import io
from urllib.parse import quote
from datetime import time
import pandas as pd
import streamlit as st
from model import load_data,rank,FEATURES,VIBES,AREAS,DAYS

st.set_page_config(page_title="StudySpot Finder｜台北讀書地圖",page_icon="📚",layout="wide")
st.markdown("""<style>
.block-container{max-width:1160px;padding-top:2.2rem}
h1,h2,h3{letter-spacing:-.02em}
[data-testid="stMetric"]{border:1px solid #DDE4D8;border-radius:16px;padding:12px 16px}
[data-testid="stSidebar"]{border-right:1px solid #DFE4DC}
</style>""",unsafe_allow_html=True)
try:
    data=load_data()
except Exception as e:
    st.error(f"資料讀取失敗：{e}")
    st.stop()
st.title("📚 今天，想在哪裡讀書？")
st.caption("StudySpot Finder · 台北市｜用預算、氛圍及實際需求找到適合自己的空間")
st.info("50 筆真實地點的來源整理（非即時資料）。價格是可查到的飲品／入場參考價，並非保證最低價；未知資料不冒充已確認。")

with st.sidebar:
    st.header("你的讀書需求")
    budget=st.slider("每人預算上限（NT$）",0,500,250,10)
    area=st.selectbox("行政區",["不限",*AREAS])
    options=sorted({r["type"] for r in data})
    types=st.multiselect("地點類型",options,default=options)
    day_name=st.selectbox("預計前往的星期",["星期一","星期二","星期三","星期四","星期五","星期六","星期日"],index=2)
    day=["星期一","星期二","星期三","星期四","星期五","星期六","星期日"].index(day_name)
    st.caption("週六、日套用假日規則；國定假日與臨時店休請另查。")
    check_time=st.checkbox("依到訪時段與停留時間篩選")
    start=st.time_input("預計抵達時間",time(14,0), disabled=not check_time)
    duration=st.slider("預計停留分鐘",30,360,120,30,disabled=not check_time)
    unlimited=st.checkbox("只要明確不限時的店")
    st.caption("圖書館依館規，並非商家不限時方案。")
    wifi=st.checkbox("需要 Wi-Fi")
    outlet=st.checkbox("需要插座")
    pet=st.selectbox("想被貓貓狗狗陪伴嗎？",["不限","店貓","店狗","貓或狗皆可","貓和狗都要"])
    st.caption("店貓／店狗指曾有公開記錄的常駐動物，不等於可帶寵物或保證遇見。")
    vibe=st.radio("期待的氛圍",list(VIBES),index=1)
    custom=st.checkbox("自己設定氛圍重要程度")
    weights=VIBES[vibe]
    if custom:
        weights=tuple(st.slider(label,0,5,weights[i],key="w"+str(i)) for i,label in enumerate(["安靜","明亮","舒適氛圍","討論友善"]))
    show_pending=st.checkbox("顯示仍需確認的地點",value=True)

required=tuple(k for k,v in [("wifi",wifi),("outlet",outlet)] if v)
good,pending=rank(data,budget,day,area,types,required,pet,unlimited,check_time,start.hour*60+start.minute,duration,weights,vibe)
a,b,c=st.columns(3)
a.metric("資料庫地點",len(data))
b.metric("依已知欄位符合",len(good))
c.metric("仍有條件待確認",len(pending))
st.caption("「依已知欄位符合」是按歷史來源篩選的結果，不代表即時有位、營業或實際消費保證。")
st.subheader("為你找到的讀書空間")
if not good:
    st.warning("目前沒有確認符合全部設定的地點，可提高預算或放寬限制。")
labels={"quiet":"安靜","bright":"明亮","cozy":"舒適氛圍","discussion":"討論友善"}
def display_limit(l):
    return l+" 分鐘" if l.isdigit() else l

def render(items,prefix):
    if not items: return
    how_many=st.selectbox("顯示筆數",list(dict.fromkeys([min(10,len(items)),min(20,len(items)),len(items)])),key=prefix)
    for i in range(0,how_many,2):
        cols=st.columns(2)
        for col,r in zip(cols,items[i:i+2 if i+2<=how_many else how_many]):
            with col:
                with st.container(border=True):
                    st.subheader(r["name"])
                    st.caption(r["area"]+" · "+r["type"]+" · "+r["address"])
                    cost="價格待確認" if r["cost_ref"] is None else ("免費閱覽" if r["cost_ref"]==0 else f"參考 NT$ {r['cost_ref']}")
                    st.write(f"**{cost}**　｜　{display_limit(r['selected_limit'])}")
                    st.write(f"Wi-Fi：{r['wifi']}　插座：{r['outlet']}　🐱：{r['cat']}　🐶：{r['dog']}")
                    when=r[DAYS[day]]
                    st.write(f"常態時段（當日開門）：{when if when else '未知'}")
                    if r["score"] is not None:
                        st.progress(int(round(r["score"])),text=f"氛圍符合證據分 {r['score']:.0f}/100 · 資料覆蓋 {r['coverage']:.0f}%")
                    if r["issues"]: st.warning(r["issues"])
                    st.link_button("🗺️ 查看地圖", "https://www.google.com/maps/search/?api=1&query="+quote(r["name"]+" "+r["address"]))
                    with st.expander("規則、評分依據與資料來源"):
                        for label,key in [("價格依據","cost_note"),("限時","limit_note"),("時間提示","hours_note"),("氛圍證據","vibe_note")]:
                            st.write(f"**{label}**：{r[key]}")
                        st.write("氛圍編碼："+ "、".join(labels[k]+"："+{"1":"有正向證據","0":"未符合此偏好","":"未知"}[r[k]] for k in FEATURES))
                        st.caption(r["source_kind"]+"｜查閱日期 "+r["checked_date"])
                        for j,link in enumerate(r["source_urls"].split(" | "),1):
                            st.markdown(f"[來源 {j}]({link})")
render(good,"good")
if show_pending:
    st.subheader("待確認的候選地點")
    st.caption("至少一個必要條件資訊不足；不要視為已符合。")
    if not pending: st.write("沒有待確認候選。")
    render(pending,"pending")
with st.expander("📊 查看資料與分析方法",expanded=False):
    frame=pd.DataFrame(data)
    st.write("行政區地點數（本專題樣本，非全市所有店家）")
    st.bar_chart(frame.groupby("area").size())
    st.write("地點類型分布")
    st.bar_chart(frame.groupby("type").size())
    st.write("本專案先進行硬性篩選，再將有正向資料支持的氛圍條件，以使用者指定的權重加總。未知條件不算符合，另列資料覆蓋率。分數越高代表本資料支持越多，不是客觀品質或統計機率。")
    st.write("所有權重為零時不產生分數，依參考價格排序。")
    st.dataframe(frame[["name","area","type","cost_weekday","cost_weekend","wifi","outlet","cat","dog"]],hide_index=True)
    st.download_button("下載完整來源資料 CSV",frame.to_csv(index=False).encode("utf-8-sig"),"study_spots.csv","text/csv")
st.caption("資料查閱：2026-12-20。來源記載時點不一；價格、店規、動物與空位均可能變動。")
