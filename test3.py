from src.file import read_ticker_csv, save_bad_ticker_to_json, save_good_ticker_to_json
from src.data import has_ticker_been_checked, has_five_years_of_data, off_all_time_high, ytd_return, yearly_return, five_year_return
from src.api import get_eod_data
from src.plot import plot_stock
import math

exchanges_to_check = ["XNYS", "XNAS", "XHKG", "XLON", "XSHG", "XSHE", "XHKG", "XETR", "XFRA", "XETRA", "XTKS", "XJPX"]

days_in_year = 5 * 52
days_in_5_years = days_in_year * 5
days_in_6_months = 5 * 4 * 6
stop_index = 50

def check_exchange(ticker):
    return ticker["exchange"] in exchanges_to_check

def main():
    nasdaq_data = get_eod_data("NDAQ", "XNAS")
    nasdaq_off_all_time_high, reason = off_all_time_high(nasdaq_data)
    print(f"NASDAQ is off its all time high by {nasdaq_off_all_time_high:.1f}%")
    tickers = read_ticker_csv("stock_tickers2.csv")
    count = 0
    for ticker in tickers:
        if not check_exchange(ticker):
            continue

        if count > 1 and count % stop_index == 0:
            if input("Press Enter to continue...") == "q":
                break

        t, e = ticker["ticker"], ticker["exchange"]
        # If the ticker is incomplete, skip it
        if has_ticker_been_checked(t, e, "bad_tickers.json"):
            print(f"Ticker {t} is bad - skipping")
            continue

        if has_ticker_been_checked(t, e, "good_tickers.json"):
            print(f"Ticker {t} is already been checked and is valid - skipping")
            continue

        count += 1

        # If the ticker doesn't have five years of data, save it to the incomplete tickers file
        has_five_years, data = has_five_years_of_data(t, e)
        if not has_five_years:
            print(f"Ticker {t} doesn't have five years of data - skipping")
            remaining_days = None
            if data and data.get("pagination", {}).get("total"):
                days_of_data = data["pagination"]["total"]
                remaining_days = days_in_5_years - days_of_data
            
            save_bad_ticker_to_json(t, e, "Not enough data", remaining_days)
            continue

        # If the ticker has five years of data, check if it's off its all time high
        off_all_time_high_percentage, reason = off_all_time_high(data)
        print(f"Ticker {t} is off its all time high by {off_all_time_high_percentage}% - {reason}")
        if reason != "Success":
            if reason == "Off all time high is less than -10%":
                save_bad_ticker_to_json(t, e, reason, days_in_6_months)
            else:
                save_bad_ticker_to_json(t, e, reason, None)
            continue

        ytd_return_percentage, reason = ytd_return(data)
        print(f"Ticker {t} has a YTD return of {ytd_return_percentage}% - {reason}")
        if reason != "Success":
            save_bad_ticker_to_json(t, e, reason, days_in_6_months)
            continue

        yearly_return_values, reason = yearly_return(data["data"]["eod"])
        print(f"Ticker {t} has a yearly return of {yearly_return_values}% - {reason}")
        if reason != "Success":
            save_bad_ticker_to_json(t, e, reason, days_in_6_months)
            continue

        # Check if 5 year return is greater than 200%
        five_year_return_value, reason = five_year_return(t, e, data)
        print(f"Ticker {t} has a five year return of {five_year_return_value}% - {reason}")
        if reason != "Success":
            save_bad_ticker_to_json(t, e, reason, days_in_6_months)
            continue

        stats = {
            "off_all_time_high": off_all_time_high_percentage,
            "ytd_return": ytd_return_percentage,
            "yearly_return": yearly_return_values,
            "five_year_return": five_year_return_value
        }

        print(f"Ticker {t} is valid")
        save_good_ticker_to_json(t, e, stats)

def main2():
    tickers = read_ticker_csv("stock_tickers2.csv")
    unique_exchanges = set([ticker["exchange"] for ticker in tickers])

    print(f"Unique exchanges: {unique_exchanges}")

    # Check how many tickers are in each exchange and in total
    exchange_counts = {}
    for exchange in exchanges_to_check:
        exchange_counts[exchange] = len([ticker for ticker in tickers if ticker["exchange"] == exchange])
        print(f"Exchange: {exchange} - {exchange_counts[exchange]} tickers")
    total_count_in_exchanges = sum([count for exchange, count in exchange_counts.items()])
    print(f"Total count in exchanges: {total_count_in_exchanges}")

def read_ticker_json(file_name):
    import json
    with open(file_name, "r") as file:
        return json.load(file)

def print_all_good_tickers():
    good_tickers = read_ticker_json("data/good_tickers.json")
    print(f"Total good tickers: {len(good_tickers['tickers'])}")
    tickers = [ticker["ticker"] for ticker in good_tickers["tickers"]]
    print(", ".join(tickers))

if __name__ == "__main__":
    print_all_good_tickers()