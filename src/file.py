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
            tickers.append(
                {"ticker": line_items[0].replace("\n", ""), "exchange": line_items[1]}
            )
    return tickers


def read_ticker_json(file_path):
    with open(file_path, "r") as file:
        return json.load(file)


def save_bad_ticker_to_json(ticker, exchange, reason, count):
    with open("data/bad_tickers.json", "r") as file:
        bad_tickers = json.load(file)

    # Check if ticker exists in good_tickers.json and remove it
    try:
        with open("data/good_tickers.json", "r") as file:
            good_tickers = json.load(file)
        original_count = len(good_tickers["tickers"])
        good_tickers["tickers"] = [
            t
            for t in good_tickers["tickers"]
            if not (t["ticker"] == ticker and t["exchange"] == exchange)
        ]
        # Only write if we actually removed a ticker
        if len(good_tickers["tickers"]) < original_count:
            with open("data/good_tickers.json", "w") as file:
                json.dump(good_tickers, file, indent=4)
    except FileNotFoundError:
        pass
    except Exception as e:
        print(f"Error removing ticker from good_tickers.json: {e}")

    # Check if ticker already exists in bad_tickers.json and remove it to rewrite
    bad_tickers["tickers"] = [
        t
        for t in bad_tickers["tickers"]
        if not (t["ticker"] == ticker and t["exchange"] == exchange)
    ]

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

    bad_tickers["tickers"].append(
        {
            "ticker": ticker,
            "exchange": exchange,
            "reason": reason,
            "end_date": end_date if end_date else None,
        }
    )

    with open("data/bad_tickers.json", "w") as file:
        json.dump(bad_tickers, file, indent=4)


def save_good_ticker_to_json(ticker, exchange, stats):
    with open("data/good_tickers.json", "r") as file:
        good_tickers = json.load(file)

    # Check if ticker exists in bad_tickers.json and remove it
    try:
        with open("data/bad_tickers.json", "r") as file:
            bad_tickers = json.load(file)
        original_count = len(bad_tickers["tickers"])
        bad_tickers["tickers"] = [
            t
            for t in bad_tickers["tickers"]
            if not (t["ticker"] == ticker and t["exchange"] == exchange)
        ]
        # Only write if we actually removed a ticker
        if len(bad_tickers["tickers"]) < original_count:
            with open("data/bad_tickers.json", "w") as file:
                json.dump(bad_tickers, file, indent=4)
    except FileNotFoundError:
        pass
    except Exception as e:
        print(f"Error removing ticker from bad_tickers.json: {e}")

    # Check if ticker already exists in good_tickers.json and remove it to rewrite
    good_tickers["tickers"] = [
        t
        for t in good_tickers["tickers"]
        if not (t["ticker"] == ticker and t["exchange"] == exchange)
    ]

    end_date = datetime.now() + timedelta(days=30)

    good_tickers["tickers"].append(
        {
            "ticker": ticker,
            "exchange": exchange,
            "stats": stats,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "end_date": end_date.strftime("%Y-%m-%d"),
        }
    )

    with open("data/good_tickers.json", "w") as file:
        json.dump(good_tickers, file, indent=4)
