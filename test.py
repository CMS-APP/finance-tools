import requests
import os
from dotenv import load_dotenv
from datetime import datetime
import pandas as pd

load_dotenv()
api_key = os.environ.get("MARKET_STACK_KEY")

def get_timezones():
    url = f"https://api.marketstack.com/v1/timezones?access_key={api_key}"
    response = requests.get(url)
    return response.json()

def get_stock_data(start_date, end_date, ticker, exchange):
    url = f"https://api.marketstack.com/v2/eod?access_key={api_key}&symbols={ticker}&date_from={start_date}&date_to={end_date}&exchange={exchange}"
    response = requests.get(url)
    return response.json()

def read_csv(file_path):
    tickers = []
    with open(file_path, "r") as file:
        for line in file.readlines()[1:]:
            line_items = line.split(",")
            tickers.append({
                "ticker": line_items[0].replace("\n", ""),
                "exchange": line_items[1]
            })
    return tickers

def format_date(date):
    return date.strftime("%Y-%m-%d")

def find_exchange(tickers, ticker):
    for item in tickers:
        if item["ticker"] == ticker:
            return item["exchange"]
    return None

def off_all_time_high(start_date, end_date, ticker, exchange):
    print(f"Getting off all time high for {ticker}")
    data = get_stock_data(start_date, end_date, ticker, exchange)
    print(data)

    data = data['data']

    close_prices = [data["adj_close"] for data in data]
    biggest_close = max(close_prices)
    current_close = data[-1]["adj_close"]
    off_all_time_high_percentage = ((current_close / biggest_close) - 1) * 100
    return off_all_time_high_percentage

def get_ticker_info(ticker):
    url = f"https://api.marketstack.com/v2/tickers/{ticker}?access_key={api_key}"
    response = requests.get(url)
    return response.json()


def has_five_years_of_data(ticker):
    limit = 1000
    url = f"https://api.marketstack.com/v2/tickers/{ticker}/eod?access_key={api_key}&limit={limit}"
    response = requests.get(url)
    data = response.json()
    print(data)


tickers = read_csv("stock_tickers2.csv")
print(len(tickers))

ticker = tickers[4]
ticker_info = get_ticker_info(ticker["ticker"])
print(ticker_info)

quit()



# Go through each ticker and get the stock data for the last 2 years
# The API only allows 100 days at a time, so we need to go through each ticker and get the stock data for the last 3 years in chunks of 100 days

start_date = pd.to_datetime("today") - pd.DateOffset(years=2)
end_date = pd.to_datetime("today")

# One we have the data, we need to check to see if 
# If the API returns only 100 days, then 100 / 5 = 20 weeks of data

start_date = format_date(start_date)
end_date = format_date(end_date)

nasdaq_ticker = "NDAQ"
exchange = find_exchange(tickers, nasdaq_ticker)
nasdaq_off_all_time_high = off_all_time_high(start_date, end_date, nasdaq_ticker, exchange)
print(f"Ticker: {nasdaq_ticker}")
print(f"Off all time high: {nasdaq_off_all_time_high}%")

ticker = tickers[0]
print(f"Ticker: {ticker["ticker"]} on {ticker["exchange"]}")
ticker_off_all_time_high = off_all_time_high(start_date, end_date, ticker["ticker"], ticker["exchange"])
print(f"Off all time high: {ticker_off_all_time_high}%")

if ticker_off_all_time_high > 10 + nasdaq_off_all_time_high:
    print(f"Ticker: {ticker} is more than 10% off its all time high")
else:
    print(f"Ticker: {ticker} is not more than 10% off its all time high")

# print(dow_jones_data)

# If the stock more than 10% off its all time high + how far the nasdaq and dow jones are off their all time highs
# in that 20 week period, then skip it
