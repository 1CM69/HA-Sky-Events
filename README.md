# Sky Events for Home Assistant

[![Custom integration](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace/)
[![Release](https://img.shields.io/github/v/release/1CM69/HA-Sky-Events)](https://github.com/1CM69/HA-Sky-Events/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Sun, moon, planet and sky event information for your home location, as individual Home Assistant entities.

No account or API key is needed.

Sun, moon, planet and event data is calculated locally.

ISS passes are also calculated locally, using orbit data downloaded from [CelesTrak](https://celestrak.org) twice a day.

## Contents

- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Entities](#entities)
- [Dashboard examples](#dashboard-examples)
- [Automation examples](#automation-examples)
- [ISS pass examples](#iss-pass-examples)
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
- Visible ISS passes for the next 10 days, with direction, height, duration and rating
- A "Next Event" sensor for meteor showers, clock changes, equinoxes and more

## Requirements

- Home Assistant 2026.1.0 or newer
- Your home location and time zone set in Home Assistant
- Internet access at install time, to fetch the `astronomy-engine` and `sgp4`
  packages, and afterwards for ISS passes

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

### ISS passes

A pass is listed only when the sky is dark (sun at least 6° below the horizon), the
ISS is in sunlight and it climbs at least 10° above your horizon. The sensors describe
the next visible pass, and are `unknown` when none is predicted.

| Entity | Description |
| --- | --- |
| `sensor.sky_events_iss_next_pass` | When the ISS first becomes visible |
| `sensor.sky_events_iss_start_direction` | Compass direction to look at the start, such as `SSW` |
| `sensor.sky_events_iss_max_elevation` | Highest point above the horizon, in degrees (90° is overhead) |
| `sensor.sky_events_iss_pass_duration` | How long it is visible, in minutes |
| `sensor.sky_events_iss_visibility_rating` | `Excellent`, `Good`, `Fair` or `Poor` |

`sensor.sky_events_iss_next_pass` has these attributes:

| Attribute | Description |
| --- | --- |
| `start`, `end` | When the visible part begins and ends |
| `duration` | Visible time in seconds |
| `direction`, `end_direction` | Compass direction at the start and end |
| `start_azimuth` | Bearing at the start, in degrees from north |
| `start_elevation` | Height above the horizon at the start |
| `start_declination`, `max_declination` | Star-chart declination at the start and highest point |
| `max_elevation`, `max_time`, `max_direction` | The highest visible point |
| `magnitude` | Estimated brightness (lower is brighter) |
| `rating` | Visibility rating |
| `upcoming` | List of the next 5 passes, with the same details |

The rating is based on estimated brightness and height:

| Rating | Brightness | Maximum elevation |
| --- | --- | --- |
| Excellent | -3 or brighter | 50° or more |
| Good | -2 or brighter | 30° or more |
| Fair | -1 or brighter | Any |
| Poor | Fainter than -1 | Any |

A pass gets the best rating for which it meets both limits. Cloud is not considered.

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

## ISS pass examples

### Next pass card

```yaml
type: markdown
title: Next ISS pass
content: |
  {% set e = 'sensor.sky_events_iss_next_pass' %}
  {% if states(e) not in ['unknown', 'unavailable'] %}
  **{{ as_local(as_datetime(states(e))).strftime('%a %-d %b at %H:%M:%S') }}**

  - Look: {{ state_attr(e, 'direction') }}, {{ state_attr(e, 'start_elevation') }}° up
  - Highest: {{ state_attr(e, 'max_elevation') }}° in the {{ state_attr(e, 'max_direction') }}
  - Ends: {{ state_attr(e, 'end_direction') }}
  - Visible for: {{ state_attr(e, 'duration') // 60 }} min {{ state_attr(e, 'duration') % 60 }} s
  - Rating: {{ state_attr(e, 'rating') }}
  {% else %}
  No visible passes predicted.
  {% endif %}
```

### Upcoming passes

```yaml
type: markdown
title: ISS passes
content: |
  {% for p in state_attr('sensor.sky_events_iss_next_pass', 'upcoming') or [] %}
  - **{{ as_local(as_datetime(p.start)).strftime('%a %-d %b %H:%M') }}**: {{ p.direction }}, up to {{ p.max_elevation }}°, {{ p.rating }}
  {% else %}
  No visible passes predicted.
  {% endfor %}
```

### All ISS sensors

```yaml
type: entities
title: International Space Station
entities:
  - sensor.sky_events_iss_next_pass
  - sensor.sky_events_iss_start_direction
  - sensor.sky_events_iss_max_elevation
  - sensor.sky_events_iss_pass_duration
  - sensor.sky_events_iss_visibility_rating
```

### Notify 5 minutes before a good pass

```yaml
alias: ISS pass reminder
triggers:
  - trigger: time
    at:
      entity_id: sensor.sky_events_iss_next_pass
      offset: "-00:05:00"
conditions:
  - condition: state
    entity_id: sensor.sky_events_iss_visibility_rating
    state:
      - Excellent
      - Good
actions:
  - action: notify.notify
    data:
      message: >
        ISS in 5 minutes. Look {{ state_attr('sensor.sky_events_iss_next_pass', 'direction') }}.
        It climbs to {{ state_attr('sensor.sky_events_iss_next_pass', 'max_elevation') }}°.
```

## How it works

Calculations use [Astronomy Engine](https://github.com/cosinekitty/astronomy).
Values refresh every 5 minutes, shortly after each rise, set or transit, at midnight,
and when your Home Assistant location or time zone changes.

For ISS passes, the integration downloads the station's orbit data from CelesTrak
every 12 hours and saves it. After a failed download it waits at least 3 hours before
trying again. Passes are then worked out locally every 5 minutes using
[sgp4](https://pypi.org/project/sgp4/). Your location is not sent to CelesTrak.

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
- ISS passes need an internet connection. If a download fails, the last orbit data is
  used for up to 14 days, after which the ISS sensors show `unknown`.
- ISS times further ahead may change, especially after the station adjusts its orbit.
- ISS brightness and rating are estimates.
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
- **ISS sensors show `unknown`:** there may be no visible pass in the next 10 days.
  Otherwise check your internet connection and search the logs for `ISS orbit`.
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
[GitHub issues](https://github.com/1CM69/HA-Sky-Events/issues).
Please include your Home Assistant version, the integration version and any log
messages. Remove your coordinates before posting.

## Credits

- [Astronomy Engine](https://github.com/cosinekitty/astronomy) by Don Cross (MIT)
- [sgp4](https://github.com/brandon-rhodes/python-sgp4) by Brandon Rhodes (MIT)
- ISS orbit data from [CelesTrak](https://celestrak.org)
- Moon photograph: [Credit: NASA/JPL/USGS - PIA00405](https://science.nasa.gov/photojournal/earths-moon/)

## License

The code is released under the [MIT License](LICENSE). The moon photograph remains
subject to its own terms.
