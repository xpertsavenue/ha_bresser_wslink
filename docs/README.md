# HA100 and switching from a proxy

[Setup](../README.md) · [Deutsch](README.de.md) · [FAQ · Controls, diagnostics and troubleshooting](FAQ.md)

## Why the setting is missing in WSLink

On the tested Bresser station (type `001B`), WSLink 2.1.25 for Android showed no Home Assistant item in the weather server menu. The app code includes a dedicated Home Assistant screen and commands for a separate upload destination.

The Wetterprobe diagnostic app read the empty destination, enabled it and verified the stored settings on the station. The station then sent JSON to a local test receiver using HTTP POST and identified itself as `HA100`. The timestamps in five consecutive packets were 12 seconds apart. Individual sensors may update less often.

**Bresser may be preparing a Home Assistant feature.** We have found no manufacturer announcement or commitment. The reason for the hidden menu is unknown. This independent project relies on undocumented firmware behavior that may vary by model or change with updates.

## Direct upload or proxy?

Both options can run entirely on your LAN. The [WSLink proxy add-on](https://github.com/schizza/wslink-addon) accepts HTTPS from the station and forwards requests over HTTP to a compatible Home Assistant integration.

| Decision | WSLink proxy | Bresser WSLink Local |
|---|---|---|
| Services to maintain | Proxy, its certificate and a receiving integration | One integration handles incoming JSON and creates 25 sensors |
| Setup | Point the regular upload destination at the proxy in WSLink | Home Assistant generates the webhook path, writes it on request and verifies it |
| Existing weather server | The proxy uses the configured regular destination | Only the separate HA destination changes. Test parallel uploads on your model |
| Rollback | Re-enter the previous target if needed | Restore the saved HA settings from the device page |

Keep the proxy if you require HTTPS from the station, have an HTTPS-only endpoint or lack HA100 support. Direct HTTP exposes readings and identifiers to anyone able to observe that traffic.

## Migration and rollback

1. Keep the existing service running while following the [setup guide](../README.md). Check both feeds before switching. Entity IDs and history from other integrations do not migrate automatically.
2. Update dashboards and automations. Stop the proxy temporarily and confirm **Last received** keeps advancing. The station may still attempt regular uploads. Disable the old destination separately in WSLink if appropriate. Remove the proxy only when no other device depends on it.
3. To roll back, press **Restore original target** before deleting the integration entry. This restores the HA block saved at initial setup. Backups made by Wetterprobe are separate. Re-enable any regular upload and proxy service you stopped.

## Troubleshooting

- **No updates** — Check LAN connectivity, the HTTP port and the station IP. The webhook checks source IP, model and MAC address. NAT or a reverse proxy may change the source IP. Readings become unavailable after three missed intervals or 75 seconds, whichever is longer. The last reception timestamp remains visible.
- **Changed address or interval** — Choose **Reconfigure** on the integration entry, save, then press **Save target to station** again.
- **Verification failed** — Close WSLink and check connectivity. Retry the same action. The integration stops if another client has changed the settings unexpectedly.

## Protocol and measurement units

Home Assistant reads device identity with `0x10`, firmware with `0x30` and the HA block with `0x70`. It writes that block with `0x72` only on request. Restarting Home Assistant does not write settings. Keep the webhook path and configuration backup private.

The receiver parses JSON regardless of the HTTP Content-Type. Wind speed (m/s), precipitation (mm), solar irradiance (W/m²) and battery codes follow the regular WSLink API. Compare readings against the station display before relying on them in automations.

## Recover after a manual change

Close WSLink and Wetterprobe. Open **Settings → Devices & services → Bresser WSLink Local** and choose **⋮ → Reconfigure** on the entry. Check both IP addresses, HTTP port and interval. If prompted, select **Use the current settings for comparison**. Even identical addresses can have different webhook paths. Then press **Save target to station** on the device page. The integration checks the station again before writing and keeps the original backup.

## Manual setup if verification fails

On the integration entry, select **Configure → Show private webhook path**. This view only displays the target saved in Home Assistant. Keep the path private. In Wetterprobe, load the HA settings, enter the saved IP, port, path and interval, enable HA upload and save. Leave the phone test receiver off. Check **Last received** in Home Assistant. Before changing the target again, review the external change as described above.
