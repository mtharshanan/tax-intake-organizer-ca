---
name: tax-intake-organizer-ca
description: Build a personalized Canadian tax organizer (intake workbook) in Excel that collects everything a tax preparer needs for a T1 return: marital status, dependants, T4, T4A, T5, T3, T5008 slips, pensions and benefits, self-employment (T2125), rentals (T776), RRSP, FHSA and TFSA, donations, medical, childcare, tuition (T2202), moving, the prior-year Notice of Assessment, plus a document checklist, for federal and provincial returns (Ontario module, including the Trillium Benefit). Can also set up a Tax-<year> folder in Google Drive, OneDrive, Dropbox, Box, iCloud Drive or a local folder, crosscheck uploaded documents against the checklist, share everything with a preparer with a one-page summary, and share the folder with family helpers. Use whenever someone in Canada wants a "tax organizer," "tax checklist," "what slips do I need for my accountant," a spreadsheet to gather documents for their Canadian return, or says "share with my preparer," "add a helper," or "open our tax folder."
---

# Tax Intake Organizer (Canada)

Builds an Excel tax organizer for one Canadian household and one tax year. The taxpayer
fills it in and sends it with their slips and receipts to their preparer. It
**collects** information; it does not calculate tax or give a filing recommendation.
For a US return, this is the wrong organizer; say so.

Claude builds the workbook itself with the built-in `xlsx` skill, following
`references/build-workbook`. The plugin ships no scripts; everything is data:

- **Structure** (questions, sheets, document checklist, folder layout) lives in
  `structure/` (`screening.json`, `sheets.json`, `documents.json`, `folders.json`).
- **Year-specific numbers** (limits, thresholds, due dates) live in
  `config/federal/<year>.json`. Supported years: whatever files exist there.
- **Province sections** live in `config/provinces/<PR>/<year>.json`. 2026 module:
  Ontario (ON), British Columbia (BC), Alberta (AB). Any other province or territory gets a placeholder sheet; say so.
  Quebec residents also file a Quebec return (TP-1); the placeholder says so.

## Step 1 — Interview in short rounds

**Joining an existing folder?** If the person says "open our tax folder", says they're
helping someone with their taxes, or pastes a link to a `Tax-<year>` folder that already
has an organizer, skip the interview and follow `references/helpers` ("Open our tax
folder"). The organizer in the folder is the profile.

Ask in three or four short rounds, not one long list and not one question at a time. Use
the app's tap-to-select choices where it has them (multi-select for "which of these
apply?"; split a long group into several questions if the app limits options per
question); otherwise a short numbered list they can answer with numbers. Anything they
don't pick means No; ask them to include anything they're not sure about too ("Not sure"
keeps that section in). Ask follow-ups only for Yes or Not sure answers. If they say
"just give me all the questions" or answer ahead, ask everything left in one message.

1. **Basics:** which **tax year** (default: the most recent year with a config file);
   **province or territory** on December 31 (a Canadian return is filed for that
   province; a move during the year is covered by the screening); **marital status** on
   December 31 (single, married, common-law, separated, divorced, widowed) and any change
   during the year; the household questions in `structure/screening.json` (`life_events`
   through `residency`), and how many children.
2. **Income:** "Which of these apply?" with the income questions (`employment` through
   `foreign`) in plain language. Then, for the Yes answers, the **counts** that size the
   workbook:
   - rental properties (one column each on the Rental Property sheet);
   - businesses run as a sole proprietor (one column each on Self-Employment);
   - private corporations or partnerships they own part of (one row each on
     Corporations & Partnerships);
   - rough numbers of T4s and investment accounts (blank rows).
3. **Home, family, savings, payments:** the rest of the screening list the same way,
   one group each, plus the province module's `screening` questions if it has any
   (Ontario and B.C. do; `config/provinces/<PR>/<year>.json`, ids like `on_rent`) as a
   short group named for the province.
4. **Your preparer** (optional): "Do you work with a tax preparer or accountant? Their name and
   email help me tailor the handoff at the end." A name goes on the Start Here sheet; the
   email is kept in the profile only, for the share step. Also ask: "Do they use a client
   portal? (TaxDome, SmartVault, ShareFile, Canopy, their tax software's portal, or
   other; a link if you have one.)" "No preparer" or "not yet" is fine; skip it.

