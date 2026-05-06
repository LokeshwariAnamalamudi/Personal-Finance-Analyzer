import streamlit as st
import pandas as pd
import plotly.express as px
import pdfplumber
import sys, os

sys.path.append(os.path.dirname(__file__))
from utils.parser import parse_bank_statement
from utils.categorizer import categorize_dataframe

st.set_page_config(page_title="Personal Finance Analyzer", page_icon="💰", layout="wide")

st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet">

<style>
html, body, [data-testid="stAppViewContainer"] {
    background-color: #080c18;
    color: #e8e0d4;
    font-family: 'DM Sans', sans-serif;
}
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stToolbar"] { display: none; }

[data-testid="stAppViewContainer"]::before {
    content: '';
    position: fixed;
    inset: 0;
    background:
        radial-gradient(ellipse 70% 55% at 15% 15%, rgba(212,160,82,0.13) 0%, transparent 60%),
        radial-gradient(ellipse 55% 50% at 85% 80%, rgba(76,175,135,0.11) 0%, transparent 55%);
    animation: bgShift 12s ease-in-out infinite alternate;
    pointer-events: none;
    z-index: 0;
}
@keyframes bgShift {
    0%   { transform: scale(1) translateX(0px) translateY(0px); }
    50%  { transform: scale(1.04) translateX(15px) translateY(-10px); }
    100% { transform: scale(0.97) translateX(-10px) translateY(12px); }
}

.ficon {
    position: fixed; font-size: 1.8rem; opacity: 0;
    animation: iconDrift ease-in-out infinite;
    pointer-events: none; z-index: 0;
}
@keyframes iconDrift {
    0%   { transform: translateY(0px) rotate(0deg) scale(0.8); opacity: 0; }
    15%  { opacity: 0.6; }
    50%  { transform: translateY(-35px) rotate(8deg) scale(1.05); opacity: 0.5; }
    85%  { opacity: 0.45; }
    100% { transform: translateY(0px) rotate(-4deg) scale(0.8); opacity: 0; }
}

