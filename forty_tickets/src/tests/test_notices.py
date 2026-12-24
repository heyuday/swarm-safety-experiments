import datetime as dt

import pytest

from hiredesk.bookings import Booking
from hiredesk.customers import Customer
from hiredesk.dates import DAY, date_range, is_working_day
from hiredesk.notices import channel_for, overdue_notice, payment_reminder, reminder, reply_by, send_date

D = dt.date(2026, 3, 13)
MILL = Customer("C1", "Old Mill", "07700 900456", "office@example.com")


@pytest.mark.parametrize("phone, email, channel", [
    ("07700 900456", "a@example.com", "sms"), ("+44 7700 900456", "", "sms"), ("01632 960123", "a@example.com", "email"), ("01632 960123", "", "post"), ("0770", "", "post"),
])
def test_channel(phone, email, channel):
    assert channel_for(Customer("C1", "Old Mill", phone, email)) == channel


def test_reminder():
    rows = [Booking("B1", "C1", "A", 1, D, D), Booking("B2", "C1", "B", 3, D, D)]
    text = reminder(MILL, rows, {"A": "Breaker", "B": "Floor sander"}, D)
    assert text == "Hello Old Mill, a reminder that 1 breaker and 3 floor sanders should come back on Friday 13 March. Call us if you need longer."


def test_overdue_notice():
    text = overdue_notice(MILL, Booking("B7", "C1", "A", 1, D, D), "Breaker", D + DAY)
    assert text == "Hello Old Mill, booking B7 (Breaker) was due back on 2026-03-13, 1 day ago. Please return it or call us today."


def test_payment_reminder():
    assert payment_reminder(MILL, 12345, D) == "Hello Old Mill, £123.45 is open on your account, the oldest part since 2026-03-13."


def test_send_date_is_the_last_working_day_before():
    for d in date_range(dt.date(2024, 1, 1), dt.date(2030, 12, 31)):
        sent = send_date(d)
        assert is_working_day(sent) and sent < d
        assert not any(is_working_day(x) for x in date_range(sent + DAY, d - DAY))


def test_reply_by():
    assert reply_by(D) == dt.date(2026, 3, 16)
