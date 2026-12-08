# contest_tools/utils/public_log_archive_years.py
#
# Bundled + writable cache of calendar years with public log indexes per contest key.
#
# Copyright (c) 2025 Mark Bailey, KD4D
# License: MPL 2.0

from __future__ import annotations

import json
import logging
import os
import time
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional, Tuple

from contest_tools.utils.log_fetcher import (
    ARRL_CONTEST_CODES,
    fetch_arrl_log_index,
    fetch_cq160_log_index,
    fetch_cqwpx_log_index,
    fetch_iaru_log_index,
    fetch_log_index,
)

logger = logging.getLogger(__name__)

SCHEMA_VERSION = 1
BUNDLED_FILENAME = "public_log_archive_years.json"
OVERLAY_FILENAME = "public_log_archive_years.local.json"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def bundled_path(root_input: str) -> str:
    return os.path.join(root_input, "data", BUNDLED_FILENAME)


def overlay_path(root_input: str) -> str:
    return os.path.join(root_input, "data", "cache", OVERLAY_FILENAME)


def cache_key_for_fetch(contest: str, mode: Optional[str]) -> Optional[str]:
    """Map home-page fetch contest (+ mode) to JSON cache key."""
    if contest == "CQ-WW" and mode:
        return f"CQ-WW:{mode}"
    if contest == "CQ-WPX" and mode:
        return f"CQ-WPX:{mode}"
    if contest in ("CQ-160-CW", "CQ-160-SSB"):
        return contest
    if contest in ARRL_CONTEST_CODES or contest == "IARU-HF":
        return contest
    if contest.startswith("WRTC"):
        return "WRTC-2026"
    return None


def _load_json_file(path: str) -> Dict[str, Any]:
    if not os.path.isfile(path):
        return {"schema_version": SCHEMA_VERSION, "generated_utc": None, "entries": {}}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_overlay(path: str, doc: Dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2)
        f.write("\n")


def _merge_entry(
    bundled: Dict[str, Any], overlay: Dict[str, Any], key: str
) -> Dict[str, Any]:
    b = bundled.get(key, {})
    o = overlay.get(key, {})
    years = sorted(
        {int(y) for y in b.get("years", [])} | {int(y) for y in o.get("years", [])},
        reverse=True,
    )
    scan_floor = o.get("scan_floor") or b.get("scan_floor") or 2005
    return {
        "years": years,
        "scan_floor": int(scan_floor),
        "last_probe_utc": o.get("last_probe_utc") or b.get("last_probe_utc"),
        "last_probe_mode": o.get("last_probe_mode") or b.get("last_probe_mode"),
    }


def load_merged_document(root_input: str) -> Dict[str, Any]:
    bundled = _load_json_file(bundled_path(root_input))
    overlay = _load_json_file(overlay_path(root_input))
    b_entries = bundled.get("entries", {})
    o_entries = overlay.get("entries", {})
    keys = set(b_entries) | set(o_entries)
    merged_entries = {k: _merge_entry(b_entries, o_entries, k) for k in keys}
    return {
        "schema_version": SCHEMA_VERSION,
        "generated_utc": bundled.get("generated_utc"),
        "entries": merged_entries,
    }


def get_years_list(root_input: str, contest: str, mode: Optional[str]) -> List[int]:
    key = cache_key_for_fetch(contest, mode)
    if not key:
        return []
    doc = load_merged_document(root_input)
    entry = doc.get("entries", {}).get(key, {})
    return [int(y) for y in entry.get("years", [])]


def get_years_for_ui(
    root_input: str, contest: str, mode: Optional[str]
) -> List[int]:
    """Year dropdown: for CQ-WW/CQ-WPX without mode yet, union cached years across modes."""
    if contest == "CQ-WW" and not mode:
        years: set = set()
        for m in ("CW", "SSB", "RTTY"):
            years.update(get_years_list(root_input, contest, m))
        return sorted(years, reverse=True)
    if contest == "CQ-WPX" and not mode:
        years = set()
        for m in ("CW", "SSB"):
            years.update(get_years_list(root_input, contest, m))
        return sorted(years, reverse=True)
    return get_years_list(root_input, contest, mode)


def _scan_floor_for_key(key: str, entry: Dict[str, Any]) -> int:
    if entry.get("scan_floor") is not None:
        return int(entry["scan_floor"])
    if key.startswith("CQ-WW:") or key.startswith("CQ-WPX:") or key.startswith("CQ-160"):
        return 2005
    if key == "ARRL-10":
        return 1990
    if key == "WRTC-2026":
        return 2010
    return 2000


def _year_has_logs(probe_fn: Callable[[str], List[str]], year: int) -> bool:
    try:
        return len(probe_fn(str(year))) > 0
    except Exception as e:
        logger.warning("[DIAG] Year probe failed for %s: %s", year, e)
        return False


def probe_fn_for_cache_key(key: str) -> Optional[Callable[[str], List[str]]]:
    if key.startswith("CQ-WW:"):
        mode = key.split(":", 1)[1]

        def _fn(y: str, m: str = mode) -> List[str]:
            return fetch_log_index(y, m)

        return _fn
    if key.startswith("CQ-WPX:"):
        mode = key.split(":", 1)[1]

        def _fn(y: str, m: str = mode) -> List[str]:
            return fetch_cqwpx_log_index(y, m)

        return _fn
    if key == "CQ-160-CW":

        def _fn(y: str) -> List[str]:
            return fetch_cq160_log_index(y, "CW")

        return _fn
    if key == "CQ-160-SSB":

        def _fn(y: str) -> List[str]:
            return fetch_cq160_log_index(y, "SSB")

        return _fn
    if key in ARRL_CONTEST_CODES:
        code = ARRL_CONTEST_CODES[key]
        name = key

        def _fn(y: str, c: str = code, n: str = name) -> List[str]:
            return fetch_arrl_log_index(y, c, contest_name=n)

        return _fn
    if key == "IARU-HF" or key == "WRTC-2026":
        return fetch_iaru_log_index
    return None


