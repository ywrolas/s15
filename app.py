import pandas as pd
import streamlit as st
import plotly.express as px
from pathlib import Path

BASE = Path(__file__).parent
DATA_FILE = BASE / "data" / "study_spots.csv"

st.set_page_config(page_title="StudySpot Finder", page_icon="📚", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_FILE)
    required = {"name", "area", "price_min", "price_max", "quiet", "lighting",
                "comfort", "wifi", "outlet", "discussion", "type"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"資料缺少欄位：{', '.join(sorted(missing))}")
    if df["name"].duplicated().any():
        raise ValueError("地點名稱有重複，請先檢查資料。")
    if (df[["price_min", "price_max"]] < 0).any().any():
        raise ValueError("價格不能是負數。")
    if (df["price_min"] > df["price_max"]).any():
        raise ValueError("最低價格不可高於最高價格。")
    for col in ["quiet", "lighting", "comfort", "wifi", "outlet", "discussion"]:
        if not df[col].between(0, 5).all():
            raise ValueError(f"{col} 欄位必須介於 0 到 5。")
    return df

def recommend(df, budget, vibe, need_wifi, need_outlet, area, weights):
    result = df.copy()
    # 價格篩選：以地點的最低消費估算是否符合預算
    result = result[result["price_min"] <= budget]
    if area != "不限":
        result = result[result["area"] == area]
    if need_wifi:
        result = result[result["wifi"] == 1]
    if need_outlet:
        result = result[result["outlet"] == 1]
    if vibe == "安靜專心":
        target = {"quiet": 5, "lighting": 3, "comfort": 3, "discussion": 1}
    elif vibe == "適合討論":
        target = {"quiet": 2, "lighting": 3, "comfort": 4, "discussion": 5}
    elif vibe == "明亮舒適":
        target = {"quiet": 3, "lighting": 5, "comfort": 5, "discussion": 2}
    else:
        target = {"quiet": 3, "lighting": 3, "comfort": 3, "discussion": 3}

    # 將偏好轉成 0-1 的接近程度，再依使用者權重加總
    for col, target_score in target.items():
        result[f"{col}_match"] = 1 - (result[col] - target_score).abs() / 5

    total = sum(weights.values())
    if total == 0:
        weights = {k: 1 for k in weights}
        total = len(weights)
    result["match_score"] = sum(
        result[f"{col}_match"] * weight for col, weight in weights.items()
    ) / total * 100
    return result.sort_values("match_score", ascending=False)

st.title("📚 StudySpot Finder")
st.subheader("依照預算與讀書氛圍，找到適合自己的讀書地點")
st.warning("目前內附的是「合成示範資料」，地點與分數並非真實店家調查結果。正式交件前請替換成查證過的資料並補上來源。")

try:
    data = load_data()
except Exception as exc:
    st.error(f"資料讀取失敗：{exc}")
    st.stop()

with st.sidebar:
    st.header("設定你的讀書需求")
    budget = st.slider("每次預算上限（元）", 0, 500, 150, 10)
    vibe = st.selectbox("今天想要的氛圍", ["安靜專心", "適合討論", "明亮舒適", "沒有特別偏好"])
    areas = ["不限"] + sorted(data["area"].dropna().unique().tolist())
    area = st.selectbox("區域", areas)
    need_wifi = st.checkbox("需要 Wi-Fi")
    need_outlet = st.checkbox("需要插座")
    st.divider()
    st.caption("調整各項條件的重要程度")
    weights = {
        "quiet": st.slider("安靜程度", 0, 5, 5),
        "lighting": st.slider("採光", 0, 5, 3),
        "comfort": st.slider("舒適程度", 0, 5, 3),
        "discussion": st.slider("討論友善度", 0, 5, 2),
    }

result = recommend(data, budget, vibe, need_wifi, need_outlet, area, weights)

left, right = st.columns([1.3, 1])
with left:
    st.markdown("### 推薦結果")
    if result.empty:
        st.info("目前沒有符合條件的地點。可以提高預算或放寬設備需求。")
    else:
        show_cols = ["name", "area", "type", "price_min", "price_max", "match_score"]
        display = result[show_cols].rename(columns={
            "name": "地點", "area": "區域", "type": "類型",
            "price_min": "最低消費", "price_max": "最高消費", "match_score": "適合度（分）"
        })
        display["適合度（分）"] = display["適合度（分）"].round(1)
        st.dataframe(display, use_container_width=True, hide_index=True)
        best = result.iloc[0]
        st.success(f"目前最推薦：{best['name']}（適合度 {best['match_score']:.1f} 分）")
with right:
    st.markdown("### 條件概況")
    st.metric("資料中的地點數", len(data))
    st.metric("符合篩選條件", len(result))
    st.metric("平均推薦分數", f"{result['match_score'].mean():.1f}" if not result.empty else "—")

if not result.empty:
    st.markdown("### 推薦分數比較")
    chart = px.bar(result, x="name", y="match_score", color="match_score",
                   labels={"name": "地點", "match_score": "適合度分數"},
                   title="不同地點的個人化適合度")
    st.plotly_chart(chart, use_container_width=True)

st.markdown("---")
st.markdown("### 方法說明")
st.write(
    "系統先依預算、區域與設備需求篩選，再依安靜、採光、舒適及討論友善程度計算偏好符合度。"
    "使用者可調整權重；分數是本專題定義的相對排序指標，不代表客觀品質，也不是統計推論。"
)
st.caption("正式版應在此補上資料蒐集日期、資料來源、評分方式與限制。")
