"""Sensors for the next visible ISS pass."""

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import DEGREE, UnitOfTime
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .iss_coordinator import IssCoordinator

# (pass value, description)
ISS_SENSORS = (
    ("start", SensorEntityDescription(
        key="iss_next_pass", name="ISS Next Pass", icon="mdi:space-station",
        device_class=SensorDeviceClass.TIMESTAMP)),
    ("direction", SensorEntityDescription(
        key="iss_start_direction", name="ISS Start Direction", icon="mdi:compass")),
    ("max_elevation", SensorEntityDescription(
        key="iss_max_elevation", name="ISS Max Elevation",
        icon="mdi:angle-acute", native_unit_of_measurement=DEGREE)),
    ("duration", SensorEntityDescription(
        key="iss_pass_duration", name="ISS Pass Duration", icon="mdi:timer-outline",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_unit_of_measurement=UnitOfTime.MINUTES,
        suggested_display_precision=1)),
    ("rating", SensorEntityDescription(
        key="iss_visibility_rating", name="ISS Visibility Rating",
        icon="mdi:star-outline")),
)


class IssSensor(CoordinatorEntity[IssCoordinator], SensorEntity):
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: IssCoordinator,
        entry: ConfigEntry,
        field: str,
        description: SensorEntityDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._field = field
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Sky Events",
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def native_value(self):
        passes = self.coordinator.data
        return passes[0][self._field] if passes else None

    @property
    def extra_state_attributes(self):
        passes = self.coordinator.data
        if self._field != "start" or not passes:
            return None
        return {**passes[0], "upcoming": passes[:5]}
