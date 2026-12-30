"""Astronomy calculations. No Home Assistant imports, so it can be tested alone."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone, tzinfo

import astronomy as ast

from .const import MOON_PHASES, PLANETS
from .events import next_events

SUN = ast.Body.Sun
MOON = ast.Body.Moon
RISE = ast.Direction.Rise
SET = ast.Direction.Set


def _time(value: datetime) -> ast.Time:
    u = value.astimezone(timezone.utc)
    return ast.Time.Make(
        u.year, u.month, u.day, u.hour, u.minute, u.second + u.microsecond / 1e6
    )


def _dt(value: ast.Time | None) -> datetime | None:
    if value is None:
        return None
    return value.Utc().replace(tzinfo=timezone.utc, microsecond=0)


def _search(body, obs, direction, start: datetime, days: float) -> datetime | None:
    """Next rise or set after start (or previous one if days is negative)."""
    return _dt(ast.SearchRiseSet(body, obs, direction, _time(start), days))


def _altitude(body, obs, when: datetime) -> float:
    t = _time(when)
    eq = ast.Equator(body, t, obs, True, True)
    return ast.Horizon(t, obs, eq.ra, eq.dec, ast.Refraction.Normal).altitude


def _sun(obs, today: date, tz: tzinfo) -> dict:
    start = datetime.combine(today, time(), tz).astimezone(timezone.utc)
    end = datetime.combine(today + timedelta(days=1), time(), tz).astimezone(
        timezone.utc
    )
    length = (end - start).total_seconds() / 86400
    rise = _search(SUN, obs, RISE, start, length)
    sunset = _search(SUN, obs, SET, start, length)

    day_length = None
    if rise:
        following_set = _search(SUN, obs, SET, rise, 2)
        if following_set:
            day_length = (following_set - rise).total_seconds()
    elif not sunset:
        # Polar day or polar night
        noon = start + (end - start) / 2
        day_length = 86400 if _altitude(SUN, obs, noon) > 0 else 0

    return {"sunrise": rise, "sunset": sunset, "day_length": day_length}


def _phase(angle: float) -> str:
    """Principal phases last about a day; the rest of the month is in between."""
    nearest = round(angle / 90)
    if abs(angle - nearest * 90) <= 6.1:
        return MOON_PHASES[(nearest % 4) * 2]
    return MOON_PHASES[int(angle // 90) * 2 + 1]


def _moon(obs, now: datetime) -> dict:
    next_rise = _search(MOON, obs, RISE, now, 30)
    next_set = _search(MOON, obs, SET, now, 30)

    # If the moon is up now, measure the current pass, otherwise the next one.
    if next_set and (not next_rise or next_set < next_rise):
        pass_start = _search(MOON, obs, RISE, now, -30)
        pass_end = next_set
    else:
        pass_start = next_rise
        pass_end = _search(MOON, obs, SET, next_rise, 30) if next_rise else None

    up_length = None
    if pass_start and pass_end:
        up_length = (pass_end - pass_start).total_seconds()

    t = _time(now)
    angle = ast.MoonPhase(t)
    return {
        "moonrise": next_rise,
        "moonset": next_set,
        "moon_up_length": up_length,
        "moon_up_start": pass_start,
        "moon_up_end": pass_end,
        "moon_phase": _phase(angle),
        "moon_phase_angle": round(angle, 1),
        "next_full_moon": _dt(ast.SearchMoonPhase(180, t, 40)),
        "next_new_moon": _dt(ast.SearchMoonPhase(0, t, 40)),
        "moon_illumination": round(ast.Illumination(MOON, t).phase_fraction * 100, 1),
    }


def _transit(body, obs, now: datetime) -> datetime:
    """Next time the body crosses the meridian (highest point)."""
    return _dt(ast.SearchHourAngle(body, obs, 0, _time(now)).time)


def _planet_times(obs, now: datetime) -> dict:
    result = {}
    for name in PLANETS:
        body = getattr(ast.Body, name)
        key = name.lower()
        result[f"{key}_rise"] = _search(body, obs, RISE, now, 2)
        result[f"{key}_transit"] = _transit(body, obs, now)
        result[f"{key}_set"] = _search(body, obs, SET, now, 2)
    return result


def _solstices(latitude: float, today: date, tz: tzinfo) -> dict:
    result = {}
    north = latitude >= 0
    for key, attr in (
        ("longest_day", "jun_solstice" if north else "dec_solstice"),
        ("shortest_day", "dec_solstice" if north else "jun_solstice"),
    ):
        for year in (today.year, today.year + 1):
            when = _dt(getattr(ast.Seasons(year), attr)).astimezone(tz).date()
            if when >= today:
                result[key] = when
                break
    return result


def _visible(body, obs, start: datetime, end: datetime) -> list[datetime]:
    """Minutes between start and end when the body is above the horizon."""
    count = int((end - start).total_seconds() // 60)
    minutes = (start + timedelta(minutes=i) for i in range(count + 1))
    return [m for m in minutes if _altitude(body, obs, m) > 0]


def _overlaps(seen: list[datetime], start: datetime, end: datetime) -> bool:
    return any(start <= m <= end for m in seen)


def _eclipse(prefix: str, peak: datetime, kind: str, seen: list[datetime]) -> dict:
    # If maximum is below the horizon, report the visible moment closest to it
    best = min(seen, key=lambda m: abs(m - peak))
    if abs(best - peak) <= timedelta(minutes=1):
        best = peak
    return {
        f"{prefix}": best,
        f"{prefix}_type": kind,
        f"{prefix}_start": seen[0],
        f"{prefix}_end": seen[-1],
        f"{prefix}_maximum_visible": best == peak,
    }


def _solar_eclipse(obs, now: datetime) -> dict:
    """Next solar eclipse seen with the sun above the horizon."""
    info = ast.SearchLocalSolarEclipse(_time(now - timedelta(days=1)), obs)
    while True:
        seen = _visible(
            SUN, obs, _dt(info.partial_begin.time), _dt(info.partial_end.time)
        )
        if seen and seen[-1] >= now:
            break
        info = ast.NextLocalSolarEclipse(info.peak.time, obs)

    peak = _dt(info.peak.time)
    kind = info.kind.name.lower()
    # Only call it total or annular if that stage itself can be seen
    if info.total_begin and not _overlaps(
        seen, _dt(info.total_begin.time), _dt(info.total_end.time)
    ):
        kind = "partial"
    result = _eclipse("solar_eclipse", peak, kind, seen)
    result["solar_eclipse_obscuration"] = (
        round(info.obscuration * 100, 1)
        if result["solar_eclipse_maximum_visible"]
        else None
    )
    return result


def _lunar_eclipse(obs, now: datetime) -> dict:
    """Next lunar eclipse seen with the moon above the horizon."""
    info = ast.SearchLunarEclipse(_time(now - timedelta(days=1)))
    while True:
        peak = _dt(info.peak)
        half = timedelta(minutes=info.sd_penum)
        seen = _visible(MOON, obs, peak - half, peak + half)
        if seen and seen[-1] >= now:
            break
        info = ast.NextLunarEclipse(info.peak)

    kind = "penumbral"
    for name, minutes in (("total", info.sd_total), ("partial", info.sd_partial)):
        stage = timedelta(minutes=minutes)
        if minutes and _overlaps(seen, peak - stage, peak + stage):
            kind = name
            break
    return _eclipse("lunar_eclipse", peak, kind, seen)


def calculate(
    latitude: float, longitude: float, elevation: float, tz: tzinfo, now: datetime
) -> dict:
    """Return every value the sensors need."""
    obs = ast.Observer(latitude, longitude, elevation)
    today = now.astimezone(tz).date()
    solstices = _solstices(latitude, today, tz)
    for key in ("longest_day", "shortest_day"):
        solstices[f"{key}_length"] = _sun(obs, solstices[key], tz)["day_length"]
    data = {
        **_sun(obs, today, tz),
        **_moon(obs, now),
        "sun_transit": _transit(SUN, obs, now),
        "moon_transit": _transit(MOON, obs, now),
        **_planet_times(obs, now),
        **solstices,
        **_solar_eclipse(obs, now),
        **_lunar_eclipse(obs, now),
    }
    data.update(next_events(latitude, tz, now))
    return data
