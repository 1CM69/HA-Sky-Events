"""Sky Events: sun, moon and eclipse sensors for your home location."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_CORE_CONFIG_UPDATE, Platform
from homeassistant.core import Event, HomeAssistant
from homeassistant.helpers.event import async_track_time_change

from .const import DOMAIN
from .coordinator import SkyCoordinator
from .iss_coordinator import IssCoordinator

PLATFORMS = [Platform.IMAGE, Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = SkyCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    # Separate, so a failed download never affects the other sensors
    iss = IssCoordinator(hass, entry)
    await iss.async_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = iss

    async def refresh(_: Event | object) -> None:
        await coordinator.async_request_refresh()
        await iss.async_request_refresh()

    # Location/time zone changes, and the start of each new day
    entry.async_on_unload(hass.bus.async_listen(EVENT_CORE_CONFIG_UPDATE, refresh))
    entry.async_on_unload(
        async_track_time_change(hass, refresh, hour=0, minute=0, second=5)
    )
    entry.async_on_unload(coordinator.cancel_event_refresh)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
