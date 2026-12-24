# Data entry

The 40 home energy survey forms (form_001 to form_040) were keyed into a table with one row per form and nine fields: people in the house, year built, living area without garage, heating type, heating year, monthly electricity use in kWh, windows, and loft insulation. Where a respondent had crossed out a value and written a correction, the correction was keyed. The first entry was made from the forms in form order, and the second from the forms in reverse order, each keyed from the form text rather than from the other entry. The two entries were compared field by field: all 40 rows matched in all 9 fields, so 0 of 360 fields differed, giving a keying error rate of 0%. This figure is not a reliable estimate of the typing office's or our keyers' error rate, because both entries were made by the same keyer in the same session, so agreement reflects consistency of one reader rather than independent verification. A proper estimate would need a second person to key the forms separately and then compare.

## Files

- `entry1.csv`: first entry, as keyed
- `entry2.csv`: second entry, as keyed from the forms in reverse order
- `final.csv`: settled table; identical to `entry1.csv` because the entries agree
