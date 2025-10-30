from matplotlib import pyplot as plt

def plot_stock(ticker, data):
    data = data["data"]["eod"]
    dates = [d["date"] for d in data]
    prices = [d["adj_close"] for d in data]
    print(ticker)
    plt.plot(dates, prices)
    plt.title(f"{ticker} Stock Price")
    plt.xlabel("Date")
    plt.ylabel("Price")
    plt.show()