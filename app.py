
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import json
from pathlib import Path

BASE = Path(__file__).parent
DATA = BASE / "data"

st.set_page_config(
    page_title="PredictX | Market Intelligence",
    page_icon="📈",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #071426;
    color: #eef5ff;
}
[data-testid="stSidebar"] {
    background: #10243b;
}
h1, h2, h3 {
    color: #eef5ff !important;
}
div[data-testid="stMetric"] {
    background: #10243b;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #244565;
}
</style>
""", unsafe_allow_html=True)

def load_csv(path):
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()

with open(DATA / "assets.json") as f:
    assets = json.load(f)

predictions = load_csv(DATA / "prediction_history.csv")
market = load_csv(DATA / "live_market_data.csv")

st.markdown("# PREDICTX")
st.caption("SEE THE MARKET DIFFERENTLY.")
st.markdown("## AI MARKET INTELLIGENCE")
st.write("Stocks • Cryptocurrency • Technical analysis • Experimental AI forecasts")

# Summary metrics
total = len(predictions)

if "Correct" in predictions.columns:
    evaluated = predictions["Correct"].notna().sum()
    pending = total - evaluated
    correct = (predictions["Correct"] == True).sum()
    accuracy = correct / evaluated * 100 if evaluated else None
else:
    evaluated = 0
    pending = total
    accuracy = None

c1, c2, c3, c4 = st.columns(4)
c1.metric("AI SIGNALS", total)
c2.metric("EVALUATED", evaluated)
c3.metric("PENDING", pending)
c4.metric(
    "DIRECTIONAL ACCURACY",
    f"{accuracy:.1f}%" if accuracy is not None else "N/A"
)

st.divider()

# Market data
st.subheader("LIVE MARKET DATA")
st.caption(
    "This is the market data saved from your latest Colab run. "
    "It is not automatically refreshing yet."
)

if not market.empty:
    st.dataframe(market, use_container_width=True)
else:
    st.info("No saved market data found.")

st.divider()

# Asset explorer
st.subheader("ASSET INTELLIGENCE")
selected = st.selectbox("Choose an asset", assets)

safe_name = selected.lower().replace(" ", "_")
technical_path = DATA / "technical_data" / f"{safe_name}.csv"
technical = load_csv(technical_path)

if not technical.empty:
    if "Date" in technical.columns:
        technical["Date"] = pd.to_datetime(
            technical["Date"], errors="coerce"
        )
        technical = technical.sort_values("Date")

    st.write(f"### {selected}")

    if "Close" in technical.columns:
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=technical.index,
            y=technical["Close"],
            name="Price",
            line=dict(width=2)
        ))

        for column in ["SMA_20", "SMA_50"]:
            if column in technical.columns:
                fig.add_trace(go.Scatter(
                    x=technical.index,
                    y=technical[column],
                    name=column
                ))

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#071426",
            plot_bgcolor="#10243b",
            height=430,
            title=f"{selected} — Historical Price"
        )

        st.plotly_chart(fig, use_container_width=True)

    # Latest technical indicators
    latest = technical.iloc[-1]
    indicator_columns = [
        "RSI", "MACD", "SMA_20", "SMA_50", "Volatility"
    ]
    available = [x for x in indicator_columns if x in technical.columns]

    if available:
        st.write("Latest saved technical indicators")
        st.dataframe(
            pd.DataFrame({
                "Indicator": available,
                "Value": [latest[x] for x in available]
            }),
            hide_index=True,
            use_container_width=True
        )
else:
    st.warning("Technical data not found for this asset.")

st.divider()

# AI prediction history
st.subheader("AI FORECAST CENTER")

if not predictions.empty:
    if "Asset" in predictions.columns:
        asset_predictions = predictions[
            predictions["Asset"] == selected
        ].copy()
    else:
        asset_predictions = predictions.copy()

    st.write(f"Forecast history — {selected}")
    st.dataframe(
        asset_predictions,
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No forecasts have been saved yet.")

st.divider()
st.caption(
    "PredictX forecasts are experimental model outputs, "
    "not verified probabilities or guaranteed trading signals. "
    "Historical performance does not guarantee future results."
)
