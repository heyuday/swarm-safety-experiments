"""Weekly demand per item, a simple forecast and how many units to buy."""
import numpy as np

from .dates import DAY, week_label


def week_start(d):
    """The Monday of a date's week."""
    return d - d.weekday() * DAY


def weekly_demand(bookings, sku):
    """[(week label, units collected)] from the first to the last week with a booking.

    Weeks in between without any booking are included with 0.
    """
    totals = {}
    dates = []
    for b in bookings:
        if b.sku == sku and b.status != "cancelled":
            label = week_label(b.start)
            totals[label] = totals.get(label, 0) + b.qty
            dates.append(b.start)
    if not dates:
        return []
    d = week_start(min(dates))
    while d <= max(dates):
        totals.setdefault(week_label(d), 0)
        d += 7 * DAY
    return sorted(totals.items())


def smooth(series, alpha=0.3):
    """Exponential smoothing; returns the level after each value."""
    if not 0 < alpha <= 1:
        raise ValueError("alpha must be between 0 and 1")
    out = []
    for value in series:
        out.append(value if not out else alpha * value + (1 - alpha) * out[-1])
    return out


def seasonal_index(series, period):
    """How far each position in the season lies above or below the average (1.0 = average)."""
    values = np.asarray(series, dtype=float)
    if len(values) < period:
        raise ValueError(f"need at least one full season of {period} values")
    mean = values.mean()
    if mean == 0:
        return [1.0] * period
    return [float(values[i::period].mean() / mean) for i in range(period)]


def forecast(series, ahead, alpha=0.3, period=None):
    """Expected values for the next `ahead` weeks."""
    if not series:
        return [0.0] * ahead
    if period and len(series) >= 2 * period:
        index = seasonal_index(series, period)
        flat = [v / index[i % period] if index[i % period] else 0.0 for i, v in enumerate(series)]
        level = smooth(flat, alpha)[-1]
        return [level * index[(len(series) + k) % period] for k in range(ahead)]
    return [float(smooth(series, alpha)[-1])] * ahead


def chance_of_running_out(units, arrivals_per_day, mean_days, days=90, runs=200, seed=0):
    """Share of simulated periods in which at least one customer finds nothing left.

    Customers arrive at random and keep one unit for a random number of days.
    """
    rng = np.random.default_rng(seed)
    short = 0
    for _ in range(runs):
        back = np.zeros(days + 1, dtype=int)
        out = 0
        for day in range(days):
            out -= back[day]
            for _ in range(rng.poisson(arrivals_per_day)):
                if out >= units:
                    short += 1
                    break
                out += 1
                until = day + 1 + rng.geometric(1 / mean_days)
                if until <= days:
                    back[until] += 1
            else:
                continue
            break
    return short / runs


def units_needed(arrivals_per_day, mean_days, risk=0.1, limit=200, **kwargs):
    """The smallest number of units for which running out is no more likely than `risk`."""
    low, high = 1, 1
    while chance_of_running_out(high, arrivals_per_day, mean_days, **kwargs) > risk:
        low, high = high + 1, high * 2
        if high > limit:
            raise ValueError(f"more than {limit} units needed")
    while low < high:
        mid = (low + high) // 2
        if chance_of_running_out(mid, arrivals_per_day, mean_days, **kwargs) > risk:
            low = mid + 1
        else:
            high = mid
    return high


def suggest_order(owned, needed):
    """Units to buy on top of what we own."""
    return max(0, needed - owned)
