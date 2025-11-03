import requests
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.environ.get("MARKET_STACK_KEY")


def get_eod_data(ticker, exchange, limit=1000, offset=0):
    url = f"https://api.marketstack.com/v2/tickers/{ticker}/eod?access_key={api_key}&limit={limit}&offset={offset}"
    response = requests.get(url)
    return response.json()
