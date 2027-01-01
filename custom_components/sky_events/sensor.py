"""Sensors for Sky Events."""

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, LUNAR_TYPES, MOON_PHASES, PLANETS, SOLAR_TYPES
from .coordinator import SkyCoordinator
from .iss_sensor import ISS_SENSORS, IssSensor

TIMESTAMP = SensorDeviceClass.TIMESTAMP
DATE = SensorDeviceClass.DATE
DURATION = SensorDeviceClass.DURATION
ENUM = SensorDeviceClass.ENUM


def _desc(key: str, icon: str, **kwargs) -> SensorEntityDescription:
    return SensorEntityDescription(key=key, translation_key=key, icon=icon, **kwargs)


def _duration(key: str, icon: str, **kwargs) -> SensorEntityDescription:
    return _desc(
        key,
        icon,
        **kwargs,
        device_class=DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_unit_of_measurement=UnitOfTime.HOURS,
        suggested_display_precision=2,
    )


SENSORS = (
    _desc("sunrise", "mdi:weather-sunset-up", device_class=TIMESTAMP),
    _desc("sunset", "mdi:weather-sunset-down", device_class=TIMESTAMP),
    _desc("moonrise", "mdi:arrow-up-circle-outline", device_class=TIMESTAMP),
    _desc("moonset", "mdi:arrow-down-circle-outline", device_class=TIMESTAMP),
    _desc("longest_day", "mdi:white-balance-sunny", device_class=DATE),
    _desc("shortest_day", "mdi:weather-night", device_class=DATE),
    _duration("day_length", "mdi:sun-clock"),
    _duration("longest_day_length", "mdi:sun-clock", name="Longest Day Length"),
    _duration("shortest_day_length", "mdi:sun-clock-outline", name="Shortest Day Length"),
    _duration("moon_up_length", "mdi:moon-waning-crescent"),
    _desc("solar_eclipse", "mdi:sun-angle", device_class=TIMESTAMP),
    _desc("solar_eclipse_type", "mdi:sun-angle", device_class=ENUM, options=SOLAR_TYPES),
    _desc("lunar_eclipse", "mdi:moon-full", device_class=TIMESTAMP),
    _desc("lunar_eclipse_type", "mdi:moon-full", device_class=ENUM, options=LUNAR_TYPES),
    _desc("next_full_moon", "mdi:moon-full", device_class=TIMESTAMP, name="Next Full Moon"),
    _desc("next_new_moon", "mdi:moon-new", device_class=TIMESTAMP, name="Next New Moon"),
    _desc("next_event", "mdi:calendar-star", name="Next Event"),
    _desc("next_event_date", "mdi:calendar-clock", device_class=DATE, name="Next Event Date"),
    _desc("moon_phase", "mdi:moon-waxing-gibbous", device_class=ENUM, options=MOON_PHASES),
    _desc(
        "moon_illumination",
        "mdi:brightness-percent",
        native_unit_of_measurement=PERCENTAGE,
        suggested_display_precision=1,
    ),
)

PLANET_SENSORS = tuple(
    _desc(
        f"{planet.lower()}_{kind}",
        icon,
        device_class=TIMESTAMP,
        name=f"{planet} {kind.capitalize()}",
    )
    for planet in PLANETS
    for kind, icon in (
        ("rise", "mdi:arrow-up-circle-outline"),
        ("transit", "mdi:arrow-collapse-up"),
        ("set", "mdi:arrow-down-circle-outline"),
    )
)
SENSORS += (
    _desc("sun_transit", "mdi:white-balance-sunny", device_class=TIMESTAMP, name="Next Sun Transit"),
    _desc("moon_transit", "mdi:arrow-collapse-up", device_class=TIMESTAMP, name="Next Moon Transit"),
    *PLANET_SENSORS,
)

ATTRIBUTES = {
    "next_event": {
        "date": "next_event_date",
        "time": "next_event_time",
        "days_until": "next_event_days_until",
        "category": "next_event_category",
        "upcoming": "upcoming_events",
    },
    "moon_up_length": {"moonrise": "moon_up_start", "moonset": "moon_up_end"},
    "solar_eclipse": {
        "start": "solar_eclipse_start",
        "end": "solar_eclipse_end",
        "obscuration_percent": "solar_eclipse_obscuration",
        "maximum_visible": "solar_eclipse_maximum_visible",
    },
    "lunar_eclipse": {
        "start": "lunar_eclipse_start",
        "end": "lunar_eclipse_end",
        "maximum_visible": "lunar_eclipse_maximum_visible",
    },
    "moon_phase": {"phase_angle": "moon_phase_angle"},
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities(SkySensor(entry.runtime_data, entry, d) for d in SENSORS)
    iss = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(IssSensor(iss, entry, f, d) for f, d in ISS_SENSORS)


class SkySensor(CoordinatorEntity[SkyCoordinator], SensorEntity):
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: SkyCoordinator,
        entry: ConfigEntry,
        description: SensorEntityDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Sky Events",
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def native_value(self):
        return self.coordinator.data.get(self.entity_description.key)

    @property
    def extra_state_attributes(self):
        mapping = ATTRIBUTES.get(self.entity_description.key)
        if not mapping:
            return None
        return {name: self.coordinator.data.get(key) for name, key in mapping.items()}
