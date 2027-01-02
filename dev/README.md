# Developer tests (not part of the plugin)

The plugin is script-free: Claude builds each organizer by following
`plugins/tax-intake-organizer-ca/skills/tax-intake-organizer-ca/references/build-workbook.md`
and the JSON data files. This folder holds a test harness for people changing those
files. Nothing in the skill reads or runs it, and it is never used for a taxpayer's
organizer. It started as a copy of the US organizer's harness.

- `build_test_workbook.py` draws a workbook by the rules in `build-workbook.md`
  (sections 1 to 5) from the same `structure/` and `config/` files. When the two
  disagree, `build-workbook.md` is right: update the harness in the same change.
- `run_tests.py` lints every data file, builds a blank organizer, one all-Yes organizer
  per province module, a Quebec placeholder build and the example profile, then
  recalculates each in LibreOffice and checks the `build-workbook.md` section 6 rules.
- `test_one_workbook.py` checks the one-live-workbook rules: no text tells people to convert
  to a Google Sheet, and updates and rebuilds keep the same file and lose nothing.
- `test_file_names.py` checks which document a file name counts for and when the folder check
  asks about it (`document-folder.md` Step D.2). `run_tests.py` runs it too.

```
python3 dev/run_tests.py                       # everything (about 10 seconds)
python3 dev/run_tests.py --provinces ON,MB     # only these (MB builds a placeholder)
python3 dev/run_tests.py --keep out/           # keep the built workbooks to open them
python3 dev/run_tests.py --no-recalc           # skip LibreOffice
python3 dev/build_test_workbook.py --province ON --out "Test ON.xlsx"
python3 dev/build_test_workbook.py --profile plugins/tax-intake-organizer-ca/skills/tax-intake-organizer-ca/examples/sample-profile.json --out sample.xlsx
python3 dev/build_editions.py                  # package the Agensi edition (see agensi/README.md)
```

Needs Python 3 with openpyxl, and LibreOffice (`soffice`) for the recalc step.

The installed plugin is only `plugins/tax-intake-organizer-ca/`. The plugin directory
refuses scripts from non-verified organizations and caps the plugin's non-image files at
500 KiB, so this folder and `docs/` stay outside it. `run_tests.py` checks both rules and
the JSON layout; after editing JSON, run `python3 dev/format_json.py`.
