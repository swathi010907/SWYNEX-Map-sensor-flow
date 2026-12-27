# SWYNEX Task 1: Map sensor flow

Simulated energy monitoring project. All data is synthetic.

## Architecture
```mermaid
flowchart LR
    A["Simulated sensors (8)<br/>practice-data.csv"] --> B["Reader<br/>pipeline.py"]
    B --> C{"Validation"}
    C -->|valid| D[("SQLite<br/>energy.db")]
    C -->|invalid| E["rejected.csv<br/>with reason"]
    D --> F["Summary per sensor"]
    F --> G["dashboard.html"]
```

## Workflow (original to output)
`input/practice-data.csv` → validation → `output/energy.db` → `output/dashboard.html`. The original file is not modified.

## Run it (Python 3.8+, no extra packages)
    python pipeline.py
    python run_tests.py

## Inputs
| Field | Meaning |
|---|---|
| timestamp | ISO date/time, UTC |
| sensor_id | Synthetic identifier, kept as text |
| watts | Power in watts |
| voltage | Voltage, treated as volts |
| status | open / pending / closed |

The practice file has 160 records from 8 sensors, 1 to 7 January 2026. `tests/` holds two synthetic examples. `mock-input.json` is kept for reference and is not read by the script.

## Assumptions and decisions
- Valid ranges are my own assumptions: watts 0 to 500, voltage 0 to 12.
- Missing values are rejected with a reason, never filled in.
- A repeated timestamp and sensor_id pair is rejected.
- SQLite and a static HTML page keep the setup simple and local.

## Validation
Three cases: normal, missing value, out of range. Results are in `output/validation-results.csv` and `output/test-log.txt`.

## Limitations
- No physical sensor or network transmission; a CSV file stands in for the sensors.
- Batch processing only, and each run replaces the database.
- The dashboard is static, not live.
- The meaning of `status` is not defined in the supplied data.
- Energy (kWh) is not calculated, because readings are point values with no stated duration.
