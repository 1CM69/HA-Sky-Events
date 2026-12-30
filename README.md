# Sky Events for Home Assistant

[![Custom integration](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace/)
[![Release](https://img.shields.io/github/v/release/1CM69/HA-Sky-Events)](https://github.com/1CM69/HA-Sky-Events/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Sun, moon, planet and sky event information for your home location, as individual
Home Assistant entities. Everything is calculated locally: no cloud service, account
or API key.

## Contents

- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Entities](#entities)
- [Dashboard examples](#dashboard-examples)
- [Automation examples](#automation-examples)
- [How it works](#how-it-works)
- [Accuracy and limitations](#accuracy-and-limitations)
- [Updating and removing](#updating-and-removing)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [Credits](#credits)
- [License](#license)

## Features

- Sunrise, sunset, solar noon and day length
- Longest and shortest day dates and lengths
- Moonrise, moonset, moon transit, phase and illumination
- A moon image that matches the current phase
- Rise, transit and set times for Mercury to Neptune, plus Pluto
- The next solar and lunar eclipse you can see from home
- A "Next Event" sensor for meteor showers, clock changes, equinoxes and more

## Requirements

- Home Assistant 2026.1.0 or newer
- Your home location and time zone set in Home Assistant
- Internet access at install time, to fetch the `astronomy-engine` package

## Installation

### Marketplace (Home Assistant 2026.11 or newer)

1. Go to **Settings > Marketplace**.
2. Open the menu and select **Custom repositories**.
3. Add `https://github.com/1CM69/HA-Sky-Events` as type **Integration**.
4. Download **Sky Events**.
5. Restart Home Assistant.

On older versions, add the same repository to HACS.

### Manual

1. Download the latest release.
2. Copy `custom_components/sky_events` into `/config/custom_components/`.
3. Restart Home Assistant.

## Configuration

1. Go to **Settings > Devices & services > Add integration**.
2. Search for **Sky Events** and submit.

There is nothing to fill in. Latitude, longitude, elevation and time zone come from
**Settings > System > General**, and changes are picked up without a restart.
Only one instance can be added.

## Entities

Entity IDs below are the defaults on a new install. Yours may differ if you have
renamed them or installed an early version.

Times are shown in your local time. "Next" means the next occurrence from now.

### Sun

| Entity | Description |
| --- | --- |
| `sensor.sky_events_sunrise` | Today's sunrise |
| `sensor.sky_events_sunset` | Today's sunset |
| `sensor.sky_events_next_sun_transit` | Next solar noon |
| `sensor.sky_events_day_length` | Today's sunrise to sunset, in hours |
| `sensor.sky_events_next_longest_day` | Date of the longest day (solstice) |
| `sensor.sky_events_longest_day_length` | Day length on that date |
| `sensor.sky_events_next_shortest_day` | Date of the shortest day (solstice) |
| `sensor.sky_events_shortest_day_length` | Day length on that date |

### Moon

| Entity | Description | Attributes |
| --- | --- | --- |
| `sensor.sky_events_next_moonrise` | Next moonrise | |
| `sensor.sky_events_next_moonset` | Next moonset | |
| `sensor.sky_events_next_moon_transit` | Next time the moon is highest | |
| `sensor.sky_events_moon_up_length` | Current pass if the moon is up, otherwise the next | `moonrise`, `moonset` |
| `sensor.sky_events_moon_phase` | Phase name | `phase_angle` |
| `sensor.sky_events_moon_illumination` | Percentage lit | |
| `sensor.sky_events_next_full_moon` | Next full moon | |
| `sensor.sky_events_next_new_moon` | Next new moon | |
| `image.sky_events_moon_image` | Picture of the current phase | |

Phase states: `new_moon`, `waxing_crescent`, `first_quarter`, `waxing_gibbous`,
`full_moon`, `waning_gibbous`, `last_quarter`, `waning_crescent`.

### Eclipses

Only eclipses with the sun or moon above your horizon are listed.

| Entity | Description | Attributes |
| --- | --- | --- |
| `sensor.sky_events_next_solar_eclipse` | Maximum, or the visible moment closest to it | `start`, `end`, `obscuration_percent`, `maximum_visible` |
| `sensor.sky_events_next_solar_eclipse_type` | `partial`, `annular` or `total` | |
| `sensor.sky_events_next_lunar_eclipse` | Maximum, or the visible moment closest to it | `start`, `end`, `maximum_visible` |
| `sensor.sky_events_next_lunar_eclipse_type` | `penumbral`, `partial` or `total` | |

`start` and `end` cover the visible part only. `obscuration_percent` is empty when
maximum is below the horizon.

### Planets

Each body has three timestamp sensors:

| Body | Rise | Transit | Set |
| --- | --- | --- | --- |
| Mercury | `sensor.sky_events_mercury_rise` | `sensor.sky_events_mercury_transit` | `sensor.sky_events_mercury_set` |
| Venus | `sensor.sky_events_venus_rise` | `sensor.sky_events_venus_transit` | `sensor.sky_events_venus_set` |
| Mars | `sensor.sky_events_mars_rise` | `sensor.sky_events_mars_transit` | `sensor.sky_events_mars_set` |
| Jupiter | `sensor.sky_events_jupiter_rise` | `sensor.sky_events_jupiter_transit` | `sensor.sky_events_jupiter_set` |
| Saturn | `sensor.sky_events_saturn_rise` | `sensor.sky_events_saturn_transit` | `sensor.sky_events_saturn_set` |
| Uranus | `sensor.sky_events_uranus_rise` | `sensor.sky_events_uranus_transit` | `sensor.sky_events_uranus_set` |
| Neptune | `sensor.sky_events_neptune_rise` | `sensor.sky_events_neptune_transit` | `sensor.sky_events_neptune_set` |
| Pluto | `sensor.sky_events_pluto_rise` | `sensor.sky_events_pluto_transit` | `sensor.sky_events_pluto_set` |

Each shows the next occurrence, so a set time can be earlier than the rise time.

### Events

| Entity | Description |
| --- | --- |
| `sensor.sky_events_next_event` | Name of the next event |
| `sensor.sky_events_next_event_date` | Date of the next event |

`sensor.sky_events_next_event` has these attributes:

| Attribute | Description |
| --- | --- |
| `date` | Event date |
| `time` | Local time, `HH:MM`; empty for meteor showers |
| `days_until` | Whole days from today |
| `category` | `meteor_shower`, `clock_change`, `equinox`, `earth_orbit` or `planet` |
| `upcoming` | List of the next 10 events |

Events included:

- **Meteor showers:** Quadrantids, Lyrids, Eta Aquariids, Southern Delta Aquariids,
  Perseids, Orionids, Leonids, Geminids and Ursids
- **Clock changes:** daylight saving changes for your time zone
- **Equinoxes:** March and September
- **Earth's orbit:** closest and farthest points from the Sun
- **Planets:** oppositions of Mars to Neptune, and the greatest elongations
  (best viewing) of Mercury and Venus

Eclipses, solstices and full and new moons are left out, as they have their own sensors.

## Dashboard examples

### Moon image

```yaml
type: picture-entity
entity: image.sky_events_moon_image
show_name: false
show_state: false
```

### Next event

```yaml
type: markdown
content: >
  {% set e = 'sensor.sky_events_next_event' %}
  {% set d = states('sensor.sky_events_next_event_date') %}
  {% set t = state_attr(e, 'time') %}
  {% set days = state_attr(e, 'days_until') %}

  ### {{ states(e) }}

  {% if d not in ['unknown', 'unavailable'] %}
  {{ as_datetime(d).strftime('%A %d %B %Y') }}{% if t %} at {{ t }}{% endif %}

  {% if days == 0 %}Today{% elif days == 1 %}Tomorrow{% else %}In {{ days }} days{% endif %}
  {% endif %}
```

### Upcoming events

```yaml
type: markdown
title: Coming up
content: >
  {% for item in state_attr('sensor.sky_events_next_event', 'upcoming') or [] %}
  - **{{ item.event }}**: {{ item.date }}{% if item.time %} {{ item.time }}{% endif %}
  {% endfor %}
```

### Planet times

```yaml
type: entities
title: Jupiter
entities:
  - sensor.sky_events_jupiter_rise
  - sensor.sky_events_jupiter_transit
  - sensor.sky_events_jupiter_set
```

## Automation examples

Replace `notify.notify` and the light with your own.

### Turn on a light 15 minutes before sunset

```yaml
alias: Light before sunset
triggers:
  - trigger: time
    at:
      entity_id: sensor.sky_events_sunset
      offset: "-00:15:00"
actions:
  - action: light.turn_on
    target:
      entity_id: light.porch
```

### Remind me about today's event

```yaml
alias: Sky event today
triggers:
  - trigger: time
    at: "09:00:00"
conditions:
  - condition: template
    value_template: >
      {{ state_attr('sensor.sky_events_next_event', 'days_until') == 0 }}
actions:
  - action: notify.notify
    data:
      message: "Today: {{ states('sensor.sky_events_next_event') }}"
```

### Full moon notification

```yaml
alias: Full moon
triggers:
  - trigger: state
    entity_id: sensor.sky_events_moon_phase
    to: full_moon
actions:
  - action: notify.notify
    data:
      message: The moon is full.
```

## How it works

Calculations use [Astronomy Engine](https://github.com/cosinekitty/astronomy).
Values refresh every 5 minutes, shortly after each rise, set or transit, at midnight,
and when your Home Assistant location or time zone changes.

## Accuracy and limitations

- Rise and set times assume a flat horizon. Hills and buildings are not considered.
- At high latitudes some rise and set sensors can be `unknown`.
- Meteor shower dates are a fixed list giving the evening the peak night starts.
  They can be a day out in some years. Showers that barely rise at your latitude
  are skipped.
- The time of Earth's closest or farthest point from the Sun is approximate and can
  differ from published figures by tens of minutes.
- Clock changes come from the time zone data in your Home Assistant install, so keep
  Home Assistant up to date.
- The moon image does not show the moon's tilt in your sky. South of the equator it
  is drawn upside down, as the moon appears there.
- Pluto is a dwarf planet and needs a telescope to see.

## Updating and removing

Update through the Marketplace, or replace the `sky_events` folder for a manual
install, then restart Home Assistant.

To remove it, delete the integration under **Settings > Devices & services**, then
remove the download from the Marketplace (or delete the folder) and restart.

## Troubleshooting

- **Integration not found:** check that `/config/custom_components/sky_events/manifest.json`
  exists, restart, and refresh your browser.
- **Times look wrong:** check the location and time zone under
  **Settings > System > General**.
- **Old moon image showing:** refresh the browser or restart the companion app.
- **Errors:** search **Settings > System > Logs** for `sky_events`.

To get debug logging, add this to `configuration.yaml` and restart:

```yaml
logger:
  logs:
    custom_components.sky_events: debug
```

## Contributing

Bug reports and suggestions are welcome through
[GitHub issues](https://github.com/YOUR_GITHUB_USERNAME/ha-sky-events/issues).
Please include your Home Assistant version, the integration version and any log
messages. Remove your coordinates before posting.

## Credits

- [Astronomy Engine](https://github.com/cosinekitty/astronomy) by Don Cross (MIT)
- Moon photograph: [Credit: NASA/JPL/USGS - PIA00405](https://science.nasa.gov/photojournal/earths-moon/)

## License

The code is released under the [MIT License](LICENSE). The moon photograph remains
subject to its own terms.
