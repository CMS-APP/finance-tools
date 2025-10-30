
def find_exchange(tickers, ticker):
    for item in tickers:
        if item["ticker"] == ticker:
            return item["exchange"]
    return None