"""Simulated sensor -> validate -> store (SQLite) -> display (HTML). Standard library only."""
import csv, html, sqlite3, sys
from datetime import datetime
from pathlib import Path

FIELDS = ["timestamp", "sensor_id", "watts", "voltage", "status"]
LIMITS = {"watts": (0, 500), "voltage": (0, 12)}
STATUSES = {"open", "pending", "closed"}

def check(row):
    missing = [f for f in FIELDS if not (row.get(f) or "").strip()]
    if missing:
        return "missing: " + ", ".join(missing)
    try:
        datetime.strptime(row["timestamp"], "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return "bad timestamp"
    for field, (low, high) in LIMITS.items():
        try:
            value = float(row[field])
        except ValueError:
            return field + " is not a number"
        if not low <= value <= high:
            return f"{field} outside {low}-{high}"
    if row["status"] not in STATUSES:
        return "unknown status"
    return ""

def run(source, outdir="output"):
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    with open(source, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    good, bad, seen = [], [], set()
    for row in rows:
        reason = check(row)
        key = (row.get("timestamp"), row.get("sensor_id"))
        if not reason and key in seen:
            reason = "duplicate reading"
        if reason:
            bad.append({**{k: row.get(k) for k in FIELDS}, "reason": reason})
        else:
            seen.add(key)
            good.append(row)

    db = sqlite3.connect(out / "energy.db")
    db.execute("DROP TABLE IF EXISTS readings")
    db.execute("CREATE TABLE readings(timestamp TEXT, sensor_id TEXT, watts REAL, voltage REAL, status TEXT)")
    db.executemany("INSERT INTO readings VALUES(?,?,?,?,?)", [[r[f] for f in FIELDS] for r in good])
    db.commit()
    summary = db.execute("SELECT sensor_id, COUNT(*), ROUND(AVG(watts),1), MAX(watts), ROUND(AVG(voltage),1) "
                         "FROM readings GROUP BY sensor_id ORDER BY sensor_id").fetchall()
    db.close()

    with open(out / "rejected.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, FIELDS + ["reason"])
        writer.writeheader()
        writer.writerows(bad)

    head = ["Sensor", "Readings", "Avg W", "Max W", "Avg V"]
    table = "<tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr>"
    table += "".join("<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in r) + "</tr>" for r in summary)
    (out / "dashboard.html").write_text(
        "<!doctype html><meta charset='utf-8'><title>Energy dashboard</title>"
        "<style>body{font-family:sans-serif;margin:2em}td,th{border:1px solid #999;padding:6px 12px}table{border-collapse:collapse}</style>"
        f"<h1>Energy monitoring (synthetic data)</h1><p>Total: {len(rows)} | Stored: {len(good)} | Rejected: {len(bad)}</p>"
        f"<table>{table}</table>", encoding="utf-8")
    return len(rows), good, bad

if __name__ == "__main__":
    total, good, bad = run(sys.argv[1] if len(sys.argv) > 1 else "input/practice-data.csv")
    print(f"Total: {total}  Stored: {len(good)}  Rejected: {len(bad)}")
