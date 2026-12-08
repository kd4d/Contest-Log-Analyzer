# Public log archive years (bundled cache)

`public_log_archive_years.json` lists **calendar years** for which each public-fetch
contest key has a non-empty sponsor log index. Keys match the home-page fetch UI
(e.g. `CQ-WW:CW`, `ARRL-10`, `CQ-160-CW`).

## Regenerating

From repo root (uses network; be polite to public archives):

```text
C:\Users\mbdev\miniforge3\envs\cla\python.exe scripts/probe_public_log_archive_years.py --full
```

Incremental update (typical after a new contest year — one or two HTTP checks per key):

```text
C:\Users\mbdev\miniforge3\envs\cla\python.exe scripts/probe_public_log_archive_years.py
```

Optional: `--keys CQ-WW:CW ARRL-10` to refresh only selected keys.

## Runtime (web app)

- **Year dropdown:** `GET /analyze/api/get_available_years/?contest=…&mode=…` reads
  bundled JSON plus `data/cache/public_log_archive_years.local.json` (writable overlay).
- **On public log fetch** (after callsigns are submitted): probes at most **two** years
  (current calendar year if missing from cache; `min(years)-1` down to `scan_floor`),
  then merges into the overlay only.
- **Maintainer** `--full` / gap-fill incremental remains in `probe_public_log_archive_years.py`.

`scan_floor` is the lowest year to try when extending backward (e.g. CQ WW: 2005).