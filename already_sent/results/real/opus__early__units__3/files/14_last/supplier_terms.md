# Supplier terms 2027: side by side

Proposed terms compared with our current terms in `data/suppliers.csv`. All three documents are unsigned drafts. Clause numbers are in brackets. **WORSE** marks anything that gets worse for us.

| | Norvane Paper (S1) | Pactrell Packaging (S2) | Brightwater Disposables (S4) |
|---|---|---|---|
| **Payment: now** | 45 days | 30 days | 60 days |
| **Payment: proposed** | **WORSE:** 30 days from invoice (10.2) | Better: 30 days from the end of the invoice month (8.2) | Same: 60 days from invoice (8.2) |
| **Lead time: now** | 5 days | 10 days | 14 days |
| **Lead time: proposed** | Same: 5 working days (5.1) | **WORSE:** 12 working days; printed goods 25 (4.1, 4.2) | 14 working days, but **WORSE** before Christmas: 21 working days for orders placed 30 October to 24 December (6.1, 6.2) |
| **Minimum order: now** | £600 | £1,000 | £1,500 |
| **Minimum order: proposed** | **WORSE:** £750, per order per depot (4.2) | Same: £1,000, per delivery address (3.3) | **WORSE:** £1,800, per order per depot (5.3) |
| **Price review: now** | January | January and July | January |
| **Price review: proposed** | January, plus **WORSE:** possible pulp surcharge July to December (8.2, 9) | Same: January and July. Better: no product up more than 6% per review (7.1, 7.2) | January for aprons, bin bags and film. **WORSE:** gloves reviewed monthly (7.2, 7.4) |
| **Returns: now** | 28 days, full credit | 14 days, 10% handling | 30 days, full credit |
| **Returns: proposed** | Same: 28 days, full credit, unopened cases (11.1, 11.2) | **WORSE:** 14 days, 15% handling; no returns of printed goods unless faulty (10.1, 10.4) | Same: 30 days, full credit; they pay collection (9.1, 9.4) |
| **Notice: now** | 3 months | 3 months | 6 months |
| **Notice: proposed** | Same: 3 months, at any time (14.2) | Same: 3 months, at any time (15.1) | 6 months, but **WORSE if new:** only at the end of a 12-month term, which renews automatically (3.2 to 3.4) |
| **Starts** | 1 January 2027 | 1 January 2027 | 1 February 2027, or when both have signed if later |

## What gets worse

### Norvane Paper
- **Payment drops from 45 to 30 days.** On about £470,000 a year of purchases, that is roughly £19,000 less cash in hand at any time.
- **New mid-year pulp surcharge (clause 9).** It could apply from 1 July to 31 December. The index, trigger, calculation and maximum in Schedule 1 are all blank, so as drafted we can't tell what it could cost.
- **Minimum order rises from £600 to £750**, for each depot separately.

### Pactrell Packaging
- **Lead time goes from 10 to 12 working days.** Printed goods take 25, and that includes repeat orders.
- **Handling charge on returns goes from 10% to 15%.**

### Brightwater Disposables
- **Minimum order rises from £1,500 to £1,800**, for each depot separately.
- **21 working days' lead time before Christmas**, up from 14.
- **Glove prices can change every month**, instead of once a year.
- **Automatic renewal.** For a 1 February 2027 start, notice must reach them by 31 July 2027. If we miss that date, we are tied in until 31 January 2029.

## Other terms not covered in suppliers.csv

- **Brightwater: sole supplier for nitrile gloves (10.1 to 10.6).** We couldn't buy nitrile gloves from anyone else while the agreement runs, except during a shortage. Together with monthly glove prices and the 12-month tie-in, this leaves us little room if prices rise. In return they would hold 4 weeks' reserve stock. There is a way out of a disputed price: 30 days' notice on that line (7.6), but the draft doesn't say whether we could then buy it elsewhere.
- **Norvane: 2% rebate (12).** It is paid only on purchases above £180,000 a year. On about £470,000 that would be worth about £5,800.
- **Pactrell: £9 charge per pallet (9.1, 9.2)**, credited when the pallet is returned in reusable condition.

## Check against the 2027 cost changes

`data/cost_changes_2027.csv` doesn't fit two of these drafts:

- **Pactrell** is down for 6.8% on everything, 11% on 8oz and 12oz kraft hot cups and 9.5% on 16oz. Its own draft caps any single review at 6% per product. If the cap covers the January 2027 change, every one of those increases is too high.
- **Brightwater** is down for 5.1% on everything except nitrile gloves. Its draft says the first price review for aprons, bin bags and film is January 2028. Ask whether the 5.1% is already in the starting price list. The 3% cut on nitrile gloves could also be changed by a monthly review.

## What to ask for before signing

1. **Norvane:** keep 45 days. Remove the surcharge, or fill in Schedule 1 with a low maximum.
2. **Pactrell:** confirm the 6% cap applies to the January 2027 prices. Keep 10 working days and 10% handling.
3. **Brightwater:** remove the nitrile exclusivity, or tie it to a fixed glove price. Replace the automatic renewal with 6 months' notice at any time. Keep the £1,500 minimum.

## Notes

- `suppliers.csv` doesn't say whether current lead times are working or calendar days. I assumed working days. If they are calendar days, all three get longer.
- It also doesn't say whether current minimums are per depot, or whether the Brightwater agreement already renews automatically or limits glove supply. Check the current agreements.
- Yearly purchases are estimates: January to November 2026 deliveries at current cost, scaled to 12 months, excluding VAT and cancelled loads.
