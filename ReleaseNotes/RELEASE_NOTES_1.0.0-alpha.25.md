# Release Notes: v1.0.0-alpha.25

**Release Date:** December 8, 2025  
**Tag:** `v1.0.0-alpha.25`

**Note:** Changes since `v1.0.0-alpha.24`.

---

## Fixed

### Public CQ WW fetch (empty year in POST)

- **Symptom:** `Analysis Failed` with `CQ-WW ()` and “no public log index” for known callsigns (e.g. KC1XX on 2026 CW).
- **Cause:** Hidden `fetch_year` / `fetch_callsigns` were only set in the Fetch button handler; native form submit (e.g. Enter in a callsign field) posted empty year while UI still showed valid callsigns.
- **Fix:** Guard form submit; sync hidden fields on contest/year/mode changes; Enter triggers Fetch & Analyze; CQ WW re-fetches index when year+mode are set; server `[DIAG]` logging for fetch parameters and index size.