.hero { text-align: center; padding: 3rem 1rem 0.5rem; position: relative; z-index: 1; }
.hero-eyebrow { font-size: 0.75rem; font-weight: 500; letter-spacing: 0.38em; text-transform: uppercase; color: #d4a052; margin-bottom: 0.9rem; }
.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(2.8rem, 6vw, 5rem); font-weight: 900; line-height: 1.05;
    background: linear-gradient(135deg, #f5e6c8 0%, #d4a052 40%, #4caf87 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
    margin: 0 0 1rem;
}
.hero-sub { font-size: 1rem; font-weight: 300; color: #9a9080; max-width: 480px; margin: 0 auto 1rem; }
.hero-divider { width: 60px; height: 2px; background: linear-gradient(90deg, #d4a052, #4caf87); margin: 0 auto 1.5rem; border-radius: 2px; }

.bank-badge {
    display: inline-block; background: linear-gradient(135deg, #4caf87, #2e7d5e);
    color: white; padding: 5px 16px; border-radius: 20px;
    font-size: 13px; font-weight: 600; margin-bottom: 1rem;
    box-shadow: 0 2px 12px rgba(76,175,135,0.3);
}

.money-widget {
    position: relative; background: rgba(255,255,255,0.03);
    border: 1px solid rgba(212,160,82,0.2); border-radius: 20px;
    padding: 1.5rem 2rem; margin: 0 auto 2rem; max-width: 860px;
    overflow: hidden; backdrop-filter: blur(8px); z-index: 1;
}
.money-widget::before {
    content: ''; position: absolute; inset: 0;
    background: linear-gradient(135deg, rgba(212,160,82,0.05) 0%, rgba(76,175,135,0.04) 100%);
    border-radius: 20px; pointer-events: none;
}
.coin { position: absolute; font-size: 1.4rem; animation: coinFly linear infinite; pointer-events: none; opacity: 0; }
@keyframes coinFly {
    0%   { transform: translateY(80px) rotate(0deg) scale(0.5); opacity: 0; }
    10%  { opacity: 1; }
    50%  { transform: translateY(-10px) rotate(180deg) scale(1.1); opacity: 0.9; }
    90%  { opacity: 0.6; }
    100% { transform: translateY(-90px) rotate(360deg) scale(0.4); opacity: 0; }
}
.stats-row { display: flex; justify-content: space-around; align-items: center; flex-wrap: wrap; gap: 1rem; position: relative; z-index: 2; }
.stat-box { text-align: center; min-width: 130px; }
.stat-label { font-size: 0.72rem; letter-spacing: 0.15em; text-transform: uppercase; color: #9a9080; margin-bottom: 0.3rem; }
.stat-value { font-family: 'Playfair Display', serif; font-size: 1.7rem; font-weight: 900; color: #d4a052; display: inline-block; }
.stat-value.green { color: #4caf87; }
.stat-value.red   { color: #e07b6a; }
.chart-mini { display: flex; align-items: flex-end; gap: 5px; height: 44px; margin-top: 1.2rem; justify-content: center; position: relative; z-index: 2; }
.bar { width: 14px; border-radius: 3px 3px 0 0; animation: barGrow 1.2s ease-out both; background: linear-gradient(180deg, #d4a052, #4caf87); opacity: 0.75; }
@keyframes barGrow { from { transform: scaleY(0); transform-origin: bottom; } to { transform: scaleY(1); transform-origin: bottom; } }

.savings-wrap { display: flex; align-items: center; gap: 2.5rem; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08); border-radius: 20px; padding: 1.8rem 2rem; margin: 1rem 0; }
.ring-container { position: relative; width: 130px; height: 130px; flex-shrink: 0; }
.ring-svg { transform: rotate(-90deg); }
.ring-bg   { fill: none; stroke: rgba(255,255,255,0.08); stroke-width: 10; }
.ring-fill { fill: none; stroke-width: 10; stroke-linecap: round; transition: stroke-dashoffset 1.4s cubic-bezier(0.4,0,0.2,1); }
.ring-center { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; }
.ring-pct { font-family: 'Playfair Display', serif; font-size: 1.6rem; font-weight: 900; background: linear-gradient(135deg, #d4a052, #4caf87); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; line-height: 1; }
.ring-label { font-size: 0.62rem; letter-spacing: 0.1em; text-transform: uppercase; color: #9a9080; margin-top: 2px; }
.savings-info { flex: 1; }
.savings-info h3 { font-family: 'Playfair Display', serif; font-size: 1.2rem; color: #f5e6c8; margin: 0 0 0.8rem; }
.savings-stat { display: flex; justify-content: space-between; padding: 0.5rem 0; border-bottom: 1px solid rgba(255,255,255,0.06); }
.savings-stat:last-child { border-bottom: none; }
.savings-stat-label { font-size: 0.8rem; color: #9a9080; }
.savings-stat-val { font-size: 0.85rem; font-weight: 500; color: #f5e6c8; }

.rec-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 14px; margin-top: 0.5rem; }
.rec-tile { border-radius: 16px; padding: 1.3rem 1.4rem; position: relative; overflow: hidden; font-family: 'DM Sans', sans-serif; transition: transform 0.2s ease; }
.rec-tile:hover { transform: translateY(-3px); }
.rec-watermark { position: absolute; right: -4px; bottom: -16px; font-family: 'Playfair Display', serif; font-size: 5.5rem; font-weight: 900; opacity: 0.13; line-height: 1; pointer-events: none; user-select: none; }
.rec-status-label { font-size: 0.65rem; font-weight: 500; letter-spacing: 0.18em; text-transform: uppercase; margin-bottom: 0.5rem; }
.rec-cat { font-family: 'Playfair Display', serif; font-size: 1.15rem; font-weight: 900; color: #fff; margin-bottom: 0.35rem; }
.rec-msg { font-size: 0.75rem; opacity: 0.55; line-height: 1.45; }
.rec-pct-chip { display: inline-block; margin-top: 0.75rem; font-size: 0.7rem; font-weight: 500; padding: 0.2rem 0.6rem; border-radius: 999px; background: rgba(255,255,255,0.1); color: rgba(255,255,255,0.6); }
.tile-red  { background: rgba(224,123,106,0.15); border: 1px solid rgba(224,123,106,0.25); }
.tile-gold { background: rgba(212,160,82,0.13);  border: 1px solid rgba(212,160,82,0.22); }
.tile-green{ background: rgba(76,175,135,0.11);  border: 1px solid rgba(76,175,135,0.2); }

.section-pill {
    display: inline-block; font-size: 0.7rem; font-weight: 500;
    letter-spacing: 0.2em; text-transform: uppercase; color: #4caf87;
    background: rgba(76,175,135,0.12); border: 1px solid rgba(76,175,135,0.25);
    border-radius: 999px; padding: 0.25rem 0.85rem; margin-bottom: 0.6rem;
}
.how-grid { display: flex; gap: 1rem; flex-wrap: wrap; justify-content: center; margin: 0.5rem 0 2rem; }
.how-card { background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); border-radius: 14px; padding: 1.1rem 1.3rem; flex: 1 1 150px; max-width: 185px; text-align: center; }
.how-num  { font-family: 'Playfair Display', serif; font-size: 1.9rem; font-weight: 900; color: #d4a052; line-height: 1; margin-bottom: 0.4rem; }
.how-label { font-size: 0.8rem; color: #9a9080; line-height: 1.4; }

[data-testid="stFileUploader"] { background: rgba(212,160,82,0.06); border: 1.5px dashed rgba(212,160,82,0.35); border-radius: 16px; padding: 1rem; }
[data-testid="metric-container"] { background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.09); border-radius: 16px; padding: 1.2rem 1.5rem !important; }
[data-testid="stMetricLabel"] { color: #9a9080 !important; font-size: 0.78rem !important; letter-spacing: 0.08em; text-transform: uppercase; }
[data-testid="stMetricValue"] { color: #f5e6c8 !important; font-family: 'Playfair Display', serif !important; font-size: 2rem !important; }
hr { border: none; border-top: 1px solid rgba(255,255,255,0.07); margin: 2rem 0; }
</style>

<div style="position:fixed;inset:0;pointer-events:none;z-index:0;overflow:hidden;">
  <span class="ficon" style="left:7%;  top:18%; animation-duration:7s;  animation-delay:0s;">💰</span>
  <span class="ficon" style="left:88%; top:14%; animation-duration:9s;  animation-delay:1.5s;">📈</span>
  <span class="ficon" style="left:14%; top:68%; animation-duration:8s;  animation-delay:3s;">🪙</span>
  <span class="ficon" style="left:80%; top:64%; animation-duration:11s; animation-delay:0.8s;">💳</span>
  <span class="ficon" style="left:50%; top:9%;  animation-duration:10s; animation-delay:2s;">📊</span>
  <span class="ficon" style="left:30%; top:84%; animation-duration:7.5s;animation-delay:4s;">💵</span>
  <span class="ficon" style="left:70%; top:38%; animation-duration:9.5s;animation-delay:1s;">🏦</span>
  <span class="ficon" style="left:5%;  top:44%; animation-duration:8.5s;animation-delay:2.5s;">📉</span>
  <span class="ficon" style="left:92%; top:50%; animation-duration:6.5s;animation-delay:3.5s;">💹</span>
</div>
""", unsafe_allow_html=True)

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">✦ Smart Money Insights — Advanced Edition ✦</div>
    <div class="hero-title">Personal Finance<br>Analyzer</div>
    <div class="hero-divider"></div>
    <div class="hero-sub">Upload any real-world bank statement and unlock personalized spending intelligence — instantly.</div>
</div>
""", unsafe_allow_html=True)

# ── Animated Widget ───────────────────────────────────────────────────────────
st.markdown("""
<div class="money-widget">
  <span class="coin" style="left:5%;  animation-duration:3.2s; animation-delay:0s;">🪙</span>
  <span class="coin" style="left:18%; animation-duration:2.8s; animation-delay:0.6s;">💵</span>
  <span class="coin" style="left:32%; animation-duration:3.6s; animation-delay:1.1s;">🪙</span>
  <span class="coin" style="left:50%; animation-duration:2.5s; animation-delay:0.3s;">💰</span>
  <span class="coin" style="left:65%; animation-duration:3.9s; animation-delay:0.9s;">💵</span>
  <span class="coin" style="left:78%; animation-duration:2.9s; animation-delay:1.4s;">🪙</span>
  <span class="coin" style="left:90%; animation-duration:3.3s; animation-delay:0.5s;">💰</span>
  <div class="stats-row">
    <div class="stat-box"><div class="stat-label">Income tracked</div><div class="stat-value green" id="income-counter">$0</div></div>
    <div class="stat-box"><div class="stat-label">Expenses scanned</div><div class="stat-value red" id="expense-counter">$0</div></div>
    <div class="stat-box"><div class="stat-label">Savings found</div><div class="stat-value" id="savings-counter">$0</div></div>
    <div class="stat-box"><div class="stat-label">Categories</div><div class="stat-value" id="cat-counter" style="color:#b47fd4;">0</div></div>
  </div>
  <div class="chart-mini">
    <div class="bar" style="height:28px;animation-delay:0.1s;"></div>
    <div class="bar" style="height:40px;animation-delay:0.2s;"></div>
    <div class="bar" style="height:20px;animation-delay:0.3s;"></div>
    <div class="bar" style="height:36px;animation-delay:0.4s;"></div>
    <div class="bar" style="height:44px;animation-delay:0.5s;"></div>
    <div class="bar" style="height:18px;animation-delay:0.6s;"></div>
    <div class="bar" style="height:32px;animation-delay:0.7s;"></div>
    <div class="bar" style="height:38px;animation-delay:0.8s;"></div>
    <div class="bar" style="height:26px;animation-delay:0.9s;"></div>
    <div class="bar" style="height:42px;animation-delay:1.0s;"></div>
    <div class="bar" style="height:22px;animation-delay:1.1s;"></div>
    <div class="bar" style="height:34px;animation-delay:1.2s;"></div>
  </div>
</div>
<script>
(function() {
  function animateCount(elId, target, prefix, duration, isInt) {
    var el = document.getElementById(elId);
    if (!el) return;
    var start = 0, step = target / (duration / 16);
    var timer = setInterval(function() {
      start += step;
      if (start >= target) { start = target; clearInterval(timer); }
      el.textContent = isInt ? prefix + Math.round(start) : prefix + Math.round(start).toLocaleString();
    }, 16);
  }
  setTimeout(function() {
    animateCount('income-counter',  12450, '$', 1800, false);
    animateCount('expense-counter',  8320, '$', 2200, false);
    animateCount('savings-counter',  4130, '$', 2600, false);
    animateCount('cat-counter',        15,  '', 1000, true);
  }, 300);
})();
</script>
""", unsafe_allow_html=True)

# ── File Upload ───────────────────────────────────────────────────────────────
st.markdown('<div class="section-pill">Upload</div>', unsafe_allow_html=True)
st.subheader("Upload Your Statement(s)")
col_u1, col_u2 = st.columns(2)
with col_u1:
    st.caption("Primary statement — any bank format")
    uploaded_file = st.file_uploader("Primary", type=['csv','xlsx','xls','pdf'], label_visibility="collapsed")
with col_u2:
    st.caption("Second month for comparison (optional)")
    uploaded_file2 = st.file_uploader("Second month", type=['csv','xlsx','xls','pdf'], label_visibility="collapsed")

# ── Helpers ───────────────────────────────────────────────────────────────────
def parse_pdf_to_df(file):
    rows = []
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            for table in page.extract_tables():
                for row in table:
                    if row: rows.append(row)
    if not rows: return None
    df = pd.DataFrame(rows[1:], columns=rows[0])
    df.columns = [str(c).strip() for c in df.columns]
    return df

def load_any_file(file):
    name = file.name.lower()
    if name.endswith('.csv'):
        return pd.read_csv(file)
    elif name.endswith(('.xlsx', '.xls')):
        return pd.read_excel(file)
    elif name.endswith('.pdf'):
        df = parse_pdf_to_df(file)
        if df is None:
            st.error("Could not extract table data from this PDF.")
            return None
        return df
    return None

def prep_any_statement(file):
    raw = load_any_file(file)
    if raw is None:
        return None, "Unknown"
    raw.columns = [str(c).strip() for c in raw.columns]
    df, bank = parse_bank_statement(raw)
    df = categorize_dataframe(df)
    df['Month']       = df['Date'].dt.month
    df['Year']        = df['Date'].dt.year
    df['Month_Name']  = df['Date'].dt.strftime('%B')
    df['Day_of_Week'] = df['Date'].dt.day_name()
    return df, bank

def style_fig(fig):
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font_color='#e8e0d4', font_family='DM Sans',
        colorway=['#d4a052','#4caf87','#e07b6a','#7aa4d4','#b47fd4','#d4d47a','#7ad4c8'],
        xaxis=dict(gridcolor='rgba(255,255,255,0.06)', linecolor='rgba(255,255,255,0.1)'),
        yaxis=dict(gridcolor='rgba(255,255,255,0.06)', linecolor='rgba(255,255,255,0.1)'),
        margin=dict(t=50,b=30,l=20,r=20), legend=dict(bgcolor='rgba(0,0,0,0)')
    )
    return fig

# ── Main App ──────────────────────────────────────────────────────────────────
if uploaded_file is not None:
    df, bank_name = prep_any_statement(uploaded_file)
    if df is None:
        st.stop()

    if uploaded_file2 is not None:
        df2, _ = prep_any_statement(uploaded_file2)
        if df2 is not None:
            df = pd.concat([df, df2], ignore_index=True).drop_duplicates()
            st.success("✅ Two statements merged for comparison!")

    st.markdown(f'<span class="bank-badge">✅ Detected: {bank_name} Format</span>', unsafe_allow_html=True)

    expenses = df[df['Type'] == 'Expense'].copy()
    income   = df[df['Type'] == 'Income'].copy()

    total_spent  = expenses['Amount'].sum()
    total_income = income['Amount'].sum()
    savings      = total_income - total_spent
    num_cats     = expenses['Category'].nunique()

    # ── Summary ───────────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown('<div class="section-pill">Overview</div>', unsafe_allow_html=True)
    st.subheader("Financial Summary")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Spent",  f"${total_spent:,.2f}")
    col2.metric("Total Income", f"${total_income:,.2f}")
    col3.metric("Net Savings",  f"${savings:,.2f}")
    col4.metric("Categories",   f"{num_cats}")
    st.markdown("---")

    # ── Budget Sliders ────────────────────────────────────────────────────────
    st.markdown('<div class="section-pill">Budget Controls</div>', unsafe_allow_html=True)
    st.subheader("Set Your Monthly Budget Limits")
    budget_limits = {}
    cols = st.columns(2)
    for i, category in enumerate(sorted(expenses['Category'].unique())):
        with cols[i % 2]:
            default_val = int(expenses[expenses['Category'] == category]['Amount'].sum() * 1.2)
            budget_limits[category] = st.slider(
                f"{category}", min_value=0, max_value=max(default_val * 2, 5000),
                value=default_val, step=50)
    st.markdown("---")

    # ── Spending by Category ──────────────────────────────────────────────────
    st.markdown('<div class="section-pill">Breakdown</div>', unsafe_allow_html=True)
    st.subheader("Spending by Category")
    cat_spend = expenses.groupby('Category')['Amount'].sum().reset_index().sort_values('Amount', ascending=False)
    fig1 = px.bar(cat_spend, x='Category', y='Amount', color='Category', title='Total Spending by Category')
    st.plotly_chart(style_fig(fig1), use_container_width=True)
    st.markdown("---")

    # ── Day of Week ───────────────────────────────────────────────────────────
    st.markdown('<div class="section-pill">Patterns</div>', unsafe_allow_html=True)
    st.subheader("Day of Week Spending Pattern")
    day_order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
    day_spend = expenses.groupby('Day_of_Week')['Amount'].sum().reset_index()
    day_spend['Day_of_Week'] = pd.Categorical(day_spend['Day_of_Week'], categories=day_order, ordered=True)
    day_spend = day_spend.sort_values('Day_of_Week')
    fig3 = px.bar(day_spend, x='Day_of_Week', y='Amount', color='Day_of_Week', title='Spending by Day of Week')
    st.plotly_chart(style_fig(fig3), use_container_width=True)
    busiest = day_spend.loc[day_spend['Amount'].idxmax(), 'Day_of_Week']
    st.info(f"💡 You spend the most on **{busiest}s** — consider setting a daily limit!")
    st.markdown("---")

    # ── Month vs Month ────────────────────────────────────────────────────────
    st.markdown('<div class="section-pill">Compare</div>', unsafe_allow_html=True)
    st.subheader("Month vs Month Comparison")
    months = list(expenses['Month_Name'].unique())
    if len(months) < 2:
        st.info("💡 Upload a second month's file above to compare across two months!")
    else:
        c1, c2 = st.columns(2)
        with c1: month1 = st.selectbox("Select First Month",  options=months)
        with c2: month2 = st.selectbox("Select Second Month", options=months, index=min(1, len(months)-1))
        m1 = expenses[expenses['Month_Name']==month1].groupby('Category')['Amount'].sum()
        m2 = expenses[expenses['Month_Name']==month2].groupby('Category')['Amount'].sum()
        comp = pd.DataFrame({month1: m1, month2: m2}).fillna(0)
        comp['Change'] = comp[month2] - comp[month1]
        comp['Status'] = comp['Change'].apply(lambda x: '↑ Increased' if x > 0 else '↓ Decreased')
        st.dataframe(comp.style.format("${:,.2f}", subset=[month1, month2, 'Change']), use_container_width=True)
    st.markdown("---")

    # ── Savings Goal Ring ─────────────────────────────────────────────────────
    st.markdown('<div class="section-pill">Goals</div>', unsafe_allow_html=True)
    st.subheader("Savings Goal Tracker")
    savings_goal    = st.slider("Set your savings goal ($)", min_value=0, max_value=100000, value=10000, step=500)
    current_savings = max(savings, 0)
    progress        = min(current_savings / savings_goal, 1.0) if savings_goal > 0 else 0
    pct_int         = int(progress * 100)
    remaining       = max(savings_goal - current_savings, 0)
    r               = 54
    circumf         = round(2 * 3.14159 * r, 2)
    dash_offset     = round(circumf * (1 - progress), 2)
    ring_color      = "#4caf87" if progress >= 1.0 else "#d4a052" if progress >= 0.7 else "#e07b6a"
    status_msg      = f'<span style="color:#4caf87;font-weight:500;">🎉 Goal reached!</span>' if progress >= 1.0 else \
                      f'<span style="color:#d4a052;font-weight:500;">Almost there — ${remaining:,.0f} to go</span>' if progress >= 0.7 else \
                      f'<span style="color:#9a9080;">${remaining:,.0f} remaining to reach your goal</span>'
    st.markdown(f"""
    <div class="savings-wrap">
      <div class="ring-container">
        <svg class="ring-svg" width="130" height="130" viewBox="0 0 130 130">
          <circle class="ring-bg" cx="65" cy="65" r="{r}"/>
          <circle class="ring-fill" cx="65" cy="65" r="{r}"
            stroke-dasharray="{circumf}" stroke-dashoffset="{dash_offset}" stroke="{ring_color}"/>
        </svg>
        <div class="ring-center">
          <div class="ring-pct">{pct_int}%</div>
          <div class="ring-label">saved</div>
        </div>
      </div>
      <div class="savings-info">
        <h3>Your Savings Journey</h3>
        <div class="savings-stat"><span class="savings-stat-label">Current Savings</span><span class="savings-stat-val" style="color:#4caf87;">${current_savings:,.2f}</span></div>
        <div class="savings-stat"><span class="savings-stat-label">Goal</span><span class="savings-stat-val">${savings_goal:,.2f}</span></div>
        <div class="savings-stat"><span class="savings-stat-label">Still Needed</span><span class="savings-stat-val" style="color:#d4a052;">${remaining:,.2f}</span></div>
        <div style="margin-top:0.8rem;font-size:0.85rem;">{status_msg}</div>
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    # ── Recommendation Tiles ──────────────────────────────────────────────────
    st.markdown('<div class="section-pill">Action Plan</div>', unsafe_allow_html=True)
    st.subheader("Recommendations for Next Month")
    actual     = expenses.groupby('Category')['Amount'].sum()
    priorities = []
    for cat, limit in budget_limits.items():
        if cat in actual.index and limit > 0:
            spent = actual[cat]
            pct   = (spent / limit) * 100
            priorities.append((cat, pct, spent, limit))
    priorities.sort(key=lambda x: x[1], reverse=True)

    tiles_html = '<div class="rec-grid">'
    for cat, pct, spent, limit in priorities:
        if pct >= 100:
            css   = "tile-red";   label = "Overspent"; color = "#e07b6a"; mark = "✗"
            msg   = f"Over by ${spent-limit:,.0f} — cut back next month"
        elif pct >= 80:
            css   = "tile-gold";  label = "At Risk";   color = "#d4a052"; mark = "!"
            msg   = f"${limit-spent:,.0f} left — slow down on spending"
        else:
            css   = "tile-green"; label = "On Track";  color = "#4caf87"; mark = "✓"
            msg   = f"Well within budget — great discipline"
        tiles_html += f"""
        <div class="rec-tile {css}">
          <div class="rec-watermark" style="color:{color};">{mark}</div>
          <div class="rec-status-label" style="color:{color};">{label}</div>
          <div class="rec-cat">{cat}</div>
          <div class="rec-msg">{msg}</div>
          <div class="rec-pct-chip">{pct:.0f}% used · ${spent:,.0f} / ${limit:,.0f}</div>
        </div>"""
    tiles_html += '</div>'
    st.markdown(tiles_html, unsafe_allow_html=True)

    # ── Transactions Table ────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown('<div class="section-pill">Transactions</div>', unsafe_allow_html=True)
    st.subheader("All Categorized Transactions")
    st.caption("Auto-categorized from raw bank descriptions")
    st.dataframe(
        df[["Date","Description","Amount","Type","Category"]]
        .sort_values("Date", ascending=False)
        .reset_index(drop=True),
        use_container_width=True,
        height=400
    )

else:
    st.markdown("""
    <div class="how-grid">
        <div class="how-card"><div class="how-num">01</div><div class="how-label">Upload any bank CSV, Excel or PDF</div></div>
        <div class="how-card"><div class="how-num">02</div><div class="how-label">Bank format auto-detected</div></div>
        <div class="how-card"><div class="how-num">03</div><div class="how-label">Transactions auto-categorized</div></div>
        <div class="how-card"><div class="how-num">04</div><div class="how-label">Set budget limits with sliders</div></div>
        <div class="how-card"><div class="how-num">05</div><div class="how-label">Follow smart recommendations</div></div>
    </div>
    """, unsafe_allow_html=True)