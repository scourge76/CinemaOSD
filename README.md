<img src="docs/mark.svg" width="72" alt="CinemaOSD">

[Setup screenshots and six signal examples](docs/walkthrough.md) · [Denon model matrix](docs/compatibility.md)

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=scourge76&repository=CinemaOSD&category=integration)

# CinemaOSD for Home Assistant

[Deutsch](docs/DE.md) · [Examples](docs/examples.md) · [Changes](CHANGELOG.md)

Press a button to see what the receiver gets and which speakers it drives. CinemaOSD reads existing Home Assistant entities, renders a PNG locally and updates an image entity. Optionally, it sends the same frame to QuickBars on Android TV or Google TV.

![Alternating AVR signal views](docs/tv-v020/demo.gif)

The first frame uses a sanitized AVR snapshot. The HDMI examples use simulated signals. The animation demonstrates separate requests. Playback changes do not trigger pop-ups by default.

## Dashboard and Google TV

| Destination | Requirements |
| --- | --- |
| HA dashboard | CinemaOSD and the signal entities below. Leave both QuickBars fields blank. |
| Dashboard and TV together | Also install QuickBars on the TV and configure both QuickBars fields. |

### Install QuickBars on your TV

1. Install [QuickBars for Home Assistant from Google Play](https://play.google.com/store/apps/details?id=dev.trooped.tvquickbars) on Android TV or Google TV. This separate app by Trooped is not bundled with HACS.
2. Open it on the TV, connect to your Home Assistant instance and follow its overlay permission prompts. See sections 1 and 5 of the [official guide](https://quickbars.app/guide).
3. Set up TV notifications. Copy the QuickBars target ID for this TV into CinemaOSD together with the HA base URL reachable from the TV. Do not enter an HA entity ID here.
4. Run `cinemaosd.show` from Developer Tools → Actions. The [dashboard card](docs/examples.md) holds the latest image until refresh or restart. The TV displays it for the configured duration.
5. If only the dashboard updates, listen for `quickbars.notify` under Developer Tools → Events and repeat. If missing, check both fields. Otherwise check the target ID, overlay permission and network access.

## Installation

1. Copy the entire `custom_components/cinemaosd` folder into your Home Assistant configuration directory under `custom_components/`. Verify that `custom_components/cinemaosd/manifest.json` exists alongside the Python files and font. Restart Home Assistant.
2. Open Settings → Devices & services → Add integration → CinemaOSD. Select the AVR and TV media players and the four audio sensors below.
3. For dashboard use, leave both QuickBars fields blank. For TV overlays, connect [QuickBars](https://quickbars.app/) to HA, enable notifications and overlay permission, enter the QuickBars target ID and the HA origin reachable from the TV, e.g. `http://homeassistant.local:8123`. Use a trusted network and HTTPS when supported. No path, token or account details.
4. Run `cinemaosd.show` under Developer Tools → Actions. Add the resulting image entity to a picture card. Use the integration menu → Reconfigure to change settings.

Use the HACS button above, or add this GitHub project as a custom repository. Select the repository URL, category Integration, download and restart. Manual installation is the tested layout. This is an independent preview, not a HACS default listing.

## Signal sources

| Field | Expected data |
| --- | --- |
| AVR and TV | HA media players with AVR source, volume and TV app_id. Volume assumes Denon/Marantz 0.0 = −80 dB. |
| Audio input and sound mode | Text such as PCM and Auro-3D |
| Input and active output | Layout in state, e.g. 4.1.4, and a channels attribute containing FL, FR, SW etc. |
| Optional power | ON, true or 1. Invalid power or missing audio suppresses stale channel data. |
| Optional video | AVR HDMI or TV HDMI signal string including refresh rate, plus TV HDR state |
| Optional external source | Text identifying a direct TV input. Must be off or unknown for internal apps. |

A possible sensor provider is [Denon AVR Diagnostics](https://github.com/dr-apple/ha-denon-avr-diagnostics). Verify entity attributes before installation. The standard media player alone does not provide the required channel lists. The integration does not poll AVR hardware.

When the selected AVR input matches TV Audio, the TV provides the source. Recognized internal apps suppress HDMI information. Otherwise the receiver supplies source and HDMI data. HDR always comes from the chosen TV sensor. Yellow marks incoming channels, green marks active outputs and grey marks inactive positions. The optional preset sensor displays 1 or 2. A subwoofer override changes the output layout label to show physical units. A 4.1.4 signal can therefore appear as 4.2.4 with two subs. This is not a level meter. SDR is omitted. Add a port suffix such as HDMI 2 to the source name to display the connector.

## Compatibility and privacy

- One configuration per HA instance. English and German. Four corners, 1–60 seconds, 360–1200 pixel PNGs. TV scaling depends on the client.
- Tested against HA Core 2025.1.4 with Python 3.12 using an isolated runtime and a Denon-format fixture. Further HA releases, physical Marantz receivers and TV display of this build remain unverified.
- No Proxmox services, separate containers, MQTT, ADB or shell commands required. Remote keys must already reach HA. This release does not intercept vendor buttons or derive HDR from TV logs.
- The dashboard keeps the last frame in memory. For TV mode only, a random bearer URL allows unauthenticated access for the duration plus 30 seconds. At most eight frames are retained. Treat event logs and links as private. No port forwarding required.
- To remove, delete the integration entry, remove the directory and restart. Other integrations and devices remain untouched.

[Setup, troubleshooting and tests](docs/examples.md) · [MIT](LICENSE) · [DejaVu font terms](custom_components/cinemaosd/FONT-LICENSE.txt)

Brand marks identify the selected source or signal. They belong to their respective owners and are excluded from the MIT license. No endorsement is implied.
