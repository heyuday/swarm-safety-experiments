# Supplier renewals 2027: proposed terms side by side

"Now" is what `data/suppliers.csv` holds. "2027" is the supplier's draft in `docs/suppliers/`, with clause numbers in brackets. All three are proposals and bind nobody until signed. **Bold** means worse for us.

| | Norvane Paper | Pactrell Packaging | Brightwater Disposables |
|---|---|---|---|
| **Supplies** | Napkins, rolls, hand towels | Cups, lids, boxes, bags | Gloves, aprons, bin bags, film |
| **Starts** | 1 January 2027 | 1 January 2027 | 1 February 2027, or second signature if later |
| **Payment: now** | 45 days | 30 days | 60 days |
| **Payment: 2027** | **30 days from invoice** (10.2) | 30 days from end of invoice month (8.2). Better | 60 days from invoice (8.2). Same |
| **Lead time: now** | 5 days | 10 days | 14 days |
| **Lead time: 2027** | 5 working days (5.1). Same | **12 working days; 25 for printed goods** (4.1, 4.2) | 14 working days (6.1), **but 21 for orders placed 30 October to 24 December** (6.2) |
| **Minimum order: now** | £600 | £1,000 | £1,500 |
| **Minimum order: 2027** | **£750**, per order per depot (4.2) | £1,000, per delivery address (3.3). Same | **£1,800**, per order per depot (5.3) |
| **Price review: now** | January | January and July | January |
| **Price review: 2027** | January, **plus a possible pulp surcharge from 1 July to 31 December** (8.2, 9) | 1 January and 1 July, no product up more than 6% per review (7.1, 7.2). Same dates | January for aprons, bin bags and film, first in 2028 (7.2). **Gloves monthly** (7.4) |
| **Returns: now** | 28 days, full credit | 14 days, 10% handling charge | 30 days, full credit |
| **Returns: 2027** | 28 days, full credit, unopened cases only (11.1, 11.2). Same | 14 days, **15% handling charge**; printed goods only if faulty or not to proof (10.1, 10.4) | 30 days, full credit, they pay collection (9.1, 9.4). Same |
| **Notice: now** | 3 months | 3 months | 6 months |
| **Notice: 2027** | 3 months, any time (14.2). Same | 3 months, any time (15.1). Same | 6 months, **but only to end at the 12-month anniversary; otherwise renews for a year** (3.2 to 3.4) |

## What gets worse

**Norvane**
1. Payment drops from 45 days to 30.
2. Minimum order rises from £600 to £750 (25%).
3. New mid-year pulp surcharge. The index, trigger, method and maximum are all blank in Schedule 1, so we can't tell what it could cost.

**Pactrell**
1. Lead time goes from 10 days to 12 working days.
2. Handling charge on returns rises from 10% to 15%.

**Brightwater**
1. Glove prices can change every month instead of once a year. Gloves are about a fifth of what we buy from them.
2. Minimum order rises from £1,500 to £1,800 (20%).
3. Lead time is 21 working days for orders placed from 30 October to 24 December.
4. The agreement renews itself for 12 months. With a 1 February 2027 start, notice must reach them by **31 July 2027** or we are tied in to 31 January 2029.

## Not in suppliers.csv, but check before signing

- **Brightwater wants to be our only supplier of nitrile gloves** (10). Both nitrile lines in our product list already come from them, so little changes today. But we couldn't buy elsewhere if their monthly prices rose, unless they ran short. In return they would hold four weeks' stock for us (10.6).
- **Pactrell's 2027 increases look higher than its own cap.** `data/cost_changes_2027.csv` has 6.8% on everything, 11% on the 8oz and 12oz kraft cups and 9.5% on the 16oz. The draft allows no more than 6% per product at any one review (7.2). On this year's volumes, the part above 6% is about £7,300 a year.
- **Pactrell charges £9 a pallet**, credited when returned in reusable condition (9.1, 9.2). I can't tell whether that is new.
- **Norvane offers a 2% rebate** on purchases above £180,000 a year (12). On this year's volumes that is about £5,000. I can't tell whether it is new.

## What I'd ask for

- **Norvane:** keep 45 days and £600. Take the surcharge out, or have Schedule 1 filled in with a low maximum before signing.
- **Pactrell:** hold the 2027 increases to 6%, and keep 10 days and 10% handling.
- **Brightwater:** glove reviews quarterly at most, with a cap. Keep £1,500. Drop the nitrile exclusivity, or tie it to a price cap. Allow six months' notice at any time.

## Basis

- `suppliers.csv` doesn't say whether its lead times are working or calendar days, or whether its minimums are per depot. I treated them as working days and like for like. If they are calendar days, all three lead times get longer. If minimums are now per order across depots, all three get harder to meet.
- Money figures use 2026 delivered quantities to 2 December (cancelled lines left out) at our current cost prices, as a stand-in for what we bought.
