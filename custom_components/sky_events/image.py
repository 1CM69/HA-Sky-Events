"""Moon picture matching the current phase."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components.image import ImageEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .coordinator import SkyCoordinator
from .moon_image import moon_png


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    photo = await hass.async_add_executor_job(
        (Path(__file__).parent / "moon.jpg").read_bytes
    )
    async_add_entities([MoonImage(hass, entry.runtime_data, entry, photo)])


class MoonImage(CoordinatorEntity[SkyCoordinator], ImageEntity):
    _attr_has_entity_name = True
    _attr_name = "Moon Image"
    _attr_content_type = "image/png"

    def __init__(
        self,
        hass: HomeAssistant,
        coordinator: SkyCoordinator,
        entry: ConfigEntry,
        photo: bytes,
    ) -> None:
        self._photo = photo
        CoordinatorEntity.__init__(self, coordinator)
        ImageEntity.__init__(self, hass)
        self._attr_unique_id = f"{entry.entry_id}_moon_image"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Sky Events",
            entry_type=DeviceEntryType.SERVICE,
        )
        self._key = self._current_key()
        self._png: bytes | None = None
        self._attr_image_last_updated = dt_util.utcnow()

    def _current_key(self) -> tuple[float, float, float]:
        data = self.coordinator.data
        return (
            data["moon_illumination"],
            data["moon_phase_angle"] > 180,
            self.coordinator.hass.config.latitude < 0,
        )

    @callback
    def _handle_coordinator_update(self) -> None:
        key = self._current_key()
        if key != self._key:
            self._key = key
            self._png = None
            self._attr_image_last_updated = dt_util.utcnow()
        super()._handle_coordinator_update()

    async def async_image(self) -> bytes:
        if self._png is None:
            data = self.coordinator.data
            self._png = await self.hass.async_add_executor_job(
                moon_png,
                data["moon_illumination"],
                data["moon_phase_angle"],
                self.hass.config.latitude,
                self._photo,
            )
        return self._png
