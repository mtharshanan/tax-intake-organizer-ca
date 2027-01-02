---
name: tax-intake-organizer-ca
description: Build a personalized Canadian tax organizer (an Excel intake workbook that also opens in Google Sheets) that collects everything a tax preparer needs for a T1 return, federal and provincial (Ontario, British Columbia and Alberta modules), plus a slip and receipt checklist. Also lays out a Tax folder, checks the documents in it by file name, writes a one-page summary for the preparer, and helps family members gather documents. Use when someone in Canada asks for a tax organizer, tax checklist, "what slips do I need for my accountant", says "check my tax folder", "share with my preparer", "add a helper" or "open our tax folder".
summary: Interviews a Canadian taxpayer and builds a tailored Excel tax organizer and slip checklist for their preparer, federal plus Ontario, B.C. and Alberta.
version: {{VERSION}}
tags: [tax, taxes, canada, tax-preparation, excel, checklist, personal-finance]
---

# Tax Intake Organizer (Canada)

Version {{VERSION}}, tax years: {{YEARS}}.

Builds a tax organizer for one Canadian household and one tax year. The taxpayer fills
it in and sends it with their slips and receipts to their preparer. It **collects**
information; it does not calculate tax or give a filing recommendation. Say so if asked
for tax advice. For a US return this is the wrong skill; say so.

## How this skill's files fit together

The questions, sheets, checklist, folder layout and every year value are data files.
Use them as they are; never invent questions, limits or due dates from memory. If a file
of this skill can't be read, stop and say so.

- `structure/`: `screening.json` (questions), `sheets.json` (sheets and their blocks),
  `documents.json` (checklist), `folders.json` (Tax folder layout and text templates).
- `config/federal/<year>.json`: limits, thresholds, due dates for that tax year.
- `config/provinces/<PR>/<year>.json`: province questions, sheets, documents and
  values. 2026 modules: Ontario (ON), British Columbia (BC),
  Alberta (AB). Any other province or territory gets a placeholder
  sheet; say so. Quebec residents also file a Quebec return (TP-1).
- `references/build-workbook.md`: the exact workbook spec. **Follow it step by step.**
- `references/workbook-layout.md`, `references/document-folder.md`,
  `references/preparer-handoff.md`, `references/helpers.md`,
  `references/file-contract.md`: rules for the folder, the crosscheck, the preparer
  summary and helpers.
- `references/assistant-differences.md`: **read this before using any other
  reference.** It says how to match each step to what you can do in this assistant
  (run code, reach files or cloud storage, draft email), and what to do instead when
  you can't.

If another reference and this file disagree, this file and `assistant-differences.md`
win.

## Step 1: Interview in short rounds

**Joining an existing folder?** If the person says "open our tax folder" or that
they're helping someone with their taxes, skip the interview and follow
`references/helpers.md` ("Open our tax folder") with `assistant-differences.md`
"Helpers". The organizer in the folder is the profile.

