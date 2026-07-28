import streamlit as st
import pandas as pd
import requests
import plotly.express as px

st.set_page_config(
    page_title="Stock Market Dashboard",
    page_icon="📈",
    layout="wide")

st.title("📈 Real-Time Stock Market Dashboard")
st.write("Track live stock prices and visualize market trends.")

stock_symbol = st.text_input("Enter Stock Symbol", placeholder="Example: IBM,AAPL")

search_button = st.button("Search")

if search_button:

    stock_symbol = stock_symbol.strip().upper()

    if stock_symbol == "":
        st.warning("Please enter a valid stock symbol.")

    else:
       try:
          api_key = "65971c4e80234e1b88cfb2d80800b8fc"

          url = (
                  f"https://api.twelvedata.com/time_series"
                  f"?symbol={stock_symbol}"
                  f"&interval=1day"
                  f"&outputsize=30"
                  f"&apikey={api_key}")

          response = requests.get(url, timeout=10)
          response.raise_for_status()

          data = response.json()

          if data.get("status") == "error":
           st.error("Invalid stock symbol. Please enter a valid stock symbol.")

          elif "values" not in data:
           st.error("No stock data is available for the selected symbol.")

          else:
           st.success("Stock data fetched successfully.")

# Convert JSON to DataFrame
           df = pd.DataFrame(data["values"])

# Change data types
          df["datetime"] = pd.to_datetime(df["datetime"])
          cols = ["open", "high", "low", "close", "volume"]
          df[cols] = df[cols].apply(pd.to_numeric)

# Sort latest first
          df = df.sort_values("datetime", ascending=False).reset_index(drop=True)

# Rename columns
          df.rename(columns={
            "datetime": "Date",
            "open": "Open",
            "high": "High",
            "low": "Low",
            "close": "Close",
            "volume": "Volume"}, inplace=True)

# Latest record
          latest = df.iloc[0]

# Dashboard
          st.subheader("📈 Stock Market Dashboard")

          c1, c2, c3, c4 = st.columns(4)
          c1.metric("Current Price", f"${latest['Close']:.2f}")
          c2.metric("High", f"${latest['High']:.2f}")
          c3.metric("Low", f"${latest['Low']:.2f}")
          c4.metric("Volume", f"{int(latest['Volume']):,}")

          st.subheader("Recent Trading Data")
          st.dataframe(df, use_container_width=True, hide_index=True)
          #Dashboard Summary

          st.subheader("📌 Stock Summary")

          meta = data["meta"]

          c1, c2, c3, c4 = st.columns(4)

          c1.info(f"**Symbol**\n\n{meta['symbol']}")
          c2.info(f"**Exchange**\n\n{meta['exchange']}")
          c3.info(f"**Currency**\n\n{meta['currency']}")
          c4.info(f"**Interval**\n\n{meta['interval']}")

#Closing Price Chart 

          st.subheader("📈 Closing Price Trend")

          fig = px.line(
           df.sort_values("Date"),
           x="Date",
           y="Close",
           markers=True,
           title=f"{meta['symbol']} Closing Price")

          fig.update_layout(
           xaxis_title="Date",
           yaxis_title="Closing Price",
           template="plotly_white")

          st.plotly_chart(fig, use_container_width=True)

#Volume Chart

          st.subheader("📊 Trading Volume")

          volume_fig = px.bar(
           df.sort_values("Date"),
           x="Date",
           y="Volume",
           title=f"{meta['symbol']} Trading Volume")

          volume_fig.update_layout(template="plotly_white")

          st.plotly_chart(volume_fig, use_container_width=True)

       except requests.exceptions.ConnectionError:
          st.error("Network connection failed.\n Please check your internet connection.")

       except requests.exceptions.Timeout:
          st.error("The request timed out.\n Please try again.")

       except requests.exceptions.RequestException:
          st.error("something went wrong!\n Please check stock symbol you entered.")

       except Exception:
          st.error("An unexpected error occurred.\nPlease try again.")

