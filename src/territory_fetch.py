"""Fetch current STFC territory ownership for an alliance tag.

Uses the public (no auth) endpoint that territory.lol already calls:
  GET https://api.stfc.pro/stfc_territories

Name/tier/defence windows from territory.lol static data (no API key):
  GET https://territory.lol/data/static_{us,eu,apac}.json
"""

from __future__ import annotations

import json
import logging
import urllib.request
from datetime import datetime, timedelta, timezone
from typing import Any

logger = logging.getLogger(__name__)

STFC_TERRITORIES_URL = "https://api.stfc.pro/stfc_territories"
STATIC_URLS = {
    "US": "https://territory.lol/data/static_us.json",
    "EU": "https://territory.lol/data/static_eu.json",
    "APAC": "https://territory.lol/data/static_apac.json",
}
WEEKDAY_NAMES = ("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")
USER_AGENT = "seven-of-nine/2.0 (+https://github.com/ComputerEndProgram/Seven-of-Nine)"


def http_get_json(url: str) -> Any:
    req = urllib.request.Request(
        url,
        headers={"Accept": "application/json", "User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def short_name(raw: str) -> str:
    # "Tier 1_ Zone 26 - Thaylen" -> "Thaylen"
    if " - " in raw:
        return raw.rsplit(" - ", 1)[-1].strip()
    return raw


def static_url_for_region(region: str | None) -> str:
    key = (region or "US").upper()
    return STATIC_URLS.get(key, STATIC_URLS["US"])


def game_weekday_to_python(weekday: int) -> int:
    """Convert territory.lol weekday (0=Sun..6=Sat) to Python weekday (0=Mon..6=Sun)."""
    return (int(weekday) + 6) % 7


def next_defence_utc(
    weekday: int,
    start_hour: int,
    start_minute: int = 0,
    *,
    from_dt: datetime | None = None,
) -> datetime:
    """Next takeover start in UTC.

    weekday: 0=Sun .. 6=Sat (territory.lol / game JSON)
    Mirrors territory.lol recalcTerritoryDatesUTC().
    """
    base = (from_dt or datetime.now(timezone.utc)).astimezone(timezone.utc)
    base = base.replace(second=0, microsecond=0)
    iso_weekday = 7 if weekday == 0 else weekday  # Mon=1 .. Sun=7
    day_diff = iso_weekday - base.isoweekday()
    candidate = base.replace(hour=start_hour, minute=start_minute) + timedelta(days=day_diff)
    if candidate <= base:
        candidate += timedelta(weeks=1)
    return candidate


def load_territory_meta(region: str | None) -> dict[int, dict[str, Any]]:
    static = http_get_json(static_url_for_region(region))
    out: dict[int, dict[str, Any]] = {}
    for tid, info in static.get("territories", {}).items():
        name = info.get("name", str(tid))
        period = (info.get("takeover_periods") or [None])[0] or {}
        out[int(tid)] = {
            "name": short_name(name),
            "full_name": name,
            "tier": info.get("tier"),
            "defence_weekday": period.get("weekday"),
            "defence_hour": period.get("start_hour"),
            "defence_minute": 0,
            "defence_duration_min": period.get("duration"),
        }
    return out


def fetch_live_territories(rows: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Fetch (or reuse) the full live ownership list."""
    if rows is not None:
        return rows
    return http_get_json(STFC_TERRITORIES_URL)


def fetch_alliance_territories(
    server: int,
    tag: str,
    region: str | None = None,
    rows: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Return enriched territories owned by tag on server.

    region: preferred static metadata region (US/EU/APAC). If omitted, inferred
    from the first owned territory row.
    rows: optional pre-fetched live ownership list to avoid repeated downloads.
    """
    live = fetch_live_territories(rows)
    tag_u = tag.upper()
    owned = [
        r for r in live if r.get("server") == server and (r.get("tag") or "").upper() == tag_u
    ]
    meta_region = (region or (owned[0].get("region") if owned else None) or "US").upper()
    meta = load_territory_meta(meta_region)
    now = datetime.now(timezone.utc)
    result = []
    for r in owned:
        tid = int(r["territory"])
        m = meta.get(tid, {})
        wd = m.get("defence_weekday")
        hour = m.get("defence_hour")
        minute = m.get("defence_minute") or 0
        duration = m.get("defence_duration_min")
        next_start = None
        next_end = None
        if wd is not None and hour is not None:
            next_start = next_defence_utc(int(wd), int(hour), int(minute), from_dt=now)
            if duration is not None:
                next_end = next_start + timedelta(minutes=int(duration))
        result.append(
            {
                "server": server,
                "region": r.get("region") or meta_region,
                "tag": r.get("tag"),
                "territory_id": tid,
                "name": m.get("name"),
                "tier": m.get("tier"),
                "defence_weekday": wd,
                "defence_weekday_python": game_weekday_to_python(wd) if wd is not None else None,
                "defence_weekday_name": WEEKDAY_NAMES[wd]
                if isinstance(wd, int) and 0 <= wd <= 6
                else None,
                "defence_time_utc": (
                    f"{int(hour):02d}:{int(minute):02d}" if hour is not None else None
                ),
                "defence_hour": int(hour) if hour is not None else None,
                "defence_minute": int(minute),
                "defence_duration_min": duration,
                "next_defence_start_utc": next_start.isoformat() if next_start else None,
                "next_defence_end_utc": next_end.isoformat() if next_end else None,
            }
        )
    result.sort(
        key=lambda x: (
            x["next_defence_start_utc"] or "9999",
            -(x["tier"] or 0),
            x["name"] or "",
            x["territory_id"],
        )
    )
    return result
