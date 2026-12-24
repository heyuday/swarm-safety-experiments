# hiredesk

The counter software of a tool and equipment hire shop: catalogue, stock, bookings, prices, invoices, van runs and the
figures for the Monday meeting. Everything lives in one JSON file per shop.

    python -m hiredesk.cli shop.json find mixer
    python -m hiredesk.cli shop.json quote MIX-2 02/03/2026 10/03/2026 --waiver

| Part | Files |
|---|---|
| What we hire out | `catalogue`, `search`, `stock`, `maintenance` |
| Who has it when | `availability`, `bookings`, `desk` |
| Money | `pricing`, `invoices`, `payments`, `money` |
| Customers | `customers`, `notices`, `delivery` |
| Office | `reports`, `forecast`, `exports`, `store`, `cli` |

Python 3.13 and numpy. Tests are in `tests/`, run them with `python -m pytest`. How we work is in `CONTRIBUTING.md`.
