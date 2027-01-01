"""Predict visible ISS passes. No Home Assistant imports, so it can be tested alone."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import math

import astronomy as ast
from sgp4.api import Satrec, jday

EARTH_KM = 6378.137
FLATTENING = 1 / 298.257223563
STANDARD_MAGNITUDE = -1.8  # ISS half lit at 1000 km
MIN_ELEVATION = 10.0
SUN_LIMIT = -6.0  # sky is dark enough once the sun is this far below the horizon
DAYS_AHEAD = 10
POINTS = (
    "N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW".split()
)


def _compass(azimuth: float) -> str:
    return POINTS[int((azimuth + 11.25) // 22.5) % 16]


def _gmst(jd: float) -> float:
    t = (jd - 2451545.0) / 36525
    seconds = (
        67310.54841
        + (876600 * 3600 + 8640184.812866) * t
        + 0.093104 * t * t
        - 6.2e-6 * t**3
    )
    return math.radians((seconds % 86400) / 240)


def _spin(v, angle: float):
    c, s = math.cos(angle), math.sin(angle)
    return (c * v[0] - s * v[1], s * v[0] + c * v[1], v[2])


def _dot(a, b) -> float:
    return sum(x * y for x, y in zip(a, b))


class _Site:
    def __init__(self, latitude: float, longitude: float, elevation: float) -> None:
        self.lat = math.radians(latitude)
        self.lon = math.radians(longitude)
        self.observer = ast.Observer(latitude, longitude, elevation)
        e2 = FLATTENING * (2 - FLATTENING)
        n = EARTH_KM / math.sqrt(1 - e2 * math.sin(self.lat) ** 2)
        h = elevation / 1000
        self.ecef = (
            (n + h) * math.cos(self.lat) * math.cos(self.lon),
            (n + h) * math.cos(self.lat) * math.sin(self.lon),
            (n * (1 - e2) + h) * math.sin(self.lat),
        )

    def look(self, sat: Satrec, when: datetime):
        """Return elevation, azimuth, range, ISS position and line of sight."""
        jd, fr = jday(
            when.year, when.month, when.day, when.hour, when.minute, when.second
        )
        error, position, _ = sat.sgp4(jd, fr)
        if error:
            return None
        theta = _gmst(jd + fr)
        site = _spin(self.ecef, theta)
        line = tuple(p - s for p, s in zip(position, site))
        x, y, z = _spin(line, -theta)
        sl, cl = math.sin(self.lat), math.cos(self.lat)
        so, co = math.sin(self.lon), math.cos(self.lon)
        east = -so * x + co * y
        north = -sl * co * x - sl * so * y + cl * z
        up = cl * co * x + cl * so * y + sl * z
        distance = math.sqrt(_dot(line, line))
        elevation = math.degrees(math.asin(up / distance))
        azimuth = math.degrees(math.atan2(east, north)) % 360
        return elevation, azimuth, distance, position, line


def _sun(site: _Site, when: datetime):
    """Sun altitude at the site, and the unit vector from Earth to the Sun."""
    t = ast.Time.Make(
        when.year, when.month, when.day, when.hour, when.minute, when.second
    )
    eq = ast.Equator(ast.Body.Sun, t, site.observer, True, True)
    altitude = ast.Horizon(t, site.observer, eq.ra, eq.dec, ast.Refraction.Airless)
    v = ast.RotateVector(
        ast.Rotation_EQJ_EQD(t), ast.GeoVector(ast.Body.Sun, t, True)
    )
    length = v.Length()
    return altitude.altitude, (v.x / length, v.y / length, v.z / length)


def _sample(site: _Site, sat: Satrec, when: datetime) -> dict | None:
    """Details of the ISS if it can be seen at this moment, otherwise None."""
    look = site.look(sat, when)
    if not look or look[0] < MIN_ELEVATION:
        return None
    elevation, azimuth, distance, position, line = look
    sun_altitude, sun = _sun(site, when)
    if sun_altitude > SUN_LIMIT:
        return None
    along = _dot(position, sun)
    if along < 0:
        off_axis = math.sqrt(max(_dot(position, position) - along * along, 0))
        if off_axis < EARTH_KM:
            return None  # in the Earth's shadow
    cos_phase = -_dot(sun, line) / distance
    phase = math.acos(max(-1.0, min(1.0, cos_phase)))
    lit = math.sin(phase) + (math.pi - phase) * math.cos(phase)
    magnitude = (
        STANDARD_MAGNITUDE
        + 5 * math.log10(distance / 1000)
        - 2.5 * math.log10(max(lit, 1e-3))
    )
    return {
        "time": when,
        "elevation": elevation,
        "azimuth": azimuth,
        "magnitude": magnitude,
        "declination": math.degrees(math.asin(line[2] / distance)),
    }


def _rating(magnitude: float, elevation: float) -> str:
    if magnitude <= -3 and elevation >= 50:
        return "Excellent"
    if magnitude <= -2 and elevation >= 30:
        return "Good"
    if magnitude <= -1:
        return "Fair"
    return "Poor"


def _describe(points: list[dict]) -> dict:
    first, last = points[0], points[-1]
    top = max(points, key=lambda p: p["elevation"])
    magnitude = min(p["magnitude"] for p in points)
    return {
        "start": first["time"],
        "end": last["time"],
        "duration": int((last["time"] - first["time"]).total_seconds()),
        "direction": _compass(first["azimuth"]),
        "start_azimuth": round(first["azimuth"]),
        "start_elevation": round(first["elevation"]),
        "start_declination": round(first["declination"], 1),
        "max_elevation": round(top["elevation"]),
        "max_time": top["time"],
        "max_direction": _compass(top["azimuth"]),
        "max_declination": round(top["declination"], 1),
        "end_direction": _compass(last["azimuth"]),
        "magnitude": round(magnitude, 1),
        "rating": _rating(magnitude, top["elevation"]),
    }


def visible_passes(
    line1: str,
    line2: str,
    latitude: float,
    longitude: float,
    elevation: float,
    now: datetime,
    count: int = 10,
) -> list[dict]:
    """Visible passes that have not yet finished, soonest first."""
    sat = Satrec.twoline2rv(line1, line2)
    site = _Site(latitude, longitude, elevation)
    step = timedelta(seconds=30)
    fine = timedelta(seconds=2)
    # Start a little early so a pass already under way keeps its true start
    when = now.astimezone(timezone.utc).replace(microsecond=0) - timedelta(minutes=12)
    end = now + timedelta(days=DAYS_AHEAD)
    passes: list[dict] = []
    while when < end and len(passes) < count:
        look = site.look(sat, when)
        if not look or look[0] < 0:
            when += step
            continue
        # Above the horizon: go through this pass closely
        points: list[dict] = []
        t = when - step
        while True:
            look = site.look(sat, t)
            if not look or (look[0] < 0 and t > when):
                break
            point = _sample(site, sat, t)
            if point:
                points.append(point)
            t += fine
        if points and points[-1]["time"] >= now:
            found = _describe(points)
            if found["duration"] >= 30:
                passes.append(found)
        when = t + step
    return passes
