"""Upcoming events for the Next Event sensors."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone, tzinfo

import astronomy as ast

# (name, month, day of the evening the peak night starts, radiant declination)
# Peak dates shift by about a day from year to year.
METEOR_SHOWERS = (
    ("Quadrantids", 1, 3, 49),
    ("Lyrids", 4, 22, 34),
    ("Eta Aquariids", 5, 5, -1),
    ("Southern Delta Aquariids", 7, 30, -16),
    ("Perseids", 8, 12, 58),
    ("Orionids", 10, 21, 16),
    ("Leonids", 11, 17, 22),
    ("Geminids", 12, 13, 33),
    ("Ursids", 12, 22, 76),
)


def _time(value: datetime) -> ast.Time:
    u = value.astimezone(timezone.utc)
    return ast.Time.Make(u.year, u.month, u.day, u.hour, u.minute, u.second)


def _dt(value: ast.Time) -> datetime:
    return value.Utc().replace(tzinfo=timezone.utc, microsecond=0)


def _event(name: str, category: str, when: datetime, tz: tzinfo) -> dict:
    local = when.astimezone(tz)
    return {
        "name": name,
        "category": category,
        "date": local.date(),
        "time": local.strftime("%H:%M"),
        "sort": when,
    }


def _meteors(latitude: float, now: datetime, tz: tzinfo):
    today = now.astimezone(tz).date()
    for year in (today.year - 1, today.year, today.year + 1):
        for name, month, day, dec in METEOR_SHOWERS:
            # Skip showers whose radiant never gets 10 degrees above the horizon
            if 90 - abs(latitude - dec) < 10:
                continue
            night = date(year, month, day)
            # Keep it listed until noon the following day
            ends = datetime.combine(night + timedelta(days=1), time(12), tz)
            if ends >= now:
                yield {
                    "name": f"{name} meteor shower peak",
                    "category": "meteor_shower",
                    "date": night,
                    "time": None,
                    "sort": datetime.combine(night, time(21), tz),
                }


def _clock_changes(now: datetime, tz: tzinfo):
    step = timedelta(hours=1)
    before = now.astimezone(timezone.utc).replace(minute=0, second=0, microsecond=0)
    found = 0
    for _ in range(400 * 24):
        after = before + step
        old = before.astimezone(tz).utcoffset()
        new = after.astimezone(tz).utcoffset()
        if old != new:
            low, high = before, after
            while high - low > timedelta(minutes=1):
                mid = low + (high - low) / 2
                if mid.astimezone(tz).utcoffset() == old:
                    low = mid
                else:
                    high = mid
            when = high.replace(second=0, microsecond=0)
            if when >= now:
                way = "forward" if new > old else "back"
                event = _event(f"Clocks go {way} (DST)", "clock_change", when, tz)
                # Show the clock time as it reads just before the change
                wall = when + old
                event["date"], event["time"] = wall.date(), wall.strftime("%H:%M")
                yield event
                found += 1
                if found == 2:
                    return
        before = after


def _equinoxes(now: datetime, tz: tzinfo):
    for year in (now.year, now.year + 1):
        seasons = ast.Seasons(year)
        for name, value in (
            ("March equinox", seasons.mar_equinox),
            ("September equinox", seasons.sep_equinox),
        ):
            if _dt(value) >= now:
                yield _event(name, "equinox", _dt(value), tz)


def _earth_orbit(now: datetime, tz: tzinfo):
    apsis = ast.SearchPlanetApsis(ast.Body.Earth, _time(now))
    for _ in range(2):
        closest = apsis.kind == ast.ApsisKind.Pericenter
        name = "Earth closest to Sun" if closest else "Earth farthest from Sun"
        yield _event(name, "earth_orbit", _dt(apsis.time), tz)
        apsis = ast.NextPlanetApsis(ast.Body.Earth, apsis)


def _planets(now: datetime, tz: tzinfo):
    start = _time(now)
    for body in (
        ast.Body.Mars,
        ast.Body.Jupiter,
        ast.Body.Saturn,
        ast.Body.Uranus,
        ast.Body.Neptune,
    ):
        when = _dt(ast.SearchRelativeLongitude(body, 0, start))
        yield _event(f"{body.name} at opposition", "planet", when, tz)
    for body in (ast.Body.Mercury, ast.Body.Venus):
        best = ast.SearchMaxElongation(body, start)
        sky = "morning" if best.visibility == ast.Visibility.Morning else "evening"
        name = f"{body.name} best seen in {sky} sky"
        yield _event(name, "planet", _dt(best.time), tz)


def next_events(latitude: float, tz: tzinfo, now: datetime) -> dict:
    """Return the next event plus a short list of those that follow."""
    events = [
        *_meteors(latitude, now, tz),
        *_clock_changes(now, tz),
        *_equinoxes(now, tz),
        *_earth_orbit(now, tz),
        *_planets(now, tz),
    ]
    events.sort(key=lambda e: e["sort"])
    today = now.astimezone(tz).date()
    upcoming = [
        {
            "event": e["name"],
            "category": e["category"],
            "date": e["date"].isoformat(),
            "time": e["time"],
            "days_until": max((e["date"] - today).days, 0),
        }
        for e in events[:10]
    ]
    first = upcoming[0]
    return {
        "next_event": first["event"],
        "next_event_date": events[0]["date"],
        "next_event_category": first["category"],
        "next_event_time": first["time"],
        "next_event_days_until": first["days_until"],
        "upcoming_events": upcoming,
    }
