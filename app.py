"""
學生學習成效 Dashboard
Student Performance & Placement Analysis
淡江大學企管系 — 期末專案

執行方式：
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# ─────────────────────────────────────────
# 頁面設定
# ─────────────────────────────────────────
st.set_page_config(
    page_title="學生學習成效 Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────
# 自訂樣式
# ─────────────────────────────────────────
st.markdown("""
<style>
    /* 主背景 */
    .stApp { background-color: #0F172A; }
    .main .block-container { padding: 1.5rem 2rem; max-width: 1400px; }

    /* Sidebar */
    [data-testid="stSidebar"] { background-color: #1E293B; border-right: 1px solid #334155; }
    [data-testid="stSidebar"] .stMarkdown h2 { color: #0D9488; font-size: 14px; }

    /* KPI Cards */
    .kpi-card {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 16px 20px;
        text-align: center;
        position: relative;
        overflow: hidden;
    }
    .kpi-title { font-size: 11px; color: #64748B; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 6px; }
    .kpi-value { font-size: 32px; font-weight: 800; color: #F1F5F9; line-height: 1; }
    .kpi-sub   { font-size: 11px; color: #475569; margin-top: 5px; }

    /* Prediction box */
    .pred-box {
        background: linear-gradient(135deg, #0D374F, #0A2540);
        border: 1px solid #0D9488;
        border-radius: 12px;
        padding: 18px 24px;
        margin-bottom: 16px;
    }

    /* Warning box */
    .warn-box {
        background: rgba(245,158,11,0.1);
        border: 1px solid #F59E0B;
        border-radius: 8px;
        padding: 10px 16px;
        color: #F59E0B;
        font-size: 13px;
        margin-top: 8px;
    }

    /* Section header */
    .section-header {
        font-size: 13px; font-weight: 700; color: #F1F5F9;
        border-left: 3px solid #0D9488;
        padding-left: 10px; margin-bottom: 4px;
    }
    .section-sub { font-size: 11px; color: #64748B; margin-bottom: 12px; }

    /* Metric delta override */
    [data-testid="metric-container"] { background: #1E293B; border-radius: 10px; border: 1px solid #334155; padding: 12px; }
    [data-testid="stMetricLabel"]  { color: #64748B !important; font-size: 11px !important; }
    [data-testid="stMetricValue"]  { color: #F1F5F9 !important; font-size: 28px !important; font-weight: 800 !important; }
    [data-testid="stMetricDelta"]  { font-size: 12px !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# 資料載入
# ─────────────────────────────────────────
@st.cache_data
def load_data():
    # 尋找 CSV（同目錄或上一層）
    for path in [
        "student_dataset_10000_rows.csv",
        "../student_dataset_10000_rows.csv",
        os.path.join(os.path.dirname(__file__), "student_dataset_10000_rows.csv"),
        os.path.join(os.path.dirname(__file__), "..", "student_dataset_10000_rows.csv"),
    ]:
        if os.path.exists(path):
            df = pd.read_csv(path)
            df["placed"] = (df["placement_status"] == "Placed").astype(int)
            return df
    st.error("⚠️ 找不到 student_dataset_10000_rows.csv，請確認檔案位置。")
    st.stop()

df_all = load_data()

# ─────────────────────────────────────────
# SIDEBAR — 篩選控制
# ─────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎛️ 控制面板")
    st.markdown("---")

    status_filter = st.selectbox(
        "就業狀態",
        ["全部", "Placed（已就業）", "Not Placed（未就業）"],
    )

    study_max = st.slider("讀書時數上限（hr）", 1, 11, 11, 1)
    att_min   = st.slider("出席率下限（%）",   40, 100, 40, 5)
    score_min = st.slider("期末成績下限（分）", 0, 100, 0, 5)
    inet_max  = st.slider("上網時數上限（hr）", 1,  9,  9, 1)

    st.markdown("---")
    if st.button("🔄 重置所有篩選", use_container_width=True):
        st.rerun()

    st.markdown("---")
    st.markdown("## 🤖 AI 預測模擬器")
    p_study  = st.slider("讀書時數", 1, 11, 6, 1)
    p_att    = st.slider("出席率（%）", 40, 100, 70, 5)
    p_assign = st.slider("完成作業數", 0, 20, 10, 1)
    p_prev   = st.slider("上學期成績", 35, 95, 65, 5)
    p_inet   = st.slider("上網時數", 1, 9, 3, 1)
    p_sleep  = st.slider("睡眠時數", 4, 9, 7, 1)

# ─────────────────────────────────────────
# 篩選資料
# ─────────────────────────────────────────
df = df_all.copy()
if status_filter == "Placed（已就業）":
    df = df[df["placement_status"] == "Placed"]
elif status_filter == "Not Placed（未就業）":
    df = df[df["placement_status"] == "Not Placed"]

df = df[
    (df["study_hours"]    <= study_max) &
    (df["attendance"]     >= att_min)   &
    (df["exam_score"]     >= score_min) &
    (df["internet_usage"] <= inet_max)
]

n = len(df)
placed_n = df["placed"].sum()
placement_rate = placed_n / n * 100 if n > 0 else 0

# ─────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────
st.markdown("""
<div style='background:#1E293B;border-bottom:2px solid #0D9488;padding:14px 0 12px 0;margin-bottom:20px;border-radius:8px;text-align:center;'>
  <span style='font-size:22px;font-weight:800;color:#F1F5F9;'>📊 學生學習成效</span>
  <span style='font-size:22px;font-weight:800;color:#0D9488;'>  Dashboard</span>
  <div style='font-size:12px;color:#64748B;margin-top:4px;'>Student Performance &amp; Placement Analysis · 10,000 筆資料 · 淡江大學企管系</div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# AI 預測模擬器（頂部展示）
# ─────────────────────────────────────────
# Logistic-style score prediction (fitted coefficients from data analysis)
pred_score = np.clip(
    38.5 + p_study * 3.15 + (p_att - 40) * 0.18
    + p_assign * 0.82 + p_prev * 0.12
    - p_inet * 0.95 + (p_sleep - 4) * 0.6,
    0, 100
)

# Placement probability (sigmoid approximation)
placement_prob = np.clip(
    1 / (1 + np.exp(-(pred_score - 74) * 0.12)) * 100,
    1, 99
)

# Out-of-range warning check
warn_study  = p_study < 1 or p_study > 11
warn_att    = p_att < 40 or p_att > 100
warn_inet   = p_inet > 8
warn_assign = p_assign > 19
out_of_range = warn_study or warn_att or warn_inet or warn_assign

pred_color  = "#22C55E" if placement_prob >= 60 else "#EF4444"
pred_label  = "Placed ✅" if placement_prob >= 60 else "Not Placed ❌"

p1, p2, p3, p4 = st.columns(4)
with p1:
    st.markdown(f"""
    <div class='pred-box'>
      <div style='font-size:11px;color:#14B8A6;text-transform:uppercase;letter-spacing:.5px;'>預測期末成績</div>
      <div style='font-size:48px;font-weight:900;color:#fff;line-height:1.1;'>{pred_score:.1f}</div>
      <div style='font-size:12px;color:#94A3B8;'>滿分 100 分</div>
    </div>
    """, unsafe_allow_html=True)
with p2:
    st.markdown(f"""
    <div class='pred-box'>
      <div style='font-size:11px;color:#14B8A6;text-transform:uppercase;letter-spacing:.5px;'>就業安置機率</div>
      <div style='font-size:48px;font-weight:900;color:{pred_color};line-height:1.1;'>{placement_prob:.0f}%</div>
      <div style='font-size:12px;color:#94A3B8;'>{pred_label}</div>
    </div>
    """, unsafe_allow_html=True)
with p3:
    # Progress bar
    bar_color = "#22C55E" if placement_prob >= 60 else "#EF4444"
    st.markdown(f"""
    <div class='pred-box'>
      <div style='font-size:11px;color:#14B8A6;text-transform:uppercase;letter-spacing:.5px;'>置信度指標</div>
      <div style='background:#334155;border-radius:6px;height:14px;margin:14px 0 8px 0;'>
        <div style='background:{bar_color};width:{placement_prob:.0f}%;height:14px;border-radius:6px;transition:width .4s;'></div>
      </div>
      <div style='font-size:12px;color:#94A3B8;'>基於 10,000 筆歷史數據推算</div>
    </div>
    """, unsafe_allow_html=True)
with p4:
    inputs_summary = f"讀書 {p_study}hr · 出席 {p_att}% · 作業 {p_assign}件 · 上網 {p_inet}hr"
    color_warn = "#F59E0B" if out_of_range else "#22C55E"
    status_msg = "⚠️ 參數超出歷史邊界，預測風險較高！" if out_of_range else "✅ 參數在歷史範圍內，預測可信度高"
    st.markdown(f"""
    <div class='pred-box'>
      <div style='font-size:11px;color:#14B8A6;text-transform:uppercase;letter-spacing:.5px;'>輸入參數摘要</div>
      <div style='font-size:12px;color:#94A3B8;margin:10px 0;line-height:1.8;'>{inputs_summary}</div>
      <div style='font-size:12px;color:{color_warn};border:1px solid {color_warn};border-radius:6px;padding:5px 10px;'>{status_msg}</div>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────
# KPI METRICS
# ─────────────────────────────────────────
st.markdown("---")
c1, c2, c3, c4, c5, c6 = st.columns(6)

def kpi(col, icon, title, value, sub, delta=None):
    with col:
        st.metric(label=f"{icon} {title}", value=value,
                  delta=delta, delta_color="normal")
        st.caption(sub)

kpi(c1, "👥", "篩選學生數",   f"{n:,}",                   f"共 {len(df_all):,} 筆總資料")
kpi(c2, "✅", "就業安置率",   f"{placement_rate:.1f}%",    f"{placed_n:,} 位已就業",
    delta=f"{placement_rate - df_all['placed'].mean()*100:.1f}% vs 全體")
kpi(c3, "📝", "平均期末成績", f"{df['exam_score'].mean():.1f}" if n>0 else "--",
    "滿分 100 分",
    delta=f"{df['exam_score'].mean() - df_all['exam_score'].mean():.1f}" if n>0 else None)
kpi(c4, "📚", "平均讀書時數", f"{df['study_hours'].mean():.1f} hr" if n>0 else "--",
    "每天讀書時數")
kpi(c5, "🎓", "平均出席率",   f"{df['attendance'].mean():.1f}%" if n>0 else "--",
    "課堂出席率")
kpi(c6, "❌", "未就業學生",   f"{n - placed_n:,}",
    f"佔 {100-placement_rate:.1f}%")

st.markdown("---")

# ─────────────────────────────────────────
# PLOTLY THEME
# ─────────────────────────────────────────
TEAL   = "#0D9488"
GOLD   = "#F59E0B"
RED    = "#EF4444"
GREEN  = "#22C55E"
BLUE   = "#3B82F6"
PURPLE = "#A855F7"
BG     = "#1E293B"
BORDER = "#334155"

def base_layout(**kwargs):
    return dict(
        plot_bgcolor=BG, paper_bgcolor=BG,
        font=dict(color="#94A3B8", size=11, family="Segoe UI, Arial"),
        margin=dict(l=10, r=10, t=32, b=10),
        xaxis=dict(gridcolor=BORDER, linecolor=BORDER, zerolinecolor=BORDER),
        yaxis=dict(gridcolor=BORDER, linecolor=BORDER, zerolinecolor=BORDER),
        **kwargs,
    )

# ─────────────────────────────────────────
# ROW 1: Study vs Exam  |  Score Distribution
# ─────────────────────────────────────────
r1c1, r1c2 = st.columns(2)

with r1c1:
    st.markdown('<div class="section-header">讀書時數 vs 平均期末成績</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">每日讀書時數增加，成績呈明顯正相關（r = 0.563）</div>', unsafe_allow_html=True)
    if n > 0:
        grp = df.groupby("study_hours")["exam_score"].mean().reset_index()
        colors = [f"rgba(13,148,136,{0.35 + v/200})" for v in grp["exam_score"]]
        fig = go.Figure(go.Bar(
            x=grp["study_hours"].astype(str) + "hr",
            y=grp["exam_score"],
            marker_color=colors,
            marker_line_color=TEAL, marker_line_width=1,
            text=grp["exam_score"].round(1),
            textposition="outside", textfont=dict(size=10, color="#94A3B8"),
        ))
        fig.update_layout(**base_layout(title=dict(text="", x=0), height=280),
                          yaxis=dict(gridcolor=BORDER, range=[60, 102]))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("無符合條件的資料")

with r1c2:
    st.markdown('<div class="section-header">成績分佈直方圖</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">多數學生成績集中於 90-100 分區間（53.8%）</div>', unsafe_allow_html=True)
    if n > 0:
        fig = px.histogram(df, x="exam_score", nbins=30, color_discrete_sequence=[BLUE])
        fig.update_traces(marker_line_color=BG, marker_line_width=0.5)
        fig.update_layout(**base_layout(height=280),
                          xaxis_title="期末成績", yaxis_title="人數")
        st.plotly_chart(fig, use_container_width=True)

# ─────────────────────────────────────────
# ROW 2: Comparison  |  Correlation
# ─────────────────────────────────────────
r2c1, r2c2 = st.columns(2)

with r2c1:
    st.markdown('<div class="section-header">就業 vs 未就業 — 學習行為比較</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">就業學生在所有學習指標上均顯著優於未就業學生</div>', unsafe_allow_html=True)
    if n > 0:
        placed_df     = df[df["placement_status"] == "Placed"]
        notplaced_df  = df[df["placement_status"] == "Not Placed"]
        metrics = ["study_hours", "attendance", "exam_score", "previous_score", "assignments_completed"]
        labels  = ["讀書時數", "出席率", "期末成績", "上學期成績", "完成作業數"]
        p_vals  = [placed_df[m].mean()    for m in metrics]
        n_vals  = [notplaced_df[m].mean() for m in metrics] if len(notplaced_df) > 0 else [0]*5

        fig = go.Figure()
        fig.add_trace(go.Bar(name="Placed ✅",    x=labels, y=[round(v,1) for v in p_vals],
                             marker_color="rgba(13,148,136,0.75)", marker_line_color=TEAL, marker_line_width=1))
        fig.add_trace(go.Bar(name="Not Placed ❌", x=labels, y=[round(v,1) for v in n_vals],
                             marker_color="rgba(239,68,68,0.55)",  marker_line_color=RED,  marker_line_width=1))
        fig.update_layout(**base_layout(height=280, barmode="group",
                          legend=dict(orientation="h", y=1.08, bgcolor="rgba(0,0,0,0)")))
        st.plotly_chart(fig, use_container_width=True)

with r2c2:
    st.markdown('<div class="section-header">各指標與期末成績相關性</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">讀書時數相關性最高；上網時數呈負相關（-0.152）</div>', unsafe_allow_html=True)
    if n > 0:
        feat_cols  = ["study_hours","assignments_completed","previous_score","attendance","sleep_hours","internet_usage"]
        feat_names = ["讀書時數","完成作業","上學期成績","出席率","睡眠時數","上網時數"]
        corr_vals  = [df[c].corr(df["exam_score"]) for c in feat_cols]
        colors_c   = [GREEN if v >= 0 else RED for v in corr_vals]

        fig = go.Figure(go.Bar(
            y=feat_names, x=[round(v,3) for v in corr_vals],
            orientation="h",
            marker_color=[f"rgba({','.join(str(int(c[i:i+2],16)) for i in (1,3,5))},0.7)" for c in colors_c],
            marker_line_color=colors_c, marker_line_width=1,
            text=[f"{v:.3f}" for v in corr_vals], textposition="outside",
            textfont=dict(size=10, color="#94A3B8"),
        ))
        fig.update_layout(**base_layout(height=280),
                          xaxis=dict(gridcolor=BORDER, range=[-0.3, 0.7], zeroline=True, zerolinecolor="#64748B"))
        st.plotly_chart(fig, use_container_width=True)

# ─────────────────────────────────────────
# ROW 3: 3 small charts
# ─────────────────────────────────────────
r3c1, r3c2, r3c3 = st.columns(3)

with r3c1:
    st.markdown('<div class="section-header">出席率 vs 平均成績</div>', unsafe_allow_html=True)
    if n > 0:
        att_bins   = [40,50,60,70,80,90,100]
        att_labels = ["40-50","50-60","60-70","70-80","80-90","90-100"]
        df2 = df.copy()
        df2["att_bin"] = pd.cut(df2["attendance"], bins=att_bins, labels=att_labels)
        grp = df2.groupby("att_bin", observed=True)["exam_score"].mean().reset_index()
        fig = go.Figure(go.Bar(
            x=grp["att_bin"].astype(str) + "%",
            y=grp["exam_score"].round(1),
            marker_color="rgba(168,85,247,0.65)", marker_line_color=PURPLE, marker_line_width=1,
            text=grp["exam_score"].round(1), textposition="outside",
            textfont=dict(size=10, color="#94A3B8"),
        ))
        fig.update_layout(**base_layout(height=240),
                          yaxis=dict(gridcolor=BORDER, range=[78, 96]))
        st.plotly_chart(fig, use_container_width=True)

with r3c2:
    st.markdown('<div class="section-header">完成作業數 vs 平均成績</div>', unsafe_allow_html=True)
    if n > 0:
        ac_bins   = [-1, 4, 9, 14, 20]
        ac_labels = ["0-4件","5-9件","10-14件","15-20件"]
        df3 = df.copy()
        df3["ac_bin"] = pd.cut(df3["assignments_completed"], bins=ac_bins, labels=ac_labels)
        grp = df3.groupby("ac_bin", observed=True)["exam_score"].mean().reset_index()
        fig = go.Figure(go.Bar(
            x=grp["ac_bin"].astype(str),
            y=grp["exam_score"].round(1),
            marker_color="rgba(245,158,11,0.65)", marker_line_color=GOLD, marker_line_width=1,
            text=grp["exam_score"].round(1), textposition="outside",
            textfont=dict(size=10, color="#94A3B8"),
        ))
        fig.update_layout(**base_layout(height=240),
                          yaxis=dict(gridcolor=BORDER, range=[75, 100]))
        st.plotly_chart(fig, use_container_width=True)

with r3c3:
    st.markdown('<div class="section-header">讀書時數 vs 就業率</div>', unsafe_allow_html=True)
    if n > 0:
        grp = df.groupby("study_hours")["placed"].mean().mul(100).reset_index()
        fig = go.Figure(go.Scatter(
            x=grp["study_hours"].astype(str) + "hr",
            y=grp["placed"].round(1),
            mode="lines+markers",
            line=dict(color=GOLD, width=2),
            marker=dict(color=GOLD, size=7),
            fill="tozeroy",
            fillcolor="rgba(245,158,11,0.08)",
        ))
        fig.update_layout(**base_layout(height=240),
                          yaxis=dict(gridcolor=BORDER, range=[0, 105]))
        st.plotly_chart(fig, use_container_width=True)

# ─────────────────────────────────────────
# ROW 4: Scatter + Sunburst
# ─────────────────────────────────────────
r4c1, r4c2 = st.columns([3, 2])

with r4c1:
    st.markdown('<div class="section-header">讀書時數 × 出席率 × 期末成績（氣泡圖）</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">顏色 = 就業狀態，大小 = 期末成績</div>', unsafe_allow_html=True)
    if n > 30:
        sample = df.sample(min(600, n), random_state=42)
        fig = px.scatter(
            sample,
            x="study_hours", y="attendance",
            color="placement_status",
            size="exam_score", size_max=14,
            color_discrete_map={"Placed": TEAL, "Not Placed": RED},
            opacity=0.65,
            labels={"study_hours":"讀書時數（hr）","attendance":"出席率（%）"},
        )
        fig.update_layout(**base_layout(height=300,
            legend=dict(orientation="h", y=1.08, bgcolor="rgba(0,0,0,0)")))
        st.plotly_chart(fig, use_container_width=True)

with r4c2:
    st.markdown('<div class="section-header">就業安置分布</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">篩選後學生的就業比例</div>', unsafe_allow_html=True)
    if n > 0:
        vc = df["placement_status"].value_counts()
        fig = go.Figure(go.Pie(
            labels=vc.index.tolist(),
            values=vc.values.tolist(),
            hole=0.55,
            marker=dict(colors=[TEAL, RED], line=dict(color=BG, width=2)),
            textinfo="label+percent",
            textfont=dict(color="#F1F5F9", size=12),
        ))
        fig.update_layout(**base_layout(height=300,
            legend=dict(orientation="h", y=-0.1, bgcolor="rgba(0,0,0,0)")))
        st.plotly_chart(fig, use_container_width=True)

# ─────────────────────────────────────────
# DATA TABLE
# ─────────────────────────────────────────
st.markdown("---")
st.markdown('<div class="section-header">📋 學生資料明細</div>', unsafe_allow_html=True)

tl, tr = st.columns([3, 1])
with tr:
    search = st.text_input("🔍 搜尋", placeholder="輸入關鍵字...", label_visibility="collapsed")

display_df = df[[
    "study_hours","attendance","sleep_hours","internet_usage",
    "assignments_completed","previous_score","exam_score","placement_status"
]].rename(columns={
    "study_hours":           "讀書時數(hr)",
    "attendance":            "出席率(%)",
    "sleep_hours":           "睡眠時數(hr)",
    "internet_usage":        "上網時數(hr)",
    "assignments_completed": "完成作業數",
    "previous_score":        "上學期成績",
    "exam_score":            "期末成績",
    "placement_status":      "就業狀態",
})

if search:
    mask = display_df.astype(str).apply(lambda col: col.str.contains(search, case=False)).any(axis=1)
    display_df = display_df[mask]

with tl:
    st.caption(f"顯示 {min(500, len(display_df)):,} / {len(display_df):,} 筆（篩選後共 {n:,} 筆）")

st.dataframe(
    display_df.head(500),
    use_container_width=True,
    height=320,
    column_config={
        "期末成績":   st.column_config.ProgressColumn("期末成績", min_value=0, max_value=100, format="%.1f"),
        "上學期成績": st.column_config.ProgressColumn("上學期成績", min_value=0, max_value=100, format="%.1f"),
        "出席率(%)":  st.column_config.ProgressColumn("出席率(%)", min_value=0, max_value=100, format="%d%%"),
        "就業狀態":   st.column_config.TextColumn("就業狀態"),
    },
)

# ─────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:#334155;font-size:11px;'>"
    "學生學習成效 Dashboard · 資料來源：Kaggle Student Performance Dataset · "
    "10,000 筆 · 淡江大學企管系期末專案"
    "</div>",
    unsafe_allow_html=True,
)
