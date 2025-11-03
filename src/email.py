from mailjet_rest import Client
import os
import pandas as pd
from src.file import read_ticker_json


def send_email(email_from, emails_to, subject, html):
    api_key = os.environ["MAILJET_API_KEY"]
    api_secret = os.environ["MAILJET_SECRET_KEY"]
    mailjet = Client(auth=(api_key, api_secret), version="v3.1")

    data = {
        "Messages": [
            {
                "From": {"Email": email_from, "Name": "Stock Info"},
                "To": [{"Email": email} for email in emails_to],
                "Subject": subject,
                "HTMLPart": html,
            }
        ]
    }

    result = mailjet.send.create(data=data)
    print(f"Mailjet response status: {result.status_code}")
    response_data = result.json()
    print(f"Mailjet response: {response_data}")

    if result.status_code != 200:
        raise Exception(f"Failed to send email: {response_data}")

    messages = response_data.get("Messages", [])
    if messages and messages[0].get("Status") == "success":
        print("✅ Email successfully accepted by Mailjet")
    else:
        print("⚠️  Something went wrong:", response_data)

    return result


def add_stock_to_table(ticker, html):
    stats = ticker["stats"]
    yearly_return = ", ".join([f"{round(r, 1)}%" for r in stats["yearly_return"]])

    html += f"""
    <tr>
        <td><b>{ticker["ticker"]}</b></td>
        <td><b>{round(stats["off_all_time_high"], 3)}%</b></td>
        <td><b>{round(stats["five_year_return"], 3)}%</b></td>
        <td><b>{round(stats["ytd_return"], 2)}%</b></td>
        <td><b>{yearly_return}</b></td>
    """

    html += "</tr>"
    return html


def email_html(good_tickers):
    today_date = pd.to_datetime("today")
    # Convert to be DD/MM/YYYY
    today_date = today_date.strftime("%d/%m/%Y")

    html = """
    <html>
    <head>
    <style>
        table {
            font-family: Arial, sans-serif;
            border-collapse: collapse;
            width: 100%;
        }
        th, td {
            border: 1px solid #dddddd;
            text-align: left;
            padding: 8px;
        }
        th {
            background-color: #f2f2f2;
        }
    </style>
    </head>
    <body>
    <h1>Stock Signals Newsletter</h1>
    """

    html += f"""
    <p>Welcome to today's stock signals for: {today_date}</p>

    <table>
        <tr>
            <th>Ticker</th>
            <th>Off All Time High (%)</th>
            <th>Five Year Return (%)</th>
            <th>Year To Date Return (%)</th>
            <th>Yearly Returns (%)</th>
        </tr>
    """

    # Iterate over each ticker to add data rows
    for ticker in good_tickers:
        html = add_stock_to_table(ticker, html)

    html += """
    </table>
    </body>
    </html>
    """
    return html


def get_emails(testing):
    file_path = "data/emails.csv"
    with open(file_path, "r") as file:
        return file.read().splitlines()


def default_email_service(html, testing):
    emails = get_emails(testing)
    email_from = emails[0]
    emails_to = emails[1:]
    subject = "Daily Stock Signals Newsletter"

    print("Sending Email to: ", emails_to)

    if testing:
        # Save HTML to a file
        with open("test_email.html", "w") as file:
            file.write(html)
            file.close()

    send_email(email_from, emails_to, subject, html)


def main():
    good_tickers = read_ticker_json("data/good_tickers.json")
    print(f"Total good tickers: {len(good_tickers['tickers'])}")


if __name__ == "__main__":
    main()
