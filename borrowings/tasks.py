import datetime
import os

import requests
from celery import shared_task
from dotenv import load_dotenv

from borrowings.models import Borrowing

load_dotenv()
TELEGRAM_API_TOKEN = os.getenv("TELEGRAM_API_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")


@shared_task
def daily_returning_info():
    borrowings = Borrowing.objects.filter(actual_return_date=None, expected_return_date__lte=datetime.date.today())
    if borrowings.count() > 0:
        result = "Today overdue borrowings:\n\n"
        for borrowing in list(borrowings):
            result += (f"User: {borrowing.user.first_name}\n"
                       f"Book: {borrowing.book.title}\n"
                       f"Expected return date: {borrowing.expected_return_date}\n\n")
    else:
        result = "No borrowings overdue today!"

    url = f"https://api.telegram.org/bot{TELEGRAM_API_TOKEN}/sendMessage"
    requests.post(
        url=url,
        data={
            "chat_id": CHAT_ID,
            "text": result,
            "parse_mode": None
        }
    )