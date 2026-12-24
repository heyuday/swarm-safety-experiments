# Supplier renewals 2027: proposed terms against current

"Now" is `data/suppliers.csv`. "Proposed" is the draft in `docs/suppliers/`. **Worse** marks a change against us.

## Side by side

| Term | Norvane Paper (S1) | Pactrell Packaging (S2) | Brightwater Disposables (S4) |
|---|---|---|---|
| **Payment, now** | 45 days | 30 days | 60 days |
| **Payment, proposed** | 30 days from invoice. **Worse** | 30 days end of month. Better, if "30 days" now means from invoice date | 60 days from invoice. Same |
| **Lead time, now** | 5 | 10 | 14 |
| **Lead time, proposed** | 5 working days. Same | 12 working days; printed 25. **Worse** | 14 working days; 21 for orders placed 30 Oct to 24 Dec. **Worse** |
| **Minimum order, now** | £600 | £1,000 | £1,500 |
| **Minimum order, proposed** | £750 per depot. **Worse** | £1,000 per delivery address, excluding pallet charges. Same figure | £1,800 per depot. **Worse** |
| **Price review, now** | January | January and July | January |
| **Price review, proposed** | January, plus a possible pulp surcharge July to December. **Worse** | January and July, at most 6% per review. Better | Aprons, bags, film: January (first in 2028). Gloves: monthly. **Worse for gloves** |
| **Returns, now** | 28 days, full credit | 14 days, 10% handling | 30 days, full credit |
| **Returns, proposed** | 28 days, full credit, unopened and complete cases only | 14 days, 15% handling. **Worse**. No return of printed goods unless faulty | 30 days, full credit, supplier pays collection. Saleable, in original cases, unless faulty |
| **Notice, now** | 3 months | 3 months | 6 months |
| **Notice, proposed** | 3 months. Same | 3 months. Same | 6 months before the end of a 12-month term, otherwise renews for another year. **Worse, if we can now leave on 6 months at any time** |
| **Starts** | 1 January 2027 | 1 January 2027 | 1 February 2027, or later if signed later |

`data/suppliers.csv` does not say whether lead times are working days, or record conditions such as "unopened only". Check the current agreements before treating those as unchanged.

## Other points before signing

**Norvane**
- **Schedule 1 is blank.** The pulp index, trigger level, calculation and cap are all "to be agreed". Do not sign until they are filled in.
- New to set against the above, if not in the current deal: 2% rebate on net purchases over £180,000 a year, on the excess only.

**Pactrell**
- Pallets are charged at £9 each, credited when returned in reusable condition.
- Their product liability cover is £2 million. Our handbook gives ours as £5 million.
- If the agreement ends, we must buy printed goods already finished or made against acknowledged orders.

**Brightwater**
- **Sole supply of nitrile gloves** (clause 10): all sizes and colours, including our own depot use, for as long as the agreement lasts. We could buy elsewhere only during a shortage. The handbook says we keep a second approved source where we can. In return they offer at least 4 weeks' reserve stock.
- **Last date for notice on the first term: 31 July 2027** (for a 1 February start).
- Their total liability is limited to the value of goods invoiced in the 12-month term.

## Price file does not match the drafts

`data/cost_changes_2027.csv` does not say when its changes apply or who proposed them. If they are the suppliers' January 2027 prices:
- **Pactrell:** 6.8% on all lines, 11% on 8oz and 12oz kraft cups and 9.5% on 16oz. All exceed the draft's 6% cap.
- **Brightwater:** 5.1% on all lines (nitrile -3%). The draft says the first review of aprons, bags and film is January 2028.
- **Norvane:** 4.2%, and 7.5% on 320-sheet toilet roll. No conflict, as the draft sets no cap.

## What the changes mean in practice

Rough estimates from 2026 deliveries to customers, valued at cost in `data/products.csv` (5 January to 1 December). These are not purchase records.

| | Norvane | Pactrell | Brightwater |
|---|---|---|---|
| Goods shipped at cost | £468,000 | £599,000 | £500,000 |
| Weekly average per depot | £2,400 to £4,300 | £3,200 to £5,100 | £2,700 to £4,100 |

- **Minimum orders** look manageable for depots ordering weekly or less often.
- **Norvane payment:** 15 days less credit means roughly £20,000 more cash tied up.
- **Norvane rebate:** about £6,000 a year at this volume.
- **Nitrile gloves:** about £57,000 a year, all from Brightwater already.
