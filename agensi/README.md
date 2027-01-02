# Tax Intake Organizer (Canada) for Agensi

The same Canadian tax organizer as the Claude plugin, packaged as a free skill for the
[Agensi](https://www.agensi.io) marketplace. People connect their AI assistant (Claude,
ChatGPT, Codex, Cursor and others) to Agensi once, and the skill loads from there in its
latest version.

This folder is separate from the Claude plugin. Nothing here is read by the Claude plugin
directory, which only reads `plugins/tax-intake-organizer-ca/`.

## What's in this folder, and what's shared

| Where | What |
|---|---|
| `agensi/skill/SKILL.md` | Instructions for any assistant: interview, build, check, hand off |
| `agensi/skill/references/assistant-differences.md` | How to match each step to what the assistant can do (run code, reach files or cloud storage, draft email), and the steps to give the person when it can't |
| `plugins/tax-intake-organizer-ca/skills/tax-intake-organizer-ca/structure/`, `config/`, `examples/`, `references/` | Shared with the Claude plugin |

In the copied text, "Claude" becomes "your assistant" (text the skill writes into the
organizer and folder files) and `[Claude: ...]` notes become `[Assistant: ...]`.

## Build the package

```
python3 dev/build_editions.py
```

This writes `dist/tax-intake-organizer-agensi-CA-<version>.zip`. Its main folder,
`tax-intake-organizer-ca/`, holds `SKILL.md`. `--check` runs the checks only;
`dev/run_tests.py` runs them too. The checks follow Agensi's packaging rules
(agensi.io/docs/packaging): text files only, no scripts, at most 200 files besides
`SKILL.md` and 6 million characters, 50 MB.

## List it on Agensi

1. Sign in at agensi.io and choose Sell (or the creator dashboard) > new listing.
2. Upload the `.zip`. Agensi finds `SKILL.md` and fills in the name, summary, version
   and tags from its front matter.
3. Fill in the listing:
   - **Title:** Tax Organizer & Slip Checklist (Canada)
   - **Category:** Finance & Accounting
   - **Price:** Free
   - **Description:** use the text below (no links; Agensi doesn't allow them).
4. Submit. Every new listing gets Agensi's security scan and a review by a person.
5. Before announcing it, test it: connect Claude to Agensi, ask for a tax organizer for
   an Ontario household, and check that the assistant reads the federal and Ontario
   files (the Ontario sheet and the correct Limits values appear).

To update it, rebuild the `.zip` and upload it as a new version of the same listing.

### Listing description

> Build a personalized tax organizer for your Canadian tax preparer. Your assistant asks
> a short set of questions (marital status, income, home, family, savings, province) and
> builds an Excel workbook with only the sheets that apply to you: T4 employment income,
> T5 and T3 investment income, investment sales with cost base, pensions and benefits,
> self-employment (T2125), rentals (T776), RRSP, FHSA and TFSA, donations, medical,
> childcare, tuition (T2202), moving, home purchase or sale, instalments and last year's
> Notice of Assessment, plus a slip and receipt checklist tailored to your answers.
>
> Federal, Ontario (Trillium Benefit rent and property tax, Northern Ontario, seniors'
> credits), British Columbia (renter's and home renovation credits) and Alberta, for tax
> year 2026. Other provinces get a notes sheet for now.
>
> Optional: set up a Tax folder (Google Drive, OneDrive, Dropbox, Box, iCloud Drive or
> your computer), check your documents against the checklist by file name, get
> asked when a name isn't clear or a slip might be amended, invite a family member to help, and write a one-page summary for your preparer.
>
> Privacy first: documents are matched by file name only and never opened without your
> permission; the organizer asks for the last 3 digits of a SIN at most and never
> account numbers or passwords. It collects information for your preparer; it is not
> tax advice and doesn't calculate your tax.
>
> Works best in an assistant that can run code to create Excel files.

### Changelog for 0.4.2

> - One live organizer: the Excel file opens in Google Sheets from Google Drive without
>   converting it. Updates go into the same file, so its link and sharing stay. If your
>   assistant can't update a file in Drive, it gives you a short list or an updated file to
>   upload as a new version, and never makes a second copy.
> - A rebuild keeps the same file and saves a backup copy first.

### Changelog for 0.4.0

> - Folder check: when a file name isn't clear, your assistant asks what the slip is, who sent
>   it and whether it's an amended version, then remembers the answer. An amended slip and the
>   one it replaces count as one; a cancelled slip doesn't count.
> - Slips are no longer mistaken for something else because of the sender's name (a T4 from a
>   hospital was read as a medical receipt), and names like `T4-Acme` are recognised.