def refresh_years_on_public_fetch(
    root_input: str,
    contest: str,
    mode: Optional[str],
    delay_s: float = 0.0,
) -> List[int]:
    """
    At public-fetch time: probe current calendar year (if missing from cache)
    and one year below cache minimum (down to scan_floor). Updates writable overlay only.
    """
    key = cache_key_for_fetch(contest, mode)
    if not key:
        return []

    probe_fn = probe_fn_for_cache_key(key)
    if not probe_fn:
        return []

    bundled = _load_json_file(bundled_path(root_input))
    overlay = _load_json_file(overlay_path(root_input))
    b_entries = bundled.get("entries", {})
    o_entries = overlay.get("entries", {})
    merged = _merge_entry(b_entries, o_entries, key)
    years: List[int] = list(merged.get("years", []))
    scan_floor = _scan_floor_for_key(key, merged)
    ceiling = datetime.now(timezone.utc).year
    known = set(years)

    to_probe: List[int] = []
    if ceiling not in known:
        to_probe.append(ceiling)
    if known:
        lo = min(known)
        if lo > scan_floor:
            to_probe.append(lo - 1)
    else:
        to_probe.append(ceiling)
        if ceiling - 1 >= scan_floor:
            to_probe.append(ceiling - 1)

    for year in sorted(set(to_probe), reverse=True):
        if scan_floor <= year <= ceiling and _year_has_logs(probe_fn, year):
            known.add(year)
        if delay_s:
            time.sleep(delay_s)

    new_years = sorted(known, reverse=True)
    if new_years != years:
        o_entries[key] = {
            "years": new_years,
            "scan_floor": scan_floor,
            "last_probe_utc": _utc_now_iso(),
            "last_probe_mode": "fetch",
        }
        overlay["schema_version"] = SCHEMA_VERSION
        overlay["entries"] = o_entries
        _save_overlay(overlay_path(root_input), overlay)
        logger.info(
            "Updated public log year cache for %s: %s -> %s",
            key,
            len(years),
            len(new_years),
        )
    return new_years


# --- Maintainer probe helpers (used by scripts/probe_public_log_archive_years.py) ---

ProbeSpec = Tuple[str, int, Callable[[], Callable[[str], List[str]]]]


def build_probe_specs() -> List[ProbeSpec]:
    specs: List[ProbeSpec] = []

    for mode in ("CW", "SSB", "RTTY"):
        key = f"CQ-WW:{mode}"

        def _ww_factory(m: str = mode) -> Callable[[str], List[str]]:
            return lambda y: fetch_log_index(y, m)

        specs.append((key, 2005, _ww_factory))

    for mode in ("CW", "SSB"):
        key = f"CQ-WPX:{mode}"

        def _wpx_factory(m: str = mode) -> Callable[[str], List[str]]:
            return lambda y: fetch_cqwpx_log_index(y, m)

        specs.append((key, 2005, _wpx_factory))

    for contest, mode in (("CQ-160-CW", "CW"), ("CQ-160-SSB", "SSB")):
        key = contest

        def _160_factory(m: str = mode) -> Callable[[str], List[str]]:
            return lambda y: fetch_cq160_log_index(y, m)

        specs.append((key, 2005, _160_factory))

    for contest_name in (
        "ARRL-10",
        "ARRL-DX-CW",
        "ARRL-DX-SSB",
        "ARRL-SS-CW",
        "ARRL-SS-PH",
        "IARU-HF",
    ):
        code = ARRL_CONTEST_CODES.get(contest_name)
        if not code:
            continue
        key = contest_name
        cn = contest_name

        def _arrl_factory(
            c: str = code, name: str = cn
        ) -> Callable[[str], List[str]]:
            return lambda y: fetch_arrl_log_index(y, c, contest_name=name)

        floor = 1990 if contest_name == "ARRL-10" else 2000
        specs.append((key, floor, _arrl_factory))

    specs.append(("WRTC-2026", 2010, lambda: fetch_iaru_log_index))
    return specs


def scan_years_full(
    probe_fn: Callable[[str], List[str]],
    scan_floor: int,
    scan_ceiling: int,
    delay_s: float,
) -> List[int]:
    years: List[int] = []
    for year in range(scan_ceiling, scan_floor - 1, -1):
        if _year_has_logs(probe_fn, year):
            years.append(year)
        if delay_s:
            time.sleep(delay_s)
    return sorted(years, reverse=True)


def incremental_extend_maintainer(
    existing: List[int],
    probe_fn: Callable[[str], List[str]],
    scan_floor: int,
    scan_ceiling: int,
    delay_s: float,
) -> List[int]:
    """Maintainer incremental: current, year before min, and gap fill."""
    known = set(existing)
    to_probe: List[int] = []

    if scan_ceiling not in known:
        to_probe.append(scan_ceiling)
    if scan_ceiling - 1 not in known:
        to_probe.append(scan_ceiling - 1)

    if known:
        lo, hi = min(known), max(known)
        if lo > scan_floor:
            to_probe.append(lo - 1)
        for y in range(lo, hi + 1):
            if y not in known:
                to_probe.append(y)
    else:
        return scan_years_full(probe_fn, scan_floor, scan_ceiling, delay_s)

    for year in sorted(set(to_probe), reverse=True):
        if year < scan_floor or year > scan_ceiling:
            continue
        if _year_has_logs(probe_fn, year):
            known.add(year)
        if delay_s:
            time.sleep(delay_s)

    return sorted(known, reverse=True)