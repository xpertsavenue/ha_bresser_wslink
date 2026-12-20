# Bresser WSLink Local

[Deutsch](README.de.md) · [How HA100 works and how to switch from a proxy](docs/README.md) · [FAQ · Controls, diagnostics and troubleshooting](docs/FAQ.md)

[![Validate](https://github.com/xpertsavenue/ha_bresser_wslink/actions/workflows/validate.yml/badge.svg)](https://github.com/xpertsavenue/ha_bresser_wslink/actions/workflows/validate.yml)

Receive weather readings directly in Home Assistant over your local network. This independent integration provides 25 sensors and configures the station’s upload destination over TCP. It can run alongside AWEKAS.

**The station uses an undocumented feature.** WSLink 2.1.25 for Android hides the Home Assistant destination on the tested type `001B` station. Its firmware can still send HA100 JSON to a local HTTP endpoint. This removes the need for a separate HTTPS proxy when Home Assistant accepts local HTTP. [Read about the evidence, limitations and migration steps](docs/README.md).

## Before you start

- Use Home Assistant Core 2024.12 or later and reserve private IPv4 addresses for both devices. Close WSLink and Wetterprobe during setup.
- Home Assistant must reach the station on TCP port 9000. The station must reach Home Assistant over HTTP, usually on port 8123. Use the LAN address of the Home Assistant host.
- **HTTP sends readings and device identifiers in plain text.** Use a trusted LAN. Keep TLS enabled on existing services and keep all ports private. If you only have HTTPS, keep your proxy.
- Back up Home Assistant and keep existing sensors and proxy services running during the test. No YAML package is required.

## Install

**HACS** — [Open the repository in HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=xpertsavenue&repository=ha_bresser_wslink&category=integration) or open HACS → ⋮ → Custom repositories. Add `https://github.com/xpertsavenue/ha_bresser_wslink` as an **Integration**, then download Bresser WSLink Local.

**Manual** — Unpack the [latest release](https://github.com/xpertsavenue/ha_bresser_wslink/releases/latest). Copy only `custom_components/bresser_wslink` into `/config/custom_components/`. Check that `manifest.json` is directly inside `/config/custom_components/bresser_wslink/`.

## Connect the station

1. Restart Home Assistant. Go to **Settings → Devices & services → Add integration** and search for **Bresser WSLink Local**. Refresh the browser if needed.
2. Enter the station IP, Home Assistant IP, HTTP port and upload interval (12, 60 or 300 seconds). Setup reads the firmware and saves the original HA upload settings locally. If you tested with a phone, the backup may point to that phone.
3. On the device page, press **Save target to station**. This writes the local webhook destination if needed and verifies all 164 bytes. The regular WSLink destination stays unchanged.
4. At the 12-second interval, allow about a minute. Check that **Last received** advances and compare temperature and humidity with the station display.

Before removing the integration, press **Restore original target**. Deleting the entry removes the backup and leaves the station settings in place.

## Verify the station

Press **Diagnostics → Check station target** on the device page, then open the Home Assistant notification bell. The report compares the destination, enabled flag, interval and path. If your setup works, this is the only check you need after updating. [Guide to controls and results](docs/FAQ.md).

## Compatibility and updates

Tested with Core 2024.12.5, simulated TCP responses and five recorded HA100 packets from a type `001B` station. A user confirmed that v0.1.3 successfully wrote the destination to a physical 001B station and received live readings in Home Assistant. Other models and firmware may differ. [See the protocol notes and troubleshooting guide](docs/README.md).

English and German translations cover setup, buttons, sensors and battery states. Entity unique IDs are unchanged. **Upgrading from 0.1.0** — Update any automation that compares raw battery states. Replace `Normal` with `normal` and `Schwach` with `low`. Display labels follow your language settings.

[MIT license](LICENSE)
