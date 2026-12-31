#!/usr/bin/env python3
"""Tests for the folder check's file-name rules (document-folder.md Step D.2). Not shipped.
Follows the written rules: which document a name counts for, and when to ask about it.

  python3 dev/test_file_names.py
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_test_workbook as B  # noqa: E402

YEAR = 2026


def compact(t):
    return re.sub(r"[^a-z0-9&]", "", t.lower())


def spans(kw, name):
    """Where a keyword appears in a name, by the short, form-number or plain rule."""
    k, low = compact(kw), name.lower()
    if len(k) <= 4:
        rx = r"(?<![a-z0-9])" + r"[-.()]*".join(map(re.escape, k)) + r"(?![a-z0-9])"
    else:
        rx = r"[^a-z0-9&]*".join(map(re.escape, k))
        if re.search(r"\d", k) and k[-1].isalpha():
            rx += r"(?![a-z])"
    return [m.span() for m in re.finditer(rx, low)]


def matches(name, docs):
    """[(length, start, keyword, document)] for every keyword in the name."""
    return [(len(compact(k)), s, e, k, d["doc"]) for d in docs for k in d["match"] for s, e in spans(k, name)]


def recognise(name, docs, combined):
    out = next((list(v) for k, v in combined.items() if spans(k, name)), [])
    hits = matches(name, docs)
    forms = [h for h in hits if re.search(r"\d", h[3])]
    if forms:
        best = max(forms, key=lambda h: (h[0], -h[1]))
    elif hits and not out:
        head = name.find(" - ") if " - " in name else len(name)
        best = max(hits, key=lambda h: (h[1] < head, h[0], -h[1]))
    else:
        return out
    return out + [best[4]] * (best[4] not in out)


def words_in(words, name):
    return [w for w in words if re.search(rf"(?<![a-z0-9]){re.escape(w)}(?![a-z0-9])", name.lower())]


def unclear(files, docs, cfg):
    """files: {relative path: size}. Returns {path: set of "what", "who", "version"}."""
    lists, comb = cfg["unclear_names"], cfg["combined_forms"]["keywords"]
    folder = {f["id"]: f["name"] for f in cfg["folders"]}
    by_doc = {d["doc"]: d for d in docs}
    stem = {f: os.path.splitext(os.path.basename(f))[0] for f in files}
    got = {f: recognise(s, docs, comb) for f, s in stem.items()}

    def base(s):
        s = re.sub(r"(\s*\(\d+\)|[\s_-]*copy(\s*\d+)?)$", "", s.lower())
        for w in lists["corrected"] + lists["maybe_corrected"]:
            s = re.sub(rf"(?<![a-z0-9]){w}(?![a-z0-9])", "", s)
        return compact(s)

    out = {}
    for f, s in stem.items():
        ask, hits = set(), matches(s, docs)
        forms = [h for h in hits if re.search(r"\d", h[3])]
        if not got[f]:
            ask.add("what")
        elif not any(spans(k, s) for k in comb):
            if all(h[3] in lists["vague_words"] for h in hits) and \
                    os.path.dirname(f) != folder[by_doc[got[f][0]]["folder"]]:
                ask.add("what")
            if any(a[4] != b[4] and a[2] <= b[1] for a in forms for b in forms):
                ask.add("what")
        for d in got[f]:
            if any(base(s) == compact(k) for k in by_doc[d]["match"]) and \
                    any(d in got[g] and base(stem[g]) != base(s) for g in files if g != f):
                ask.add("who")
        if not words_in(lists["corrected"], s) and (
                words_in(lists["maybe_corrected"], s)
                or any(base(stem[g]) == base(s) and files[g] != files[f] and got[f]
                       and not words_in(lists["corrected"], stem[g]) for g in files if g != f)):
            ask.add("version")
        if ask:
            out[f] = ask
    return out


def run(fail):
    cfg = B.load("structure/folders.json")
    comb = cfg["combined_forms"]["keywords"]
    docs = list(B.load("structure/documents.json")["documents"])
    for p in sorted(glob.glob(os.path.join(B.ROOT, f"config/provinces/*/{YEAR}.json"))):
        docs += B.load(os.path.relpath(p, B.ROOT))["documents"]
    n = 0

    def eq(got, want, what):
        nonlocal n
        n += 1
        if got != want:
            fail(f"file names: {what}: got {got!r}, expected {want!r}")

    T4, T4A, CPP = "T4 slips", "Pension and annuity slips (T4A)", "CPP / QPP and OAS slips (T4A(P), T4A(OAS))"
    T5, T5008 = "T5 slips", "T5008 slips and gain/loss reports"
    WD, RRSP = "RRSP, RRIF and FHSA withdrawal slips", "RRSP contribution receipts"
    for name, want in {
            "T4 - Acme - Alex": T4, "T4-Acme": T4, "T4_Acme_2026": T4, "T4.2026": T4, "T4 (1)": T4,
            "T4-corrected": T4, "Acme T4": T4, "T4 - Vision Critical": T4, "T4 - Hospital for Sick Children": T4,
            "T4 - Uber": T4, "T4 - Elections Canada": T4, "T4 - Movers Inc": T4, "T4 - Corporate Express": T4,
            "T4 - WSIB": T4, "T4 - Ramp Financial": T4, "T5 - Kraken": T5, "T5-TD": T5,
            "T5 - Capital Gains Fund": T5, "T5008 - Questrade": T5008,
            "T4A - Medical Council": T4A, "T4A-corrected": T4A, "T4A(P) - Service Canada": CPP, "T4A(OAS)": CPP,
            "T4A OAS": CPP, "T4AP": CPP, "T4A CPP 2026": CPP,
            "T4RSP - TD": WD, "T4 RSP - TD": WD, "T4RIF-RBC": WD, "RRSP receipt - TD": RRSP, "RRSP-TD": RRSP,
            "Donation - Hospital Foundation": "Donation receipts", "P&L 2026": "Business income and expense records",
            "Property tax - rental condo": "Property tax bills for each rental",
            "Property tax 2026": "Property tax bill for your main home",
            "T2202 - U of T": "Tuition slips (T2202)", "Notice of Assessment 2025": "Last year's Notice of Assessment"}.items():
        eq(recognise(name, docs, comb), [want], repr(name))
    eq(recognise("Tax package - Kraken", docs, comb), comb["tax package"], "a broker's name adds nothing to a package")
    for name in ("scan001", "RL-1 - Acme", "T45 Acme"):
        eq(recognise(name, docs, comb), [], repr(name))
    eq(recognise("Apt5 lease", docs, comb)[0].startswith("Rent receipts"), True, "'Apt5 lease' isn't a T5")
    # every keyword still finds its own document (or one that shares the keyword)
    for d in docs:
        for k in d["match"]:
            own = {x["doc"] for x in docs if any(compact(j) == compact(k) for j in x["match"])}
            eq(bool(set(recognise(k, docs, comb)) & own), True, f"keyword {k!r} of {d['doc']!r}")

    inc, inv, prop, uns = "02 Income/", "03 Investments/", "05 Home & Property/", "09 Unsorted/"
    for files, want in (
            ({uns + "scan001.pdf": 1}, {uns + "scan001.pdf": {"what"}}),
            ({prop + "Foreign.pdf": 1}, {prop + "Foreign.pdf": {"what"}}),
            ({inc + "Foreign.pdf": 1}, {}),
            ({inc + "RRSP.pdf": 1}, {inc + "RRSP.pdf": {"what"}}),
            ({inc + "T4 and T5.pdf": 1}, {inc + "T4 and T5.pdf": {"what"}}),
            ({inv + "T5 T5008 - TD.pdf": 1}, {inv + "T5 T5008 - TD.pdf": {"what"}}),
            ({inc + "T4A(P) - Service Canada.pdf": 1, inc + "T4RSP - TD.pdf": 1}, {}),
            ({inc + "T4.pdf": 1}, {}),
            ({inc + "T4.pdf": 1, inc + "T4 - Acme.pdf": 2}, {inc + "T4.pdf": {"who"}}),
            ({inc + "T4 - Acme.pdf": 1, inc + "T4 - Acme (1).pdf": 2},
             {inc + "T4 - Acme.pdf": {"version"}, inc + "T4 - Acme (1).pdf": {"version"}}),
            ({inc + "T4 - Acme.pdf": 1, inc + "T4 - Acme (1).pdf": 1}, {}),
            ({inc + "T4 - Acme.pdf": 1, inc + "T4 - Acme - amended.pdf": 2}, {}),
            ({inc + "T4 - Acme - cancelled.pdf": 1}, {inc + "T4 - Acme - cancelled.pdf": {"version"}}),
            ({inv + "Tax package - RBC.pdf": 1, prop + "Property tax 2026.pdf": 1, inc + "T4 - Uber.pdf": 1}, {})):
        eq(unclear(files, docs, cfg), want, f"questions for {sorted(files)}")
    print(f"  file names and questions: {n} checks")


if __name__ == "__main__":
    bad = []
    run(lambda m: (bad.append(m), print("  FAIL", m)))
    sys.exit(1 if bad else 0)