If they just want a blank organizer to hand to clients, skip the interview and build
with every sheet included and no answers.

Never carry another person's answers, names, or numbers into a new organizer. The
`examples/sample-profile.json` household is fictional and only shows the format.

## Step 2 — Write the profile and build

Write a profile JSON (same shape as `examples/sample-profile.json`):

- `household_name`, optional `preparer` (name), `preparer_email`, `preparer_portal`
  (portal name) and `preparer_portal_link`
- `province`: two-letter code of the province or territory of residence on Dec 31
  (`ON`, `BC`, `QC` ...; its module's screening ids go in `answers` too)
- `answers`: screening id → `"Yes"`, `"No"`, or `"Not sure"`. Leave out unknowns.
- `prefill`: field id → value, or `[you, spouse]` for two-column fields
  (`first_name`, `last_name`, `marital_status`, `resident_province`)
- `counts`: `rental_properties`, `businesses`, `business_entities` (1-12). These set the
  number of property/business columns and entity rows, and show on the Screening sheet.
- `rows`: table id → number of blank rows (e.g. `{"t4": 3, "deps": 2}`)

Then build the workbook by following `references/build-workbook` step by step:
load and merge the data, fill placeholders, draw each included sheet, then the
Screening, Document Checklist, Limits and Start Here sheets. Sheets whose screening
questions are all "No" are left out; Start Here and the Screening sheet both list them
as "not included". Don't install anything; the built-in `xlsx` skill has what's needed.

Two rules that have caused real bugs:

- **Sheet links:** set the cell value to the tab name first, then
  `cell.hyperlink = Hyperlink(ref=cell.coordinate, location="'<tab>'!A1", display=<tab>)`,
  with the name always in single quotes (apostrophes doubled) and no `#`. This jumps to
  the tab in Excel; in Google Sheets people use the tabs along the bottom. Never a plain text link to the tab (Google
  Sheets shows the name but the click goes nowhere) or a `HYPERLINK()` formula.
- **File links** on Files Received point outside the workbook: setting the file's
  web view link directly as the hyperlink is right there.
- **Optional value fields:** in the year files, every value has `key`, `label` and
  `value`, but `fmt`, `status` and `source` may be missing. No `fmt` = write the value
  as is; no `status` or `source` = leave the cell blank. Never index them directly.

**Rebuilding an organizer the person already filled in** (new plugin version, changed
counts, a changed province): follow `references/build-workbook` section 7;
the live file keeps its name and link. Match old
answers and counts to questions by question text, never by row position; carry typed
cells only into sheets whose layout is unchanged, and tell the person which sheets
changed and what was added; carry the checklist's "Have it?" and "Notes" by document
name; and list any new questions for them to answer.

**Privacy:** never put full Social Insurance Numbers, bank account numbers, or
passwords in the workbook, even if the person offers them. The organizer asks for the
last 3 digits of a SIN only.

## Step 3 — Verify

Recalculate with the `xlsx` skill until `total_errors: 0`, then run every check in
`references/build-workbook` section 6 (it lists them all, including the sheet-link
form, Files Received counts, Limits values without `fmt` and rebuild carry-over).

## Step 4 — Hand off

Tell the person:

- Which sheets to fill in and that yellow cells are theirs to fill.
- That values marked `verify` on the Limits sheet are best guesses to confirm.
- That last year's **Notice of Assessment** (or CRA My Account) has several numbers the
  organizer asks for: RRSP deduction limit, carryforwards, Canada training credit
  limit. Most slips are also in CRA My Account from late February, and T3 and T5013
  slips often arrive only at the end of March.
- That the organizer is an Excel file and the only copy they need: "In Google Drive, just
  open it: it opens in Google Sheets and saves to the same file. Please don't use File >
  Save as Google Sheets, because that makes a second copy. If a sheet name doesn't jump
  when you click it, use the tabs along the bottom."
- That the organizer is not tax advice; their preparer makes the calls.
- How it ends: "When your documents are in, say **share with my preparer**" (use the
  preparer's name if known: "share with Pat"). I'll write a one-page summary for them
  and help you send everything.

Then offer the folder setup in one line (Step 5). Once there's a folder, mention once
that they can say "add a helper" if someone else helps gather documents.

## Step 5 — Offer a Tax folder and crosscheck documents (optional)

Offer: "Want me to set up a Tax-<year> folder in Google Drive, OneDrive, Dropbox, Box,
iCloud Drive, or a folder on your computer, save this organizer there, and check your documents as you add them?"
If yes, follow `references/document-folder`. In short:

1. Ask which storage and which parent folder. Use the Google Drive connector, the
   Microsoft 365 connector, or local file access (also for a Dropbox, Box or iCloud
   Drive folder synced to this computer; needs Claude on the computer). If the needed connector or access
   isn't there, say so, suggest connecting it, and offer another target. Never install
   anything.
2. Work out the layout from `structure/folders.json` and create `Tax-<year>` with only
   the subfolders this household needs. Put the organizer in the `Tax-<year>` root as
   "00 START HERE - Tax Organizer <year> (<Name>).xlsx" next to "00 READ ME FIRST - How
   to use this folder.txt" (the guide text template is in `folders.json`).
3. Ask them to add documents to the subfolders shown in the checklist's "Save in folder"
   column, named by form and sender, unsure ones in `09 Unsorted`.
4. When they say so, list the folder's file names and crosscheck them against the
   needed documents (federal plus province) with the rules in
   `references/document-folder` Step D. If a name is unclear, ask what it is, who sent it
   and whether it's an amended version; never guess. Report Received / Missing, files in
   the wrong folder, duplicates, wrong-year files, amended slips and files still unclear,
   and tick off the checklist in the organizer. Then refresh the **Files Received** sheet: one row per
   file with a link to it (the Drive or OneDrive web view link, or a relative path for a local folder), its folder and created
   date. Keep the person's notes and hand-set Have it? values, add new files, and mark
   vanished files in Notes instead of deleting rows. Tell the person the links only open
   for people who have access to the folder.

**Privacy:** match by file and folder names only. Never open, copy, or read an
uploaded document unless the person explicitly agrees after you ask, and then report
only the form type and whether it's marked amended or cancelled. Files Received holds
names, folder paths, links, created dates and what the person tells you about a file, never
anything read from a document. Never copy numbers, names, SINs or account numbers out of a
document. Don't delete, share, or change permissions on any file; ask before moving one.

## Step 6 — Share with a preparer (optional)

When the person says "share with my preparer" (or asks how to send everything), follow
`references/preparer-handoff`: refresh the folder check, write
`00 For your preparer.txt` (show it first), and help them share the folder or, for a
portal, upload it from an upload list that later lists only new files.
Any preparer can use it; no plugin is needed on their side.

If the folder has a `00 TO-DO from your preparer.xlsx` or the organizer has a
`Questions from Preparer` sheet, the person's preparer left them a list. Read it when
they check their folder and lead with the open items. Keep that sheet and any
`Preparer:` comments when rebuilding the organizer (`build-workbook` section 7).

## Step 7 — Helpers (optional)

When the person says "add a helper" (or wants a spouse or family member to help gather
documents), follow `references/helpers`: confirm each email by reading it back,
share the `Tax-<year>` folder with edit access, write `00 For helpers.txt`, draft an
invite email for the person to send (never send it), and add the helper to the Helpers
list on Start Here. There is no limit on the number of helpers. "Remove a helper" takes
that person's access away and marks them removed on the list. Only the folder's owner
adds or removes helpers; a helper can do everything else, including folder checks and
"share with my preparer". Before writing to the organizer in a shared folder, follow
"Working on the same organizer" in `helpers` so nobody's changes are overwritten.

## Updating for a new tax year

See `docs/annual-update` in the plugin's GitHub repository. In short: copy the latest
`config/federal/<year>.json` and each `config/provinces/<PR>/<year>.json` to the new
year, update every value from the CRA's indexation page and the limits page (RRSP,
TFSA, YMPE), update due dates, and review `structure/` for new or expired credits. A
plain indexation update only touches the year files.

## Reference files

- `references/build-workbook`: building, checking, rebuilding and updating the workbook.
- `references/workbook-layout`: what each sheet collects and how formulas link.
- `references/document-folder`: Tax folder setup, storage, privacy, crosscheck.
- `references/helpers`: helpers, the invite email, joining a folder, shared editing.
- `references/preparer-handoff`: sharing with a preparer, portal uploads, the summary,
  and the preparer's To-Do list and questions.
- `references/file-contract`: files shared with the optional tax-preparer-assistant
  plugin (identical copy in all three repositories).
