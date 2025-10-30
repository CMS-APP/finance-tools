import requests
import os
from dotenv import load_dotenv
from datetime import datetime
import pandas as pd
import time

from src.file import read_ticker_csv, save_bad_ticker_to_json, is_bad_ticker

load_dotenv()
api_key = os.environ.get("MARKET_STACK_KEY")

def off_all_time_high(data):
    data = data["data"]["eod"]
    close_prices = [d["adj_close"] for d in data if d.get("adj_close") is not None]
    biggest_close = max(close_prices)
    current_close = data[-1]["adj_close"]
    off_all_time_high_percentage = ((current_close / biggest_close) - 1) * 100
    return off_all_time_high_percentage

def has_five_years_of_data(ticker, exchange):
    try:
        print(f"Checking {ticker}")
        limit = 1000
        url = f"https://api.marketstack.com/v2/tickers/{ticker}/eod?access_key={api_key}&limit={limit}"
        response = requests.get(url)
        data = response.json()
        count = data["pagination"]["total"]
        print(f"Count: {count}")
        if count < limit:
            save_bad_ticker_to_json(ticker, exchange, "Not enough data", count)
        else:
            # Do another request to get the rest of the data
            return data
    except:
        save_bad_ticker_to_json(ticker, exchange, "error", None)

def check_through_tickers():
    tickers = read_ticker_csv("stock_tickers2.csv")
    for ticker in tickers:
        if is_bad_ticker(ticker["ticker"], ticker["exchange"]):
            print(f"Ticker {ticker['ticker']} is incomplete")
            continue

        print(f"Ticker {ticker['ticker']} hasn't been checked yet, or is complete")
        if data := has_five_years_of_data(ticker["ticker"], ticker["exchange"]):
            print(f"Ticker {ticker['ticker']} has five years of data!")
            off_all_time_high_percentage = off_all_time_high(data)
            print(f"Off all time high percentage: {off_all_time_high_percentage}%")
            quit()
        time.sleep(1)

if __name__ == "__main__":
    check_through_tickers()