"""Service intervals per unit, by calendar days or by hours on the meter."""
import datetime as dt
from dataclasses import dataclass, field


@dataclass
class Plan:
    sku: str
    every_days: int | None = None
    every_hours: float | None = None

    def __post_init__(self):
        if not self.every_days and not self.every_hours:
            raise ValueError(f"{self.sku}: a plan needs days or hours")


@dataclass
class Machine:
    serial: str
    sku: str
    in_service: dt.date
    hours: float = 0.0
    serviced: list = field(default_factory=list)

    @property
    def last_service(self):
        """(date, hours) of the last service, or of the day it came into use."""
        return self.serviced[-1] if self.serviced else (self.in_service, 0.0)


class Workshop:
    def __init__(self, plans=()):
        self._plans = {p.sku: p for p in plans}
        self._machines = {}

    def __iter__(self):
        return iter(self._machines.values())

    def add(self, machine):
        if machine.serial in self._machines:
            raise ValueError(f"serial {machine.serial} is already known")
        self._machines[machine.serial] = machine

    def get(self, serial):
        return self._machines[serial]

    def log_hours(self, serial, hours):
        """Add running hours after a hire."""
        if hours < 0:
            raise ValueError("hours cannot be negative")
        self.get(serial).hours += hours

    def log_service(self, serial, date, hours=None):
        machine = self.get(serial)
        machine.serviced.append((date, machine.hours if hours is None else hours))

    def due_date(self, serial, hours_per_day=2.0):
        """The day the next service is due, going by days and by expected hours."""
        machine = self.get(serial)
        plan = self._plans.get(machine.sku)
        if plan is None:
            return None
        date, hours = machine.last_service
        candidates = []
        if plan.every_days:
            candidates.append(date + dt.timedelta(days=plan.every_days))
        if plan.every_hours and hours_per_day > 0:
            candidates.append(date + dt.timedelta(days=int(plan.every_hours / hours_per_day)))
        return min(candidates) if candidates else None

    def is_due(self, serial, today):
        machine = self.get(serial)
        plan = self._plans.get(machine.sku)
        if plan is None:
            return False
        date, hours = machine.last_service
        by_days = plan.every_days and (today - date).days >= plan.every_days
        by_hours = plan.every_hours and machine.hours - hours >= plan.every_hours
        return bool(by_days or by_hours)

    def due(self, today):
        """Serials that need a service now, longest waiting first."""
        found = [m for m in self if self.is_due(m.serial, today)]
        return [m.serial for m in sorted(found, key=lambda m: (m.last_service[0], m.serial))]
