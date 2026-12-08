# Updating for a New Tax Year

Paths below are relative to `plugins/tax-intake-organizer-ca/skills/tax-intake-organizer-ca/`
unless they start with `dev/` or `docs/`.

Each tax year is one JSON file for federal values and one per province. A routine update
needs no code changes.

1. Copy `config/federal/<last year>.json` to `config/federal/<new year>.json`.
2. Update `tax_year`, `filing_deadline` (April 30; the next business day if it falls on a
   weekend), `self_employed_filing_deadline` (June 15, same rule), `rrsp_deadline` (60
   days after December 31, moved to the next business day; the CRA publishes it) and `estimated_payment_due_dates` (instalments: March 15, June 15,
   September 15, December 15 of the tax year).
3. Update every entry in `values` and set `status`:
   - `verified`: checked against the named CRA or Finance Canada page
   - `statutory`: fixed in the Income Tax Act or a budget bill, not indexed (check
     whether a new budget changed it)
   - `verify`: not yet confirmed. These show red on the Limits sheet.
   Main sources: the CRA's "Indexation adjustment for personal income tax and benefit
   amounts" page (each November: brackets, basic personal amount, age amount, caregiver,
   disability, medical threshold, Canada employment amount, CWB, OAS recovery, CCB) and
   "MP, DB, RRSP, DPSP, ALDA, TFSA limits, YMPE and the YAMPE" (RRSP, TFSA, YMPE). The
   federal budget (spring, sometimes fall) for new or ended credits.
4. Review `notes` and `structure/` for credits that started or ended. Watch the
   personal support workers credit (2026 to 2030), the home accessibility / medical
   overlap rule (from 2026), and the GST/HST credit (renamed the Canada Groceries and
   Essentials Benefit, with a 25% increase from July 2026 for five years).
5. If a law adds a new situation (a new credit, a new slip), add a screening question,
   fields, and a checklist row in `structure/` (`screening.json`, `sheets.json`,
   `documents.json` with its `folder` and `match` keywords). Keep the preparer plugin's
   `structure/email-intake.json` in step when a new slip appears.
6. Repeat for each province module (`config/provinces/<PR>/<new year>.json`). For
   Ontario: brackets and the basic personal amount are indexed (the $150,000 and
   $220,000 thresholds are not); surtax thresholds are indexed; the Ontario Health
   Premium is not. Check the Ontario budget (spring) and Fall Economic Statement for
   changes to the Trillium Benefit (OEPTC, NOEC, sales tax credit), CARE, LIFT and the
   seniors' credits. Sources: CRA Form ON428 and ON-BEN for the year, ontario.ca.
   British Columbia: brackets and credit amounts are frozen at 2026 levels for 2027 to
   2030 (Budget 2026), so check only the renter's credit threshold, the tax reduction
   and any budget changes. Sources: CRA Form BC428 and BC479, gov.bc.ca.
   Alberta: brackets and amounts are indexed by the lesser of 2% and Alberta CPI; from
   2027 the caregiver and infirm dependant amounts merge into one Alberta caregiver
   credit. Sources: CRA Form AB428, alberta.ca personal income tax.
7. Run `python3 dev/format_json.py`, then `python3 dev/run_tests.py`, which lints the
   files, builds a workbook for each province and checks every formula after a
   LibreOffice recalc (the `dev/` folder is a test harness, not part of the skill).
8. Bump the plugin version in `plugins/tax-intake-organizer-ca/.claude-plugin/plugin.json`.
9. Rebuild the Agensi edition with `python3 dev/build_editions.py` and upload the new
   `.zip` (see `agensi/README.md`). It copies the same year files, so there is nothing
   else to update for it.

If a value is referenced in a help text placeholder (`{key}`) or a formula (`Y_key`),
keep the same `key` from year to year. Renaming a key breaks those references; an
unresolved `{key}` shows up literally in the workbook, which makes it easy to spot.

## Adding a province

Create `config/provinces/<PR>/<year>.json` with the same shape as Ontario's:
`province`, `name`, `tax_year`, `values` (keys prefixed with the lower-case code, like
`bc_`), `notes`, `screening` (ids prefixed the same way), `sheets` (inserted before
Payments & Prior Year) and `documents`. Run the tests and add the province to the lists
in `SKILL.md`, `README.md` and `references/workbook-layout.md`. Quebec needs more than a
sheet (the TP-1 return and RL slips); plan it as its own piece of work.
