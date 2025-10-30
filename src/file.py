import json
import math
from datetime import datetime, timedelta

weeks_of_data = 5
weeks_in_year = 52
weeks_in_5_years = weeks_in_year * 5

def read_ticker_csv(file_path):
    tickers = []
    with open(file_path, "r") as file:
        for line in file.readlines()[1:]:
            line_items = line.split(",")
            tickers.append({
                "ticker": line_items[0].replace("\n", ""),
                "exchange": line_items[1]
            })
    return tickers


def save_bad_ticker_to_json(ticker, exchange, reason, count):
    with open("data/bad_tickers.json", "r") as file:
        bad_tickers = json.load(file)

    current_date = datetime.now()
    end_date = None
    if count:
        weeks_of_data = math.floor(count / 5)
        end_date = current_date + timedelta(weeks=weeks_of_data)
        end_date = end_date.strftime("%Y-%m-%d")

    elif reason == "Too far off all time high":
        end_date = current_date + timedelta(days=180)
        end_date = end_date.strftime("%Y-%m-%d")

    elif reason == "YTD return less than 30%":
        end_date = current_date + timedelta(days=180)
        end_date = end_date.strftime("%Y-%m-%d")

    bad_tickers["tickers"].append({
        "ticker": ticker,
        "exchange": exchange,
        "reason": reason,
        "end_date": end_date if end_date else None
    })

    with open("data/bad_tickers.json", "w") as file:
        json.dump(bad_tickers, file, indent=4)


def save_good_ticker_to_json(ticker, exchange, stats):
    with open("data/good_tickers.json", "r") as file:
        good_tickers = json.load(file)

    end_date = datetime.now() + timedelta(days=30)

    good_tickers["tickers"].append({
        "ticker": ticker,
        "exchange": exchange,
        "stats": stats,
        "date": datetime.now().strftime("%Y-%m-%d"),
        "end_date": end_date.strftime("%Y-%m-%d")
    })

    with open("data/good_tickers.json", "w") as file:
        json.dump(good_tickers, file, indent=4)