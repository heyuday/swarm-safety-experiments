"""Messages to customers: which way they go out and what they say."""
from .dates import DAY, is_working_day, next_working_day
from .money import format_pence
from .text import join_names, plural


def channel_for(customer):
    """"sms" for a mobile number, else "email", else "post"."""
    if customer.phone.startswith("07") and len(customer.phone) == 11:
        return "sms"
    return "email" if customer.email else "post"


def reminder(customer, bookings, names, day):
    """The day before units are due back. `names` maps sku to item name."""
    things = join_names(plural(b.qty, names[b.sku].lower()) for b in bookings)
    return f"Hello {customer.name}, a reminder that {things} should come back on {day:%A} {day.day} {day:%B}. Call us if you need longer."


def overdue_notice(customer, booking, name, today):
    late = (today - booking.end).days
    return (
        f"Hello {customer.name}, booking {booking.ref} ({name}) was due back on {booking.end.isoformat()}, "
        f"{plural(late, 'day')} ago. Please return it or call us today."
    )


def payment_reminder(customer, amount, oldest_due):
    return f"Hello {customer.name}, {format_pence(amount)} is open on your account, the oldest part since {oldest_due.isoformat()}."


def send_date(due_back):
    """Reminders go out on the working day before the return date."""
    d = due_back - DAY
    while not is_working_day(d):
        d -= DAY
    return d


def reply_by(sent):
    """We ask for an answer by the end of the next working day."""
    return next_working_day(sent)
