# Bresser WSLink Local FAQ

[Setup](../README.md) · [Protocol and proxy migration](README.md) · [Deutsch](FAQ.de.md)

## Readings are arriving. Do I have to save anything after updating?

No. Use **Check station target** to verify a working setup. Restarting Home Assistant does not write settings. Existing buttons retain their unique IDs. Custom names may still appear.

## Which controls change the station?

| Location and control | Effect |
|---|---|
| Integration entry → **⋮ → Reconfigure** | Updates the desired settings in Home Assistant. Reads the station without writing. |
| Device → Configuration → **Save target to station** | Previously “Configure HA upload”. Enables the separate HA upload and sets its IP, port, path and interval. |
| Device → Configuration → **Restore original target** | Previously “Restore HA backup”. Writes the initial HA upload settings back to the station. |
| Device → Diagnostics → **Check station target** | Reads the live settings. Leaves the station, backup and comparison baseline untouched. |
| Integration entry → **Configure → Show private webhook path** | Displays the target saved in Home Assistant for manual setup without contacting the station. |

Open **Settings → Devices & services → Bresser WSLink Local** to find the entry. Follow its device link for the buttons. Normal setup requires no additional app.

## How do I read the diagnostic report?

Press **Check station target**, then open the Home Assistant notification bell. Each check replaces the previous snapshot for that station. The notification follows the Home Assistant system language.

- **Station** shows the values read over TCP. **Home Assistant** shows the desired values. Compare enabled status, IPv4 address, port and interval. A dash indicates a missing or non-IPv4 address. Unknown interval codes appear in hexadecimal.
- **Webhook path** reports whether the private paths match. Even identical addresses and ports can route to different paths. The report hides the secret.
- **All 164 bytes** compares the entire HA configuration, including padding. A match confirms the configuration. Check **Last received** to verify delivery.
- **Compared with initial backup** compares the live station with the settings from initial setup. A difference is normal after changing the destination. Leave a working configuration in place.

If the station shows port 8080 and Home Assistant shows 8123, check which HTTP port Home Assistant actually uses. If the desired target is correct, press **Save target to station** and check again.

## Which addresses and interval should I use?

Enter the station’s own IP and the LAN address of the Home Assistant host. Reserve both addresses. Home Assistant uses TCP 9000 to configure the station. The station sends readings to the local HTTP port, usually 8123. An HTTPS-only endpoint cannot accept this traffic. Keep ports private.

Choose 12, 60 or 300 seconds between uploads. Individual sensors may update less often. **Last received** should advance even when measurements stay the same.

## What does “Review external change” mean?

The live settings differ from the last confirmed state. Check both destinations. If you recognize the change, select **Use the current settings for comparison**. This only updates the comparison baseline. Press the desired write button afterwards. The integration checks the station again before writing. If the change is unexpected, cancel and check the station IP.

## Why is a sensor unavailable?

1. Check **Last received**. It stays unavailable until the first valid packet. After three missed intervals or 75 seconds, whichever is longer, measurements become unavailable and the last timestamp remains visible.
2. Check the station target. Close WSLink and Wetterprobe if the station is busy. For connection failures, check TCP 9000 from Home Assistant to the station.
3. If all 164 bytes match, check the return route from the station to the HTTP port. Firewalls, wireless isolation, NAT and proxies may block requests or change the source address. Home Assistant checks the source IP, HA100 model and MAC address.
4. If the timestamp advances but a single sensor is unavailable, the packet may lack the corresponding field. The diagnostic button does not poll weather measurements over TCP.

## What if verification fails after writing?

The integration sends one write and reads back up to three times. ON indicates activation, INTERVAL the upload interval, PORT the port, IP the address and PATH the webhook path. Check the live target before trying again. A lost acknowledgement can occur even if the station saved the settings.

## When do I need the private path?

Only for manual setup. Use **Configure** to view the private destination separately. Enter the IP, port, interval and complete path including its leading slash. In Wetterprobe, enable HA upload and save. Leave the phone test receiver off. Keep the path and screenshots private. Then press **Check station target**.

## What does restoration cover? What happens on removal?

The integration entry stores the original 164-byte HA target. It may be empty, disabled or point to a phone used for testing. Restoration leaves Wi-Fi, calibration, AWEKAS and the regular WSLink server unchanged. Home Assistant may stop receiving data.

Before removal, press **Restore original target** if needed, then check the comparison with the initial backup. Deleting the entry removes the backup and webhook while leaving the station unchanged. Restart any previous proxy separately if needed.

## How do monthly and yearly totals survive a power outage?

The first upload seeds each counter from the station. Home Assistant saves the raw reading and local total per station. Two consecutive readings below the last confirmed reading indicate a reset. For example, 124.6 → 0 → 3 mm gives 127.6 mm locally. Each new calendar month or year starts from its own station reading in Home Assistant local time. Keep station time aligned. An unchanged positive reading may briefly be unavailable during the first five minutes of a new period.

To recover an earlier loss, wait for live readings. Open **Developer tools → Actions → Set precipitation total** (`bresser_wslink.set_precipitation_total`). Select the station and `month` or `year`. Enter the full current total in mm including any rain since the outage. Repeat separately for the other period if needed.

This only changes the local current total. It leaves the station and historical records untouched. Statistics may interpret corrections as rainfall or a reset. Restarting keeps counters, removing the entry deletes them. Missing measurements and resets with no visible decrease cannot be recovered automatically. Repeated erroneous low readings can mimic resets.
