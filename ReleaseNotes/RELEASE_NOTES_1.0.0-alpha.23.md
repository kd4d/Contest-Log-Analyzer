# Release Notes: v1.0.0-alpha.23

**Release Date:** December 8, 2025  
**Tag:** `v1.0.0-alpha.23`

**Note:** Changes since `v1.0.0-alpha.22`.

---

## Summary

Public log retrieval now uses a **bundled year cache** (repo JSON) for the year dropdown, **lightweight archive probes** when a fetch is submitted, and **clear per-callsign errors** when downloads fail.

---

## Added

### Public log archive year cache
- `CONTEST_LOGS_REPORTS/data/public_log_archive_years.json` — seeded years per contest key (`CQ-WW:CW`, `ARRL-10`, etc.) with `scan_floor`.
- `GET /analyze/api/get_available_years/` — populates the home page year list from bundled + local overlay cache (no probe on dropdown change).
- Writable overlay: `data/cache/public_log_archive_years.local.json` under `CONTEST_INPUT_DIR`.
- On **public fetch submit**: at most two sponsor index probes (current year if missing; year before cache minimum), then merge into overlay.
- Maintainer script: `scripts/probe_public_log_archive_years.py` (refactored to shared `contest_tools.utils.public_log_archive_years`).

### Public fetch error handling
- `contest_tools.utils.public_log_fetch` — classifies `not_in_archive`, `download_failed`, and `archive_unavailable`; blocks analysis unless all requested callsigns download successfully.

---

## Changed

- Home page year dropdown no longer hardcodes 2025; loads from API when contest (and CQ mode when applicable) changes.
- `get_log_index` API routes through unified `fetch_archive_callsigns`.

---

## Fixed

None.