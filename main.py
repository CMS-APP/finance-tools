from src.file import (
    read_ticker_csv,
    save_bad_ticker_to_json,
    save_good_ticker_to_json,
    read_ticker_json,
)
from src.data import (
    has_ticker_been_checked,
    has_five_years_of_data,
    off_all_time_high,
    ytd_return,
    yearly_return,
    five_year_return,
)
from src.api import get_eod_data
from src.plot import plot_stock
from src.email import email_html, default_email_service
import math

exchanges_to_check = [
    "XNYS",
    "XNAS",
    "XHKG",
    "XLON",
    "XSHG",
    "XSHE",
    "XHKG",
    "XETR",
    "XFRA",
    "XETRA",
    "XTKS",
    "XJPX",
]

days_in_year = 5 * 52
days_in_5_years = days_in_year * 5
days_in_6_months = 5 * 4 * 6
days_in_4_months = 5 * 4 * 4
days_in_2_months = 5 * 4 * 3
stop_index = 1000


def check_exchange(ticker):
    return ticker["exchange"] in exchanges_to_check


def main():
    print(f"{'='*50}\nStarting stock analysis\n{'='*50}")
    print(f"Checking SP500 off all time high...")
    sp500_data = get_eod_data("^SPX", "XCBO")
    sp500_off_all_time_high, reason = off_all_time_high("^SPX", sp500_data)

    tickers = read_ticker_csv("data/tickers.csv")
    tickers = [ticker for ticker in tickers if check_exchange(ticker)]

    count = 0
    total_checked = 0
    for ticker in tickers:
        lines = 0
        if not check_exchange(ticker):
            continue

        if count > 1 and count % stop_index == 0:
            if input("Press Enter to continue: ") == "q":
                break

        t, e = ticker["ticker"], ticker["exchange"]
        files = ["bad_tickers.json", "good_tickers.json"]
        total_checked += 1
        if any(has_ticker_been_checked(t, e, file) for file in files):
            continue

        count += 1
        print(
            f"\n{'='*50}\n{t} - {e} - {total_checked/len(tickers):.2%} complete ({total_checked}/{len(tickers)})\n{'-'*50} "
        )

        # If the ticker doesn't have five years of data, save it to the incomplete tickers file
        has_five_years, data = has_five_years_of_data(t, e)
        if not has_five_years:
            remaining_days = None
            if data and data.get("pagination", {}).get("total"):
                days_of_data = data["pagination"]["total"]
                remaining_days = days_in_5_years - days_of_data

            save_bad_ticker_to_json(t, e, "Not enough data", remaining_days)
            continue

        # If the ticker has five years of data, check if it's off its all time high
        off_all_time_high_percentage, reason = off_all_time_high(t, data)
        if reason != "Success":
            if reason == "Off all time high is less than -10%":
                save_bad_ticker_to_json(t, e, reason, days_in_6_months)
            else:
                save_bad_ticker_to_json(t, e, reason, None)
            continue

        ytd_return_percentage, reason = ytd_return(t, data)
        if reason != "Success":
            save_bad_ticker_to_json(
                t,
                e,
                reason,
                days_in_6_months if ytd_return_percentage is not None else None,
            )
            continue

        yearly_return_values, reason = yearly_return(t, data["data"]["eod"])
        if reason != "Success":
            save_bad_ticker_to_json(t, e, reason, days_in_4_months)
            continue

        # Check if 5 year return is greater than 200%
        five_year_return_value, reason = five_year_return(t, e, data)
        if reason != "Success":
            save_bad_ticker_to_json(t, e, reason, days_in_2_months)
            continue

        stats = {
            "off_all_time_high": off_all_time_high_percentage,
            "ytd_return": ytd_return_percentage,
            "yearly_return": yearly_return_values,
            "five_year_return": five_year_return_value,
        }

        print(f"{t} is valid - saving to good tickers...")
        save_good_ticker_to_json(t, e, stats)


def main2():
    good_tickers = read_ticker_json("data/good_tickers.json")
    print(f"Total good tickers: {len(good_tickers['tickers'])}")

    # Sort the tickers by name
    good_tickers["tickers"].sort(key=lambda x: x["ticker"])

    html = email_html(good_tickers["tickers"])
    default_email_service(html, testing=True)


if __name__ == "__main__":
    main()
