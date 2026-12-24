"""Command line for the office: python -m hiredesk.cli shop.json <command>."""
import argparse
import datetime as dt
import sys

from . import reports
from .dates import parse_date
from .desk import HireDesk
from .exports import write_customers, write_invoices, write_items
from .money import format_pence
from .payments import ageing, statement, statement_text
from .pricing import describe_mix
from .store import load
from .text import plural, table


def build_parser():
    parser = argparse.ArgumentParser(prog="hiredesk", description="Look things up in a shop file.")
    parser.add_argument("file", help="the shop file (JSON)")
    sub = parser.add_subparsers(dest="command", required=True)

    find = sub.add_parser("find", help="search the catalogue")
    find.add_argument("words", nargs="+")

    price = sub.add_parser("quote", help="price an item for a period")
    price.add_argument("sku")
    price.add_argument("start", type=parse_date)
    price.add_argument("end", type=parse_date)
    price.add_argument("--qty", type=int, default=1)
    price.add_argument("--customer")
    price.add_argument("--waiver", action="store_true")

    account = sub.add_parser("statement", help="statement of a customer")
    account.add_argument("customer")
    account.add_argument("--from", dest="start", type=parse_date, default=dt.date(2000, 1, 1))
    account.add_argument("--to", dest="end", type=parse_date, default=dt.date(2100, 1, 1))

    old = sub.add_parser("ageing", help="open amounts by age")
    old.add_argument("customer")
    old.add_argument("--today", type=parse_date, default=None)

    use = sub.add_parser("utilisation", help="how much of the stock was out")
    use.add_argument("start", type=parse_date)
    use.add_argument("end", type=parse_date)

    sub.add_parser("revenue", help="revenue per month")

    export = sub.add_parser("export", help="CSV to standard output")
    export.add_argument("what", choices=["items", "customers", "invoices"])
    return parser


def run(args, desk):
    """The text a command prints."""
    if args.command == "find":
        rows = [(i.sku, i.name, format_pence(i.day_rate), format_pence(i.week_rate)) for i in desk.catalogue.find(" ".join(args.words))]
        return table(["SKU", "Item", "Day", "Week"], rows, "llrr") if rows else "Nothing found."
    if args.command == "quote":
        price, free = desk.quote(args.sku, args.start, args.end, args.qty, args.customer, args.waiver)
        lines = [f"{args.qty} x {desk.catalogue.get(args.sku).name}, {plural(price.days, 'day')} ({describe_mix(price.mix)})",
                 f"Hire      {format_pence(price.charge)}"]
        if price.discount:
            lines.append(f"Discount  {format_pence(-price.discount)}")
        if price.waiver:
            lines.append(f"Waiver    {format_pence(price.waiver)}")
        lines += [f"Nett      {format_pence(price.nett)}", f"Deposit   {format_pence(price.deposit)}", f"{plural(max(free, 0), 'unit')} free in this period"]
        return "\n".join(lines)
    if args.command == "statement":
        invoices = desk.invoices.for_customer(args.customer)
        payments = [p for p in desk.payments if p.customer == args.customer]
        return statement_text(desk.customers[args.customer], statement(invoices, payments, args.start, args.end))
    if args.command == "ageing":
        invoices = desk.invoices.for_customer(args.customer)
        payments = [p for p in desk.payments if p.customer == args.customer]
        buckets = ageing(invoices, payments, args.today or dt.date.today())
        return table(["Overdue", "Amount"], [(name, format_pence(amount)) for name, amount in buckets.items()], "lr")
    if args.command == "utilisation":
        return reports.utilisation_text(desk.catalogue, reports.utilisation(desk.catalogue, desk.ledger, desk.calendar, args.start, args.end))
    if args.command == "revenue":
        return reports.revenue_text(reports.revenue_by_month(desk.invoices))
    writer = {"items": lambda: write_items(desk.catalogue), "customers": lambda: write_customers(desk.customers.values()), "invoices": lambda: write_invoices(desk.invoices)}
    return writer[args.what]().rstrip("\n")


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        print(run(args, load(HireDesk(), args.file)))
    except (KeyError, ValueError, OSError) as error:
        print(f"hiredesk: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
