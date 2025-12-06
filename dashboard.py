# dashboard.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path

# Set page config
st.set_page_config(
    page_title="Nifty 50 Stock Performance Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title
st.title("📊 Nifty 50 Stock Performance Dashboard (Oct 2023 – Nov 2024)")

# Load all insight data
@st.cache_data
def load_data():
    insights_dir = Path("processed_data/insights")
    data = {}
    data["yearly"] = pd.read_csv(insights_dir / "yearly_performance.csv")
    data["top_green"] = pd.read_csv(insights_dir / "top_10_green.csv")
    data["top_red"] = pd.read_csv(insights_dir / "top_10_red.csv")
    data["market"] = pd.read_csv(insights_dir / "market_summary.csv")
    data["volatility"] = pd.read_csv(insights_dir / "top_10_volatile.csv")
    data["cumulative"] = pd.read_csv(insights_dir / "cumulative_return_top5.csv", parse_dates=["date"])
    data["sectors"] = pd.read_csv(insights_dir / "sector_performance.csv")
    data["correlation"] = pd.read_csv(insights_dir / "correlation_matrix.csv", index_col=0)
    return data

try:
    data = load_data()
except FileNotFoundError as e:
    st.error(f"❌ Missing data file: {e}")
    st.stop()

# ====== Sidebar ======
st.sidebar.header(" Dashboard Controls")
st.sidebar.write("Select what to display")

show_market = st.sidebar.checkbox("📈 Market Summary", True)
show_top = st.sidebar.checkbox("🏆 Top Performers", True)
show_vol = st.sidebar.checkbox("⚠️ Volatility", True)
show_cum = st.sidebar.checkbox("📈 Cumulative Returns", True)
show_sector = st.sidebar.checkbox("🏭 Sector Performance", True)
show_corr = st.sidebar.checkbox("🔗 Correlation Heatmap", True)

# ====== MAIN DASHBOARD ======

# 1. MARKET SUMMARY
if show_market:
    st.header("🌍 Market Overview")
    m = data["market"].iloc[0]
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Stocks", m["total_stocks"])
    col2.metric("Green Stocks 📈", f"{m['green_stocks']} ({m['green_percent']}%)")
    col3.metric("Avg Close Price", f"₹{m['avg_close_price']:,.2f}")
    col4.metric("Avg Volume", f"{m['avg_volume']:,.0f}")
    st.divider()

# 2. TOP PERFORMERS
if show_top:
    st.header("🏆 Top 10 Best & Worst Performers")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🟢 Top 10 Gainers")
        top_g = data["top_green"].copy()
        top_g["yearly_return"] = (top_g["yearly_return"] * 100).round(2)
        top_g = top_g.rename(columns={"yearly_return": "Return (%)"})
        st.dataframe(top_g, hide_index=True, use_container_width=True)
    
    with col2:
        st.subheader("🔴 Top 10 Losers")
        top_r = data["top_red"].copy()
        top_r["yearly_return"] = (top_r["yearly_return"] * 100).round(2)
        top_r = top_r.rename(columns={"yearly_return": "Return (%)"})
        st.dataframe(top_r, hide_index=True, use_container_width=True)
    st.divider()

# 3. VOLATILITY
if show_vol:
    st.header("⚠️ Top 10 Most Volatile Stocks")
    vol = data["volatility"]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.barh(vol["Ticker"], vol["volatility"])
    ax.set_xlabel("Volatility (Std Dev of Daily Returns)")
    ax.set_title("Higher = More Risk")
    plt.gca().invert_yaxis()  # Highest at top
    st.pyplot(fig)
    st.divider()

# 4. CUMULATIVE RETURN
if show_cum:
    st.header("📈 Cumulative Return: Top 5 Performers")
    cum = data["cumulative"]
    # Pivot for easy plotting
    cum_pivot = cum.pivot(index="date", columns="Ticker", values="cumulative_return")
    
    fig, ax = plt.subplots(figsize=(12, 6))
    for ticker in cum_pivot.columns:
        ax.plot(cum_pivot.index, cum_pivot[ticker] * 100, label=ticker, linewidth=2)
    ax.set_ylabel("Cumulative Return (%)")
    ax.set_title("Growth Since Oct 2023")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.5)
    st.pyplot(fig)
    st.divider()

# 5. SECTOR PERFORMANCE
if show_sector:
    st.header("🏭 Average Yearly Return by Sector")
    sectors = data["sectors"]
    sectors["yearly_return"] = sectors["yearly_return"] * 100  # to %
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(sectors["Sector"], sectors["yearly_return"], color="lightblue")
    ax.set_ylabel("Avg Return (%)")
    ax.set_title("Which sectors performed best?")
    plt.xticks(rotation=45, ha="right")
    st.pyplot(fig)
    st.divider()

# 6. CORRELATION HEATMAP
if show_corr:
    st.header("🔗 Stock Price Correlation Heatmap")
    corr = data["correlation"]
    fig, ax = plt.subplots(figsize=(12, 10))
    mask = np.triu(np.ones_like(corr, dtype=bool))  # hide upper triangle
    sns.heatmap(
        corr,
        mask=mask,
        annot=False,
        cmap="coolwarm",
        center=0,
        square=True,
        linewidths=0.5,
        cbar_kws={"shrink": 0.8},
        ax=ax
    )
    ax.set_title("Daily Return Correlation (Darker = More Correlated)")
    st.pyplot(fig)

# Footer
st.markdown("---")
st.caption("💡 Built with Streamlit | Data: Nifty 50 (Oct 2023 – Nov 2024)")