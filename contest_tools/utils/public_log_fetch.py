# contest_tools/utils/public_log_fetch.py
#
# Unified public archive index lookup and download with per-callsign results.
#
# Copyright (c) 2025 Mark Bailey, KD4D
# License: MPL 2.0

from __future__ import annotations

import logging
import os
from dataclasses import dataclass, field
from typing import List, Optional

from contest_tools.utils.log_fetcher import (
    ARRL_CONTEST_CODES,
    download_arrl_logs,
    download_cq160_logs,
    download_cqwpx_logs,
    download_iaru_logs,
    download_logs,
    fetch_arrl_log_index,
    fetch_cq160_log_index,
    fetch_cqwpx_log_index,
    fetch_iaru_log_index,
    fetch_log_index,
)

logger = logging.getLogger(__name__)


@dataclass
class CallsignFetchFailure:
    callsign: str
    reason: str  # not_in_archive | download_failed | archive_unavailable


@dataclass
class PublicLogDownloadResult:
    log_paths: List[str] = field(default_factory=list)
    failures: List[CallsignFetchFailure] = field(default_factory=list)
    index_size: int = 0


def fetch_archive_callsigns(
    contest: str, year: str, mode: Optional[str]
) -> List[str]:
    """Return sponsor index for contest/year (empty if unavailable)."""
    contest = (contest or "").strip()
    year = (year or "").strip()
    mode = (mode or "").strip() or None
    if not year:
        return []
    try:
        if contest == "CQ-WW" and mode:
            return fetch_log_index(year, mode)
        if contest in ("CQ-160-CW", "CQ-160-SSB"):
            m = "CW" if contest == "CQ-160-CW" else "SSB"
            return fetch_cq160_log_index(year, m)
        if contest == "CQ-WPX" and mode:
            return fetch_cqwpx_log_index(year, mode)
        if contest == "ARRL-10":
            code = ARRL_CONTEST_CODES.get("ARRL-10")
            return fetch_arrl_log_index(year, code) if code else []
        if contest in ("ARRL-DX-CW", "ARRL-DX-SSB"):
            code = ARRL_CONTEST_CODES.get(contest)
            return (
                fetch_arrl_log_index(year, code, contest_name=contest) if code else []
            )
        if contest in ("ARRL-SS-CW", "ARRL-SS-PH"):
            code = ARRL_CONTEST_CODES.get(contest)
            return fetch_arrl_log_index(year, code) if code else []
        if contest == "IARU-HF" or contest.startswith("WRTC"):
            return fetch_iaru_log_index(year)
    except Exception as e:
        logger.exception(
            "Archive index fetch failed contest=%s year=%s mode=%s: %s",
            contest,
            year,
            mode,
            e,
        )
        raise
    return []


def _normalize_callsign_set(callsigns: List[str]) -> set:
    return {c.strip().upper() for c in callsigns if c and str(c).strip()}


def download_public_logs(
    contest: str,
    year: str,
    mode: Optional[str],
    callsigns: List[str],
    output_dir: str,
    archive_index: Optional[List[str]] = None,
) -> PublicLogDownloadResult:
    """
    Download logs for callsigns. Uses archive_index when provided to flag
    not_in_archive before HTTP; still attempts download for mapped ARRL flows.
    """
    result = PublicLogDownloadResult()
    if archive_index is None:
        archive_index = fetch_archive_callsigns(contest, year, mode)
    index_upper = _normalize_callsign_set(archive_index)
    result.index_size = len(index_upper)

    requested = [c.strip().upper() for c in callsigns if c and str(c).strip()]
    if not requested:
        return result

    if result.index_size == 0:
        for call in requested:
            result.failures.append(
                CallsignFetchFailure(call, "archive_unavailable")
            )
        return result

    to_download: List[str] = []
    for call in requested:
        if call not in index_upper:
            result.failures.append(CallsignFetchFailure(call, "not_in_archive"))
        else:
            to_download.append(call)

    if not to_download:
        return result

    try:
        if contest == "CQ-WW" and mode:
            paths = download_logs(to_download, year, mode, output_dir)
        elif contest in ("CQ-160-CW", "CQ-160-SSB"):
            m = "CW" if contest == "CQ-160-CW" else "SSB"
            paths = download_cq160_logs(to_download, year, m, output_dir)
        elif contest == "CQ-WPX" and mode:
            paths = download_cqwpx_logs(to_download, year, mode, output_dir)
        elif contest == "ARRL-10":
            code = ARRL_CONTEST_CODES.get("ARRL-10")
            paths = (
                download_arrl_logs(to_download, year, code, output_dir)
                if code
                else []
            )
        elif contest in ("ARRL-DX-CW", "ARRL-DX-SSB"):
            code = ARRL_CONTEST_CODES.get(contest)
            paths = (
                download_arrl_logs(
                    to_download, year, code, output_dir, contest_name=contest
                )
                if code
                else []
            )
        elif contest in ("ARRL-SS-CW", "ARRL-SS-PH"):
            code = ARRL_CONTEST_CODES.get(contest)
            paths = (
                download_arrl_logs(to_download, year, code, output_dir)
                if code
                else []
            )
        elif contest == "IARU-HF" or contest.startswith("WRTC"):
            paths = download_iaru_logs(to_download, year, output_dir)
        else:
            for call in to_download:
                result.failures.append(
                    CallsignFetchFailure(call, "archive_unavailable")
                )
            return result
    except Exception as e:
        logger.exception("Public log download batch failed: %s", e)
        for call in to_download:
            if not any(f.callsign == call for f in result.failures):
                result.failures.append(
                    CallsignFetchFailure(call, "download_failed")
                )
        return result

    downloaded = {
        os.path.splitext(os.path.basename(p))[0].upper() for p in paths
    }
    result.log_paths = paths
    for call in to_download:
        if call not in downloaded:
            result.failures.append(
                CallsignFetchFailure(call, "download_failed")
            )
    return result


def format_fetch_error_message(
    contest: str,
    year: str,
    result: PublicLogDownloadResult,
) -> str:
    if not result.failures:
        return "Public log fetch failed."

    lines = [f"Could not fetch all requested logs for {contest} ({year}):"]
    reason_text = {
        "not_in_archive": "callsign not listed in the public archive for this year",
        "download_failed": "download failed (network or sponsor error)",
        "archive_unavailable": "no public log index for this contest/year",
    }
    for f in result.failures:
        detail = reason_text.get(f.reason, f.reason)
        lines.append(f"  • {f.callsign}: {detail}")
    if result.log_paths:
        lines.append(
            f"\nDownloaded {len(result.log_paths)} log(s); analysis was not started because "
            "one or more requested logs failed."
        )
    return "\n".join(lines)