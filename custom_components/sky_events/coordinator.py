"""Data coordinator for Sky Events."""

from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .astro import calculate
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class SkyCoordinator(DataUpdateCoordinator[dict]):
    """Recalculate every 5 minutes and just after each rise, set or transit."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(minutes=5),
        )
        self._unsub_event: CALLBACK_TYPE | None = None

    async def _async_update_data(self) -> dict:
        config = self.hass.config
        tz = await dt_util.async_get_time_zone(config.time_zone)
        data = await self.hass.async_add_executor_job(
            calculate,
            config.latitude,
            config.longitude,
            config.elevation,
            tz,
            dt_util.utcnow(),
        )
        self._schedule_event_refresh(data)
        return data

    @callback
    def _schedule_event_refresh(self, data: dict) -> None:
        self.cancel_event_refresh()
        events = [
            value
            for key, value in data.items()
            if value
            and (
                key in ("moonrise", "moonset")
                or key.endswith(("_rise", "_set", "_transit"))
            )
        ]
        if events:
            self._unsub_event = async_track_point_in_utc_time(
                self.hass, self._async_sky_event, min(events) + timedelta(seconds=30)
            )

    async def _async_sky_event(self, _now) -> None:
        self._unsub_event = None
        await self.async_request_refresh()

    @callback
    def cancel_event_refresh(self) -> None:
        if self._unsub_event:
            self._unsub_event()
            self._unsub_event = None
