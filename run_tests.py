import csv
from pipeline import run

CASES = [
    ("T01", "Normal input", "input/practice-data.csv", 160, []),
    ("T02", "Missing or empty input", "tests/missing.csv", 0, ["missing: watts"]),
    ("T03", "Constraint violation", "tests/violation.csv", 0, ["watts outside 0-500"]),
]
with open("output/validation-results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
    for tid, name, source, stored, reasons in CASES:
        _, good, bad = run(source, f"output/{tid}")
        seen = [b["reason"] for b in bad]
        expected = f"stored={stored}; rejected={len(reasons)} {reasons}"
        observed = f"stored={len(good)}; rejected={len(bad)} {seen}"
        result = "PASS" if (len(good), seen) == (stored, reasons) else "FAIL"
        w.writerow([tid, name, expected, observed, result, f"output/{tid}/ and output/test-log.txt"])
        print(tid, name, "|", observed, "|", result)
