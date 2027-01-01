"""Fetch the ISS orbit and keep the list of visible passes up to date."""

from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .iss import visible_passes

_LOGGER = logging.getLogger(__name__)

URL = "https://celestrak.org/NORAD/elements/gp.php?CATNR=25544&FORMAT=TLE"
REFRESH = timedelta(hours=12)
RETRY = timedelta(hours=3)  # CelesTrak asks for no more than one request per 2 hours
EXPIRED = timedelta(days=14)


class IssCoordinator(DataUpdateCoordinator[list]):
    """Orbit data is downloaded twice a day; passes are worked out locally."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}_iss",
            update_interval=timedelta(minutes=5),
        )
        self._store: Store = Store(hass, 1, f"{DOMAIN}_iss")
        self._orbit: dict | None = None

    async def _async_fetch(self) -> None:
        now = dt_util.utcnow()
        if self._orbit is None:
            self._orbit = await self._store.async_load() or {}
        fetched = dt_util.parse_datetime(self._orbit.get("fetched", ""))
        tried = dt_util.parse_datetime(self._orbit.get("tried", ""))
        if (fetched and now - fetched < REFRESH) or (tried and now - tried < RETRY):
            return
        self._orbit["tried"] = now.isoformat()
        try:
            session = async_get_clientsession(self.hass)
            async with session.get(URL, timeout=30) as response:
                response.raise_for_status()
                text = await response.text()
            lines = [line.rstrip() for line in text.splitlines()]
            line1 = next(line for line in lines if line.startswith("1 25544"))
            line2 = next(line for line in lines if line.startswith("2 25544"))
        except Exception as err:  # keep using the stored orbit
            _LOGGER.warning("Could not download the ISS orbit: %s", err)
        else:
            self._orbit.update(line1=line1, line2=line2, fetched=now.isoformat())
        await self._store.async_save(self._orbit)

    async def _async_update_data(self) -> list:
        await self._async_fetch()
        now = dt_util.utcnow()
        fetched = dt_util.parse_datetime(self._orbit.get("fetched", ""))
        # Old orbit data gives wrong times, so show nothing rather than guess
        if not fetched or now - fetched > EXPIRED:
            return []
        config = self.hass.config
        return await self.hass.async_add_executor_job(
            visible_passes,
            self._orbit["line1"],
            self._orbit["line2"],
            config.latitude,
            config.longitude,
            config.elevation,
            now,
        )