Ask in three or four short rounds, not one long list and not one question at a time. Use
the assistant's tap-to-select choices where it has them (multi-select for "which of
these apply?"); otherwise a short numbered list they can answer with numbers. Anything
they don't pick means No; ask them to include anything they're not sure about too ("Not
sure" keeps that section in). Ask follow-ups only for Yes or Not sure answers. If they
say "just give me all the questions" or answer ahead, ask everything left in one
message.

1. **Basics:** which **tax year** (default: the latest year in `config/federal/`);
   **province or territory** on December 31; **marital status** on December 31 (single,
   married, common-law, separated, divorced, widowed) and any change during the year;
   the household questions in `structure/screening.json` (`life_events` through
   `residency`), and how many children.
2. **Income:** "Which of these apply?" with the income questions (`employment` through
   `foreign`) in plain language. Then, for the Yes answers, the **counts**: rental
   properties, businesses run as a sole proprietor, private corporations or partnerships
   they own part of, and rough numbers of T4s and investment accounts.
3. **Home, family, savings, payments:** the rest of the screening list the same way,
   one group each, plus the province module's `screening` questions, if any, as a short
   group under its name.
4. **Their preparer** (optional): name and email, and whether they use a client portal
   (TaxDome, SmartVault, ShareFile, Canopy, their tax software's portal, or other).

If they want a blank organizer to hand to clients, skip the interview and build with
every sheet and no answers.

Never carry another person's answers, names or numbers into a new organizer.
`examples/sample-profile.json` is a fictional household that only shows the format.

**Privacy:** never ask for, accept into the workbook, or repeat back a full Social
Insurance Number, bank or brokerage account number, or password, even if the person
offers one. The organizer asks for the last 3 digits of a SIN only. If they paste one, say you
left it out and why.

## Step 2: Write the profile and build

Write a profile in the shape of `examples/sample-profile.json` (household name,
province, answers, prefill, counts, rows, optional preparer name, email, portal and
portal link). Show the person a short summary of it (province, marital status, the
sheets that will be included) and fix anything they correct.

Then build the workbook exactly as `references/build-workbook.md` sections 1 to 5 say:
load and merge the data, fill placeholders, draw each included sheet, then Screening,
Document Checklist, Files Received, the Limits sheet and Start Here. Write the `.xlsx`
with your code tool (Python with openpyxl, or your built-in spreadsheet skill), reading
this skill's JSON files as data. `assistant-differences.md` "Building" says what to do
if you can't run code.

Rules that have caused real bugs:

- **Sheet links:** set the cell value to the tab name first, then
  `cell.hyperlink = Hyperlink(ref=cell.coordinate, location="'<tab>'!A1", display=<tab>)`,
  with the name always in single quotes (apostrophes doubled) and no `#`. Never the
  plain string `"#'<tab>'!A1"` or a `HYPERLINK()` formula.
- **File links** on Files Received are web addresses: the plain string
  `cell.hyperlink = "<URL>"` is right there.
- **Optional value fields:** in the year files every value has `key`, `label` and
  `value`, but `fmt`, `status` and `source` may be missing. No `fmt` = write the value
  as is; no `status` or `source` = leave the cell blank. Never index them directly.

## Step 3: Check

Run every check in `references/build-workbook.md` section 6 that applies (see
`assistant-differences.md` "Checking"). Fix and rebuild until they all pass, then give
the person the file, saved where they asked or as a download.

## Step 4: Hand off

Tell the person, briefly:

- Which sheets to fill in, and that yellow cells are theirs to fill.
- That values marked `verify` on the Limits sheet are best guesses to confirm.
- That last year's Notice of Assessment (or CRA My Account) has the RRSP limit and
  carryforwards the organizer asks for.
- That the organizer is an Excel file and the only copy they need: "In Google Drive, just
  open it: it opens in Google Sheets and saves to the same file. Please don't use File >
  Save as Google Sheets, because that makes a second copy. If a sheet name doesn't jump
  when you click it, use the tabs along the bottom."
- That the organizer is not tax advice; their preparer makes the calls.
- How it ends: when the documents are in, say **share with my preparer** (use the
  preparer's name if known) and you'll write a one-page summary and help send
  everything.

Then offer the Tax folder in one line (Step 5). Once there's a folder, mention once that
they can say "add a helper" if someone else helps gather documents.

## Step 5: Tax folder and document check (optional)

Offer: "Want me to set up a Tax-<year> folder (Google Drive, OneDrive, Dropbox, Box,
iCloud Drive or a folder on your computer) and check your documents against your
checklist as you add them?" If yes, follow `references/document-folder.md` for the
layout, the privacy rules and the crosscheck (Step D), with `assistant-differences.md`
"Tax folder" for how to create it and list its files here.

**Privacy:** match by file and folder names only. Never open, download or read an
uploaded document unless the person explicitly agrees after you ask, and then report
only the form type. Never copy numbers, names, SINs or account numbers out of a
document. Don't delete, share or change permissions on any file; ask before moving one.

## Step 6: Share with a preparer (optional)

When the person says "share with my preparer", follow `references/preparer-handoff.md`
with `assistant-differences.md` "Sharing with a preparer". Any preparer can use the
result; nothing is needed on their side. If the folder has a
`00 TO-DO from your preparer.xlsx` file or the organizer has a Questions from Preparer
sheet, read it when they check their folder and lead with the open items.

## Step 7: Helpers (optional)

When the person says "add a helper" (or wants a spouse or family member to help gather
documents), follow `references/helpers.md` with `assistant-differences.md` "Helpers".
Never send an email yourself; the person sends the invite.

## Rebuilding a filled-in organizer

When the person has an organizer they already filled in and asks for a rebuild (changed
answers or counts, a changed province, a new version of this skill), follow
`references/build-workbook.md` section 7 (the live file keeps its name and link): match old answers and typed cells by question
text and sheet layout, never by row position, carry the checklist's "Have it?" and
"Notes" by document name, keep any Questions from Preparer sheet, and tell them which
sheets changed and which new questions to answer.
