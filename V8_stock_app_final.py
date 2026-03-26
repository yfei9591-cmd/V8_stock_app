import streamlit as st
import yfinance as yf
import pandas as pd
import mplfinance as mpf
from ta.momentum import RSIIndicator
from ta.trend import MACD

st.set_page_config(layout="wide")

st.title("📊 V8 Pro 股票分析系統")

# ---------------- 大盤 ----------------

st.header("大盤")

index = yf.download("^TWII", period="5d")

if not index.empty:

    index.columns = index.columns.get_level_values(0)

    last = float(index["Close"].iloc[-1])
    prev = float(index["Close"].iloc[-2])

    change = last - prev
    pct = change / prev * 100

    st.metric(
        "台股加權指數",
        f"{last:.2f}",
        f"{change:.2f} ({pct:.2f}%)"
    )

# ---------------- 個股 ----------------

st.header("個股分析")

stock_id = st.text_input(
    "輸入股票代碼",
    "2330.TW"
)

period = st.selectbox(
    "時間範圍",
    ["3mo","6mo","1y"]
)

if stock_id:

    df = yf.download(stock_id, period=period)

    if not df.empty:

        df.columns = df.columns.get_level_values(0)

        close_series = df["Close"].squeeze()

        # -------- 技術指標 --------

        df["MA20"] = close_series.rolling(20).mean()
        df["MA60"] = close_series.rolling(60).mean()

        rsi = RSIIndicator(close_series)
        df["RSI"] = rsi.rsi()

        macd = MACD(close_series)
        df["MACD"] = macd.macd()

        latest = df.iloc[-1]

        # -------- AI 評分 --------

        score = 0

        if latest["Close"] > latest["MA20"]:
            score += 1

        if latest["MA20"] > latest["MA60"]:
            score += 1

        if latest["RSI"] > 50:
            score += 1

        if latest["MACD"] > 0:
            score += 1

        if score >= 3:
            advice = "偏多"
        elif score <= 1:
            advice = "偏空"
        else:
            advice = "觀察"

        # -------- 顯示數據 --------

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("收盤價", f"{latest['Close']:.2f}")
        c2.metric("RSI", f"{latest['RSI']:.2f}")
        c3.metric("MACD", f"{latest['MACD']:.2f}")
        c4.metric("AI建議", advice)

        # -------- K線 --------

        st.subheader("K線圖")

        fig, axlist = mpf.plot(
            df,
            type="candle",
            mav=(20,60),
            volume=True,
            returnfig=True
        )

        st.pyplot(fig)

# ---------------- 推薦股票 ----------------

st.header("今日強勢股")

watchlist = [
"2330.TW",
"2317.TW",
"2454.TW",
"2303.TW",
"2603.TW",
"2882.TW",
"2891.TW",
"0050.TW",
"0056.TW"
]

strong = []

for s in watchlist:

    d = yf.download(s, period="3mo")

    if not d.empty:

        d.columns = d.columns.get_level_values(0)

        close_series = d["Close"].squeeze()

        ma20 = close_series.rolling(20).mean().iloc[-1]
        ma60 = close_series.rolling(60).mean().iloc[-1]

        rsi = RSIIndicator(close_series).rsi().iloc[-1]

        if ma20 > ma60 and rsi > 50:

            strong.append(s)

if strong:

    for x in strong:

        st.success(x)

else:

    st.write("暫無強勢股")

# ---------------- 說明 ----------------

st.caption("V8 Final 穩定版")
