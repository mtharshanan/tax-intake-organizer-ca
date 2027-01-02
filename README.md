# Tax Intake Organizer (Canada)

> **Preview release.** This plugin is in preview for the 2026 tax year (returns filed in
> spring 2027).
> - **2026 numbers:** most federal values are checked against the CRA's 2026 indexation
>   and registered-plan limits pages; each one shows its source and status on the
>   workbook's Limits sheet. Values marked "verify" will be confirmed when the CRA
>   publishes the 2026 forms in January.
> - **Provinces:** Ontario, British Columbia and Alberta are supported (Ontario Trillium
>   Benefit rent and property tax, B.C. renter's and home renovation credits, Alberta
>   notes). Other provinces and territories
>   get a placeholder sheet for now; Quebec's placeholder reminds you that Quebec has its
>   own return (TP-1) and RL slips.
> - **Found a problem or a missing situation?** Please
>   [open an issue](https://github.com/mtharshanan/tax-intake-organizer-ca/issues).
> - **Not tax advice.** The organizer collects information for your tax preparer. It does
>   not calculate tax or tell you how to file.

A Claude plugin that builds a personalized **tax organizer** for a Canadian T1 return: an
Excel workbook that collects everything your tax preparer needs, plus a checklist of the
slips and receipts to gather. A separate organizer for US returns,
[tax-intake-organizer-us](https://github.com/mtharshanan/tax-intake-organizer-US), works
the same way.

## What it does

Ask Claude for a tax organizer and it will:

1. Ask a few short rounds of screening questions (T4? investments? rental? kids? RRSP or
   FHSA? donations? medical? moved?), with tap-to-select choices where your app has them,
   and how many rental properties and businesses you have. Prefer one list? Say "just
   give me all the questions."
2. Build a workbook with only the sheets that apply to you
3. Generate a document checklist that updates as you change your answers
4. Show the year's key numbers (RRSP and TFSA limits, FHSA, childcare limits, medical
   threshold, CPP and more) with sources
5. Optionally, set up a **Tax-2026 folder** in Google Drive, OneDrive, Dropbox, Box,
   iCloud Drive, or a folder on your computer, with subfolders for each kind of document
   (Income, Investments, Business, Home & Property, Deductions & Health, Education &
   Childcare, ...), save your organizer there, and **crosscheck** the documents you add:
   what's received, what's missing, what's in the wrong folder, and what looks like a
   duplicate
6. When you're done, say **"share with my preparer"**: write a one-page summary for
   them (what's in, what's missing, your questions) and help you share the folder or
   upload it to their portal. If your preparer leaves a To-Do list in the folder, Claude
   reads it and tells you what's still needed
7. Working on it with someone? Say **"add a helper"** to share the folder with a spouse,
   parent or anyone else gathering documents with you

Sheets cover: taxpayer info (marital status, disability tax credit, Elections Canada,
newcomers and people leaving Canada), children and other dependants, T4 employment
income (work from home and T2200, union dues, the new personal support worker credit,
teachers' supplies, tradesperson tools), T5, T3 and T5013 investment income, investment
sales with adjusted cost base, crypto and stock options, pensions and benefits (CPP, OAS,
T4A, T4RSP, T4RIF, T4FHSA, T4E, pension splitting), self-employment (T2125, GST/HST,
vehicle and business-use-of-home), private corporations and partnerships, rental
property (T776, short-term rental rules), other income, support payments and foreign
property (T1135), home sale (principal residence designation, flipping rule), first home
and the Home Buyers' Plan, accessibility and multigenerational renovations, moving
expenses, donations and political contributions, medical expenses and disability,
RRSP, FHSA and TFSA, childcare, tuition (T2202), student loans and RESP, instalments and
last year's Notice of Assessment, and questions for your preparer.

It collects information. It does not calculate your tax or replace your preparer.

## Tax Expenses Review (Canada)

`tax-expenses-review-ca` is a separate, optional plugin in this repository that also
works on its own. Put your bank, credit card and investment account statements (CSV
exports are best) in a folder, for example `Tax-<year>/10 Bank Statements`, and say
"review my bank statements". After you agree and see the file list, Claude builds a
`<year> Expenses Review` workbook next to them:

- **Payee Map:** one row per payee with a suggested category and rental property or
  business; you confirm each payee once and every transaction follows.
- **Transactions:** every statement line, account numbers cut to the last 4, transfers
  between your own accounts and card payments marked Exclude.
- **Summary:** totals by category and by rental property (T776) or business (T2125),
  with a check that nothing is left out.

With the organizer, say "copy my expenses to the organizer" when the Payee Map is done.
Statements are never changed or moved. A fictional sample is built by
`dev/build_expenses_sample.py`.

## Supported years and provinces

- Federal: tax year 2026
- Ontario: an Ontario sheet with rent and property tax for each address (the Ontario
  energy and property tax credit in the Trillium Benefit), the lump-sum choice, reserve
  and long-term care, Northern Ontario energy credit, seniors care at home and seniors'
  transit credits, and Ontario political contributions. The CARE childcare credit, LIFT
  credit, Ontario Child Benefit and Health Premium come from the other sheets.
- British Columbia: a B.C. sheet with rent for each address (renter's tax credit), home
  accessibility renovations for seniors or people with disabilities (home renovation tax
  credit), apprenticeship levels completed (training tax credit), venture capital or
  mining credits, and B.C. political contributions.
- Alberta: an Alberta sheet with political contributions, adoption expenses and the
  caregiver amount. The Alberta child and family benefit comes from the return.
- Other provinces and territories: a placeholder sheet for notes. Give the province of
  residence on December 31 as `province`.

Each year's numbers live in JSON files
(`plugins/tax-intake-organizer-ca/skills/tax-intake-organizer-ca/config/federal/<year>.json`
and `config/provinces/<PR>/<year>.json`), so a new year is a data update, not a code
change. See [docs/annual-update.md](docs/annual-update.md).

## Installation

The plugin is in the `plugins/tax-intake-organizer-ca/` folder of this repository.

```
/plugin install tax-intake-organizer-ca --marketplace mtharshanan/tax-intake-organizer-ca
```

On Claude Code older than 2.1.275, add the marketplace first:

```
/plugin marketplace add mtharshanan/tax-intake-organizer-ca
/plugin install tax-intake-organizer-ca@tax-intake-organizer-ca
/plugin install tax-expenses-review-ca@tax-intake-organizer-ca   # optional: Tax Expenses Review (Canada)
```

## Usage

> "Make me a tax organizer for 2026. We're married, live in Toronto, rent our
> apartment, have two kids in daycare, and I have a T4 and some RRSP contributions."

Claude asks three or four short rounds of questions (basics, income, then home, family
and savings, then your preparer) and builds the workbook with its built-in
spreadsheet skill. Nothing to install. The workbook is an Excel file. In
Google Drive it opens in Google Sheets and saves to the same file, so there is no need to
convert it. Sheet links jump in Excel; in Google Sheets, use the tabs along the bottom.

### Rebuild after a change

> "Rebuild my organizer. We bought a rental condo."

Claude rebuilds the workbook and carries over what you already typed: screening answers
and counts (matched by question, so new questions don't shift your answers), entries on
every sheet whose layout didn't change, and the checklist's "Have it?" and "Notes". It
tells you which sheets changed and lists any new questions. Your old file is kept.

### Tax folder and document crosscheck

> "Set up a Tax-2026 folder in my Google Drive and tell me which slips I'm still missing."

Claude asks where (Google Drive, OneDrive, Dropbox, Box, iCloud Drive, or a local
folder), creates the folders, and puts two files at the top of `Tax-2026`:
**00 READ ME FIRST - How to use this folder** and **00 START HERE - Tax Organizer 2026**,
the workbook. It checks the folder whenever you ask. If a file name is unclear
(`scan001.pdf`, or two T4s with the same name), Claude asks what it is, who sent it and
whether it's an amended version instead of guessing. It lists every file it finds on a
**Files Received** sheet with a link to open it (links work only for people who have
access to the folder). Google Drive needs the Google Drive connector and OneDrive needs
the Microsoft 365 connector; without them, use a local folder. **Dropbox, Box and iCloud
Drive** work through their synced folder on your computer, so they need Claude on that
computer (the desktop app or Claude Code).

### Share with your preparer

> "Share with my preparer."

Claude refreshes the folder check, writes **00 For your preparer.txt** (shown to you
first), and helps you share the folder or upload it to your preparer's portal (TaxDome,
SmartVault, ShareFile, Canopy, or your preparer's tax software portal). Nothing connects
to the portal; you upload the files yourself. Any preparer can use it. Preparers who use
the companion [tax-preparer-assistant](https://github.com/mtharshanan/tax-preparer-assistant)
plugin can leave a **00 TO-DO from your preparer** file and questions in your organizer;
Claude reads them when you check your folder. The plugins are separate and share only
the files described in
[file-contract.md](plugins/tax-intake-organizer-ca/skills/tax-intake-organizer-ca/references/file-contract.md).

### Helpers: gather documents together

> "Add a helper: my partner Arun."

Claude reads the email address back for you to confirm, shares your `Tax-<year>` folder
with edit access (Google Drive; for the others it gives you the short steps), adds a
**00 For helpers.txt** guide, and drafts an invite email for you to send yourself.
Say **"remove a helper"** to take access away.

*Disclosure:* the invite email doesn't name this plugin unless you agree. If your
helper doesn't have it yet, Claude asks whether to add one line telling them how to
install **tax-intake-organizer-ca**. It is never added on its own, and the
`00 For helpers.txt` file never names the plugin.

## What this plugin runs

- **No scripts or programs.** The plugin is instructions and data only: a skill
  (`SKILL.md` and reference guides in Markdown) plus JSON files for the questions,
  sheets, document checklist, folder layout, and each tax year's values.
- **Claude builds the workbook** with its built-in spreadsheet (xlsx) skill, following
  the plugin's instructions. Nothing is downloaded or installed.
- **Folder check by file names.** It compares the file **names** in your Tax folder with
  the Document Checklist, not file contents, unless you agree first.
- **Your own connectors, only when you ask.** For a Tax folder in Google Drive or
  OneDrive, Claude uses the connector you have already connected, to find the parent
  folder, create folders, upload the organizer, and list file names. It does not delete
  files, asks before moving any, and shares the Tax folder only when you ask.
- **No hooks, MCP servers, or background processes.**
- **The plugin itself is only Markdown and JSON.** It lives in
  `plugins/tax-intake-organizer-ca/`. The `dev/`, `docs/` and `agensi/` folders at the
  repository root are for maintainers and other editions; they are not part of the
  installed plugin.

## Privacy and data handling

Full policy: [Privacy](PRIVACY.md).

- The organizer stays in the workbook file you control. The plugin keeps no copy and
  sends it nowhere.
- It asks for the **last 3 digits** of a Social Insurance Number at most, and never for
  bank account numbers or passwords. Give those to your preparer through their secure
  portal or CRA My Account.
- Tax folder documents are matched by file and folder name only. Claude opens a document
  only if you say yes, and then reports only which slip it looks like.
- Sharing with a preparer or a helper happens only when you ask, after you confirm the
  email address. Claude never sends email; you do.
- It is not intended for people under 18, and it is not tax advice.

## Agensi edition

The same organizer is also packaged as a skill for the Agensi skills marketplace (for
Claude, ChatGPT, Codex, Cursor and other assistants), from the same data files. See
[agensi/README.md](agensi/README.md). It lives outside the plugin folder.

## License

MIT — see [LICENSE](LICENSE).
