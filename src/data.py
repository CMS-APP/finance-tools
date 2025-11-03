from src.api import get_eod_data
import json
from datetime import datetime, timedelta
import numpy as np


def get_close_prices(data):
    try:
        data = data["data"]["eod"]
        close_prices = [d["adj_close"] for d in data if d.get("adj_close") is not None]
        close_prices.reverse()
        return close_prices
    except:
        return None


def strip_date(date):
    if "T" in date:
        date = date.split("T")[0]
    date = datetime.strptime(date, "%Y-%m-%d")
    return date


def has_ticker_been_checked(ticker, exchange, file_name="bad_tickers.json"):
    with open(f"data/{file_name}", "r") as file:
        bad_tickers = json.load(file)

    for bad_ticker in bad_tickers["tickers"]:
        if bad_ticker["ticker"] == ticker and bad_ticker["exchange"] == exchange:
            current_date = datetime.now()
            end_date = bad_ticker["end_date"]
            if not end_date:
                # No end date means permanently bad, skip it
                return True
            end_date = datetime.strptime(end_date, "%Y-%m-%d")
            if current_date > end_date:
                # If the end date is in the past, return False to recheck the ticker
                return False
            else:
                # If the end date is in the future, still within waiting period, skip it
                return True
    return False


def off_all_time_high(ticker, data):
    data = data["data"]["eod"]
    close_prices = [d["adj_close"] for d in data if d.get("adj_close") is not None]
    close_prices.reverse()
    biggest_close = max(close_prices)
    current_close = close_prices[-1]

    if current_close is None or biggest_close is None:
        return None, "No price data"

    import matplotlib.pyplot as plt

    ratio = current_close / biggest_close
    off_all_time_high_percentage = (ratio - 1) * 100

    if off_all_time_high_percentage < -10:
        print(
            f"{data[0]['symbol']} is off its all time high by {off_all_time_high_percentage:.1f}%"
        )
        return off_all_time_high_percentage, "Off all time high is less than -10%"

    print(f"{ticker} is off its all time high by {off_all_time_high_percentage:.1f}%")

    return off_all_time_high_percentage, "Success"


def ytd_return(ticker, data):
    data = data["data"]["eod"]
    current_close = data[0]["adj_close"]
    current_date = data[0]["date"]
    today = datetime.now()

    current_date = strip_date(current_date)

    if current_date < today - timedelta(days=30):
        return None, "Data stopped more than 30 days ago"

    one_year_ago = current_date - timedelta(days=365)

    year_ago_close = None
    for d in data:
        date = d["date"]
        date = strip_date(date)
        if date < one_year_ago:
            year_ago_close = d["adj_close"]
            break

    if not year_ago_close:
        print(f"{ticker} has no data before one year ago")
        return None, "No data before one year ago"

    ytd_return_percentage = ((current_close / year_ago_close) - 1) * 100

    if ytd_return_percentage < 30:
        print(
            f"{ticker} has a YTD return of {ytd_return_percentage:.1f}% - YTD return is less than 30%"
        )
        return ytd_return_percentage, "YTD return is less than 30%"

    print(f"{ticker} has a YTD return of {ytd_return_percentage:.1f}%")

    return ytd_return_percentage, "Success"


def yearly_return(ticker, data):
    current_date = strip_date(data[0]["date"])
    current_close = data[0]["adj_close"]
    dates = [current_date - timedelta(days=365 * (i + 1)) for i in range(3)]

    returns = []
    prev_close = current_close

    for target_date in dates:
        year_ago_close = None
        for d in data:
            if strip_date(d["date"]) < target_date:
                year_ago_close = d["adj_close"]
                break

        if year_ago_close is None:
            print(f"{ticker} has no data before three years ago")
            return None, "No data before three years ago"

        year_return = ((prev_close / year_ago_close) - 1) * 100
        returns.append(year_return)
        prev_close = year_ago_close

    str_returns = ", ".join([f"{round(r, 1)}%" for r in returns])
    if not all([value > 20 for value in returns]):
        print(
            f"{ticker} has yearly returns of {str_returns} - Yearly return is less than 20%"
        )
        return returns, "Yearly return is less than 20%"

    print(f"{ticker} has yearly returns of {str_returns}")
    return returns, "Success"


def has_five_years_of_data(ticker, exchange, limit=1000):
    try:
        data = get_eod_data(ticker, exchange, limit)
        count = data["pagination"]["total"]
        if count < limit:
            print(f"{ticker} has not enough data to calculate five year return")
            return False, data
        print(f"{ticker} has enough data to calculate five year return")
        return True, data
    except:
        print(f"{ticker} has no data to calculate five year return")
        return False, None


def five_year_return(
    ticker,
    exchange,
    data,
):
    data = data["data"]["eod"]
    current_close = data[0]["adj_close"]
    current_date = data[0]["date"]
    today = datetime.now()

    current_date = strip_date(current_date)

    if current_date < today - timedelta(days=30):
        print(f"{ticker} has no data in the last 30 days")
        return None, "Data stopped more than 30 days ago"

    min_data_points = 5 * 52 * 5  # 5 years of trading days
    if len(data) < min_data_points:
        # We need to calculate the offset and the number of days to go back
        number_of_days_needed = min_data_points - len(data)
        old_data = get_eod_data(ticker, exchange, number_of_days_needed, len(data))
        if old_data["pagination"]["total"] < number_of_days_needed:
            print(f"{ticker} has not enough data to calculate five year return")
            return None, "Not enough data"
        # Combine old and new data, avoiding duplicates
        data = data + old_data["data"]["eod"]

    five_yr_close = data[min_data_points - 1]["adj_close"]
    five_yr_return = ((current_close / five_yr_close) - 1) * 100

    if five_yr_return < 200:
        print(
            f"{ticker} has a five year return of {five_yr_return:.1f}% - Five year return is less than 200%"
        )
        return five_yr_return, "Five year return is less than 200%"

    print(f"{ticker} has a five year return of {five_yr_return:.1f}%")

    return five_yr_return, "Success"


def calculate_sharpe_ratio(data):
    # Expecting the same payload as other functions: { "data": { "eod": [...] } }
    eod = data["data"]["eod"]
    # Use adjusted close when available; fall back to close
    prices = [
        d.get("adj_close") or d.get("close")
        for d in reversed(eod)
        if d.get("adj_close") is not None or d.get("close") is not None
    ]
    if len(prices) < 2:
        return None, "Not enough price data"

    # Daily returns
    pct_changes = [
        (prices[i] - prices[i - 1]) / prices[i - 1] for i in range(1, len(prices))
    ]
    if len(pct_changes) == 0:
        return None, "Not enough return data"

    # Annual risk-free rate ~5% → daily
    risk_free_rate = 0.05 / 252
    std = np.std(pct_changes)
    if std == 0:
        return None, "Zero volatility"

    sharpe_ratio = (np.mean(pct_changes) - risk_free_rate) / std
    sharpe_ratio *= np.sqrt(len(pct_changes))
    return sharpe_ratio, "Success"


# Backwards-compatible wrapper if this misspelled function is called elsewhere
def claculate_sharpe_ratio(ticker, exchange, data):
    current_date = (
        strip_date(data["data"]["eod"][0]["date"])
        if data and data.get("data", {}).get("eod")
        else None
    )
    if current_date and current_date < datetime.now() - timedelta(days=30):
        return None, "Data stopped more than 30 days ago"
    return calculate_sharpe_ratio(data)
