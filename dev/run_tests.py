#!/usr/bin/env python3
"""Developer tests for the organizer data files. Not shipped with the skill.

  python3 dev/run_tests.py                     # lint, build every province, check
  python3 dev/run_tests.py --provinces ON,QC   # only these (QC has no module: placeholder)
  python3 dev/run_tests.py --keep out/         # keep the built workbooks in out/

What it does:
 1. Lints the federal files and every config/provinces/<PR>/<year>.json: required keys,
    province-prefixed keys and screening ids, screening `sheet` targets, document
    `needs` ids, document folders, choice lists under 255 characters, unknown
    {placeholders}, `fmt` / `status` values.
 2. Builds, with dev/build_test_workbook.py (which follows references/build-workbook.md):
    a blank organizer, one all-Yes organizer per province module, a Quebec placeholder
    build, and the example profile.
 3. Recalculates each build in LibreOffice (the xlsx skill's recalc step) and checks
    the section 6 rules: no formula errors, no {placeholder} left, every Y_ / Q_ / T_
    name used in a formula exists, sheet links in the location form, Start Here and
    Screening agree on what's not included, and every Files count is 0.
Exit code 1 on any failure.
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_test_workbook as B  # noqa: E402

from openpyxl import load_workbook  # noqa: E402

YEAR = 2026
FAILS = []


def fail(msg):
    FAILS.append(msg)
    print("  FAIL", msg)


def province_codes():
    return sorted(os.path.basename(os.path.dirname(p))
                  for p in glob.glob(os.path.join(B.ROOT, f"config/provinces/*/{YEAR}.json")))


# ---------------------------------------------------------------- 1. lint
def lint(st, fed_keys, fed_sheet_ids, folder_ids, fed_qids):
    d = B.load(f"config/provinces/{st}/{YEAR}.json")
    pre = st.lower() + "_"
    for k in ("province", "name", "values", "screening", "sheets", "documents"):
        if k not in d:
            fail(f"{st}: missing top-level '{k}'")
    if d.get("province") != st:
        fail(f"{st}: province field is {d.get('province')}")
    keys = set(fed_keys)
    for v in d.get("values", []):
        for k in ("key", "label", "value"):
            if k not in v:
                fail(f"{st}: value missing {k}: {v}")
        if not v["key"].startswith(pre):
            fail(f"{st}: value key {v['key']} lacks prefix {pre}")
        if v.get("fmt") not in (None, "currency", "percent", "number", "date"):
            fail(f"{st}: {v['key']} unknown fmt {v.get('fmt')}")
        if v.get("status") not in (None, "verified", "verify", "statutory"):
            fail(f"{st}: {v['key']} unknown status {v.get('status')}")
        if v.get("fmt") == "percent" and isinstance(v["value"], (int, float)) and v["value"] > 1.5:
            fail(f"{st}: {v['key']} percent looks like a whole number ({v['value']})")
        keys.add(v["key"])
    sheet_ids = {s["id"] for s in d.get("sheets", [])} | fed_sheet_ids
    qids = set(fed_qids)
    for q in d.get("screening", []):
        if not q["id"].startswith(pre):
            fail(f"{st}: screening id {q['id']} lacks prefix {pre}")
        if q["sheet"] not in sheet_ids:
            fail(f"{st}: screening {q['id']} -> unknown sheet {q['sheet']}")
        qids.add(q["id"])
    for s in d.get("sheets", []):
        for q in s.get("applies_if", []):
            if q not in qids:
                fail(f"{st}: sheet {s['id']} applies_if unknown {q}")
        for b in s["blocks"]:
            items = b.get("rows", []) if b["type"] == "fields" else b.get("columns", [])
            if b["type"] == "fields" and not isinstance(b.get("rows"), list):
                fail(f"{st}: fields block without rows list in {s['id']}")
            for it in items:
                if it.get("kind") == "choice":
                    opts = it.get("options") or []
                    if len(",".join(opts)) >= 255:
                        fail(f"{st}: choice over 255 chars in {s['id']}: {it.get('label') or it.get('name')}")
                    if any("," in o for o in opts):
                        fail(f"{st}: choice option with a comma in {s['id']}")
                if it.get("kind") not in (None, "text", "yesno", "choice", "date", "currency", "number",
                                          "percent", "label", "rowformula", "formula"):
                    fail(f"{st}: unknown kind {it.get('kind')} in {s['id']}")
            if b["type"] == "table" and any(c.get("kind") == "label" for c in b["columns"]) and not b.get("labels"):
                fail(f"{st}: table {b.get('id')} has a label column but no labels")
    for doc in d.get("documents", []):
        if doc.get("folder") not in folder_ids:
            fail(f"{st}: document {doc['doc']!r} folder {doc.get('folder')} unknown")
        if doc["needs"] != "always":
            for n in doc["needs"]:
                if n not in qids:
                    fail(f"{st}: document {doc['doc']!r} needs unknown {n}")
        if not doc.get("match"):
            fail(f"{st}: document {doc['doc']!r} has no match keywords")
    # placeholders
    txt = json.dumps({k: d[k] for k in ("notes", "screening", "sheets", "documents") if k in d})
    for k in set(re.findall(r"\{([a-z][a-z0-9_]*)\}", txt)):
        if re.fullmatch(r"[cr]\d+", k) or k in field_ids(d):
            continue  # rowformula column refs and field ids inside formulas
        if k not in keys and k not in ("tax_year", "province_name", "due_1", "due_2", "due_3", "due_4", "n"):
            fail(f"{st}: unknown placeholder {{{k}}}")


def field_ids(d):
    return {f["id"] for s in d.get("sheets", []) for b in s["blocks"] if b["type"] == "fields"
            for f in b["rows"] if f.get("id")}


def lint_federal(fed_keys):
    sh = B.load("structure/sheets.json")
    txt = json.dumps(sh["sheets"]) + json.dumps(B.load("structure/screening.json")["questions"]) + \
        json.dumps(B.load("structure/documents.json")["documents"])
    fids = field_ids(sh)
    for k in set(re.findall(r"\{([a-z][a-z0-9_]*)\}", txt)):
        if re.fullmatch(r"[cr]\d+", k) or k in fids:
            continue
        if k not in fed_keys and k not in ("tax_year", "province_name", "due_1", "due_2", "due_3", "due_4", "n"):
            fail(f"federal: unknown placeholder {{{k}}}")
    for s in sh["sheets"]:
        for b in s["blocks"]:
            for it in (b["rows"] if b["type"] == "fields" else b.get("columns", [])):
                opts = it.get("options") or []
                if any("," in o for o in opts) or len(",".join(opts)) >= 255:
                    fail(f"federal: bad choice list in {s['id']}")


def lint_documents():
    """Federal documents: folders and needs exist; short keywords (whole-word rule) are sane."""
    folder_ids = {f["id"] for f in B.load("structure/folders.json")["folders"]}
    qids = {q["id"] for q in B.load("structure/screening.json")["questions"]}
    sheets = {s["id"] for s in B.load("structure/sheets.json")["sheets"]}
    for q in B.load("structure/screening.json")["questions"]:
        if q["sheet"] not in sheets:
            fail(f"federal: screening {q['id']} -> unknown sheet {q['sheet']}")
    for s in B.load("structure/sheets.json")["sheets"]:
        for q in s.get("applies_if", []):
            if q not in qids:
                fail(f"federal: sheet {s['id']} applies_if unknown {q}")
    names = set()
    for d in B.load("structure/documents.json")["documents"]:
        if d["doc"] in names:
            fail(f"federal: duplicate document {d['doc']!r}")
        names.add(d["doc"])
        if d.get("folder") not in folder_ids:
            fail(f"federal: document {d['doc']!r} folder {d.get('folder')} unknown")
        if d["needs"] != "always" and any(n not in qids for n in d["needs"]):
            fail(f"federal: document {d['doc']!r} needs an unknown id")
        if not d.get("match"):
            fail(f"federal: document {d['doc']!r} has no match keywords")
    cf = B.load("structure/folders.json")["combined_forms"]["keywords"]
    for k, docs in cf.items():
        for n in docs:
            if n not in names:
                fail(f"folders.json combined_forms {k!r}: unknown document {n!r}")


# ---------------------------------------------------------------- 3. check a build
def recalc(path):
    out = tempfile.mkdtemp()
    r = subprocess.run(["soffice", "--headless", "--calc", "--convert-to", "xlsx", "--outdir", out, path],
                       capture_output=True, text=True, timeout=180)
    res = os.path.join(out, os.path.basename(path))
    if not os.path.exists(res):
        fail(f"{os.path.basename(path)}: LibreOffice recalc failed: {r.stderr[-300:]}")
        return None
    return res


ERR = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "#NUM!", "#NULL!")
NAME_RE = re.compile(r"\b([QYT]_[A-Za-z0-9_]+)\b")


def check(path, label, do_recalc=True):
    wb = load_workbook(path)
    names = set(wb.defined_names.keys())
    # formulas reference only existing names; no leftover placeholders
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                v = c.value
                if isinstance(v, str):
                    if v.startswith("="):
                        for n in NAME_RE.findall(v):
                            if n not in names:
                                fail(f"{label}: {ws.title}!{c.coordinate} uses missing name {n}")
                    m = re.search(r"\{[a-z][a-z0-9_]*\}", v)
                    if m:
                        fail(f"{label}: {ws.title}!{c.coordinate} placeholder left: {m.group(0)}")
    # links
    tabs = set(wb.sheetnames)
    start, scr = wb["Start Here"], wb["Screening"]
    start_not, scr_not = set(), set()
    for ws, col in ((start, 1), (scr, 5)):
        for row in ws.iter_rows(min_col=col, max_col=col):
            c = row[0]
            if c.hyperlink is not None:
                h = c.hyperlink
                exp = "'" + str(c.value).replace("'", "''") + "'!A1"
                if h.location != exp or h.target or h.display != c.value or c.value not in tabs:
                    fail(f"{label}: bad link {ws.title}!{c.coordinate} {c.value!r} loc={h.location!r}")
            elif isinstance(c.value, str) and c.value.endswith(": not included)"):
                (start_not if ws is start else scr_not).add(c.value)
    if start_not != scr_not:
        fail(f"{label}: Start Here not-included {sorted(start_not)} != Screening {sorted(scr_not)}")
    for t in wb.sheetnames:
        if t == "Start Here":
            continue
        if not any(c.value == t and c.hyperlink is not None for c in start["A"]):
            fail(f"{label}: Start Here has no link to {t}")
    # recalculated values
    rc = recalc(path) if do_recalc else None
    if not rc:
        return
    wv = load_workbook(rc, data_only=True)
    nerr = 0
    for ws in wv.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value in ERR:
                    nerr += 1
                    if nerr <= 5:
                        fail(f"{label}: {ws.title}!{c.coordinate} = {c.value}")
    dc = wv["Document Checklist"]
    for r in range(5, dc.max_row + 1):
        if dc.cell(r, 1).value and dc.cell(r, 8).value not in (0, None):
            fail(f"{label}: Files count not 0 on row {r}")
    shutil.rmtree(os.path.dirname(rc), ignore_errors=True)
    return nerr


PLUGIN = os.path.join(HERE, "..", "plugins", "tax-intake-organizer-ca")
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico")
TEXT_EXT = (".md", ".txt", ".json", ".yaml", ".yml") + IMAGE_EXT
SIZE_LIMIT = 500 * 1024


def upload_problems(plugins_dir):
    """Claude's Customize > Plugins > Upload refuses a plugin description over 500 characters
    and angle brackets in a SKILL.md description."""
    bad = []
    for name in sorted(os.listdir(plugins_dir)):
        root = os.path.join(plugins_dir, name)
        with open(os.path.join(root, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            n = len(json.load(f)["description"])
        if n > 500:
            bad.append(f"{name}: plugin description is {n} characters, over 500")
        for dp, _, fs in os.walk(os.path.join(root, "skills")):
            if "SKILL.md" in fs:
                with open(os.path.join(dp, "SKILL.md"), encoding="utf-8") as f:
                    front = f.read().split("---\n")[1]
                if "<" in front or ">" in front:
                    bad.append(f"{name}: angle brackets in the SKILL.md front matter")
    return bad


def lint_package():
    """Plugin directory policy for non-verified orgs: only text/JSON/YAML/images, and the
    files other than images at most 500 KiB together."""
    total = 0
    for dp, _, fs in os.walk(PLUGIN):
        for f in fs:
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, PLUGIN)
            low = f.lower()
            if not low.endswith(TEXT_EXT) and f != "LICENSE":
                fail(f"package: {rel} is not an accepted file type")
            with open(p, "rb") as fh:
                if fh.read(2) == b"#!":
                    fail(f"package: {rel} starts with #!")
            if not low.endswith(IMAGE_EXT):
                total += os.path.getsize(p)
    print(f"  plugin size (non-image): {total / 1024:.1f} KiB of {SIZE_LIMIT // 1024} KiB")
    if total > SIZE_LIMIT:
        fail(f"package: non-image files total {total / 1024:.1f} KiB, over 500 KiB")
    for b in upload_problems(os.path.join(B.ROOT, "..", "..", "..")):
        fail("package: " + b)
    import format_json
    for p in format_json.files():
        with open(p, encoding="utf-8") as fh:
            s = fh.read()
        if s != format_json.fmt(json.loads(s)):
            fail(f"package: {os.path.relpath(p, PLUGIN)} needs dev/format_json.py")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provinces")
    ap.add_argument("--keep")
    ap.add_argument("--no-recalc", action="store_true")
    a = ap.parse_args()
    out = a.keep or tempfile.mkdtemp()
    os.makedirs(out, exist_ok=True)
    fed = B.load(f"config/federal/{YEAR}.json")
    fed_keys = {v["key"] for v in fed["values"]}
    fed_sheet_ids = {s["id"] for s in B.load("structure/sheets.json")["sheets"]}
    folder_ids = {f["id"] for f in B.load("structure/folders.json")["folders"]}
    fed_qids = {q["id"] for q in B.load("structure/screening.json")["questions"]}
    provs = a.provinces.split(",") if a.provinces else province_codes()

    print("Lint")
    lint_package()
    if subprocess.run([sys.executable, os.path.join(HERE, "build_editions.py"), "--check"]).returncode:
        fail("editions: dev/build_editions.py --check failed")
    lint_federal(fed_keys)
    for st in provs:
        if os.path.exists(os.path.join(B.ROOT, f"config/provinces/{st}/{YEAR}.json")):
            lint(st, fed_keys, fed_sheet_ids, folder_ids, fed_qids)
    lint_documents()
    import test_file_names
    test_file_names.run(fail)

    builds = [("blank", None, True)]
    builds += [(st, B.all_yes_profile(st, YEAR), False) for st in provs]
    if "QC" not in provs:
        builds.append(("QC-placeholder", B.all_yes_profile("QC", YEAR), False))
    ex = B.load("examples/sample-profile.json")
    builds.append(("example-profile", ex, False))
    print("Build and check")
    for name, prof, blank in builds:
        path = os.path.join(out, f"test-{name}.xlsx")
        try:
            info = B.build(prof, YEAR, path, blank=blank)
        except Exception as e:  # noqa: BLE001
            fail(f"{name}: build error {type(e).__name__}: {e}")
            continue
        n = check(path, name, not a.no_recalc)
        print(f"  {name}: {len(info['sheets'])} sheets, {info['questions']} questions, "
              f"{info['documents']} documents" + ("" if a.no_recalc else f", formula errors {n}"))
    if not a.no_recalc:
        import test_one_workbook
        test_one_workbook.run(fail)
    print()
    if FAILS:
        print(f"{len(FAILS)} problem(s)")
        sys.exit(1)
    print("All checks passed")


if __name__ == "__main__":
    main()
