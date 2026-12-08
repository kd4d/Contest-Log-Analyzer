# Release Notes: v1.0.0-alpha.22

**Release Date:** December 8, 2025  
**Tag:** `v1.0.0-alpha.22`

**Note:** These release notes cover changes since `v1.0.0-alpha.21`.

---

## Summary

This release fixes the **QSO Dashboard → Strategy → Rate Differential → Bar Graph** view when changing bands or QSO vs Points: the dashboard already selected per-band JSON URLs, but **rate charts were only generated for All bands**. Report generation now emits **All + each contest band** (and QSO and Points metrics where applicable), matching cumulative difference plots.

---

## Fixed

### Per-Band Rate Charts (Bar Graph)
- **Symptom:** Band buttons on Rate Differential did not change the Bar Graph; QSO/Points toggles could appear unchanged when the underlying chart was always the All-bands file.
- **Cause:** `chart_rate` produced a single HTML/JSON pair per metric using unfiltered time-series data and `build_filename(..., "All", ...)`.
- **Fix:** Loop `['All'] + valid_bands` (multi-band contests), call `_get_cached_ts_data(band_filter=...)` per slice, write one chart per band/metric; skip empty per-band slices with no hourly activity.

---

## Changed

None beyond the fix above.

---

## Added

None in this release.

---

## Technical Details

### Key Files
- `contest_tools/reports/chart_rate.py` – per-band generation via `_generate_single_chart()` and band/metric loops.

### Dashboard
- No template changes required: `web_app/analyzer/views.py` and `qso_dashboard.html` already map `chart_rate_qsos_*` / `chart_rate_points_*` filenames to `band:all`, `band:20`, etc.

---

## Known Issues

None in this release.

---

## Migration Notes

No database migration required. **Re-run analysis** on existing sessions so new per-band rate chart files are written to the session manifest.

---

## Documentation

- CHANGELOG.md updated with [1.0.0-alpha.22].
- Release notes, announcement, and VPS update instructions added for v1.0.0-alpha.22.