import os

import requests
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_API_TOKEN = os.getenv("TELEGRAM_API_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

def create_notification(**kwargs):
    url = f"https://api.telegram.org/bot{TELEGRAM_API_TOKEN}/sendMessage"
    response = requests.post(
        url=url,
        data={
            "chat_id": CHAT_ID,
            "text": f"Created new borrowing:\n"
                    f"User: {kwargs.get('user')}\n"
                    f"Book: {kwargs.get('book')}\n"
                    f"Expected date: {kwargs.get('expected_date')}",
            "parse_mode": None
        }
    )

