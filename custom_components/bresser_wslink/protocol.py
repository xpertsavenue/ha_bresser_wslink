"""WSLink 001B: bounded TCP frames and HA100 uploads."""
import asyncio
import ipaddress
import json
import math
import re
import struct
from contextlib import suppress

DOMAIN = "bresser_wslink"
INTERVALS = {"12": 3, "60": 1, "300": 2}


def lan(value):
    ip = ipaddress.IPv4Address(value)
    if not any(ip in ipaddress.ip_network(net) for net in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")):
        raise ValueError("LAN IPv4")
    return str(ip)


def target(data):
    path = ("/api/webhook/" + data["token"]).encode("ascii")
    if len(path) > 32 or not 1 <= data["port"] <= 65535:
        raise ValueError("Invalid endpoint")
    return struct.pack(">BBH128s32s", 1, INTERVALS[data["interval"]], data["port"],
                       lan(data["receiver"]).encode(), path)


async def request(host, cmd, payload=b"\0"):
    for attempt in range(3):
        try:
            return await _exchange(host, cmd, payload)
        except StationError as exc:
            if str(exc) != "busy" or attempt == 2 or cmd == 0x72:
                raise
            await asyncio.sleep(0.6 * (attempt + 1))


async def _exchange(host, cmd, payload):
    if cmd not in (0x10, 0x30, 0x70, 0x72) or len(payload) != (164 if cmd == 0x72 else 1):
        raise ValueError("Invalid command")
    async with asyncio.timeout(6):
        reader, writer = await asyncio.open_connection(lan(host), 9000)
        try:
            writer.write(struct.pack(">HH", cmd, len(payload)) + payload)
            await writer.drain()
            header = await reader.readexactly(4)
            if header == b"busy":
                raise StationError("busy")
            reply, size = struct.unpack(">HH", header)
            if reply != cmd + 1 or size > 512 or (cmd == 0x70 and size != 164):
                raise ValueError("Unexpected frame")
            return await reader.readexactly(size)
        finally:
            writer.close()
            with suppress(OSError):
                await writer.wait_closed()
            await asyncio.sleep(0.25)


async def identity(host):
    data = await request(host, 0x10)
    if len(data) < 10 or data[2:4] != b"\0\x1b" or not any(data[4:10]):
        raise ValueError("Expected 001B")
    return data[4:10].hex()


class StationError(ValueError):
    """Use a stable translation key without including sensitive configuration."""


class ReadbackError(StationError):
    def __init__(self, actual, desired):
        super().__init__("readback")
        self.details = {
            "actual": str(int.from_bytes(actual[2:4], "big")),
            "desired": str(int.from_bytes(desired[2:4], "big")),
            "fields": ", ".join(
                name for name, start, end in (
                    ("ON", 0, 1), ("INTERVAL", 1, 2), ("PORT", 2, 4),
                    ("IP", 4, 132), ("PATH", 132, 164)
                ) if actual[start:end] != desired[start:end]
            ),
        }


async def change(host, mac, expected, desired):
    if len(desired) != 164 or await identity(host) != mac:
        raise StationError("device_mismatch")
    current = await request(host, 0x70)
    if current == desired:
        return
    if current != expected:
        raise StationError("external_change")
    # Never repeat a write when its acknowledgement is missing.
    ack = None
    try:
        ack = await request(host, 0x72, desired)
    except StationError:
        raise
    except (OSError, EOFError, ValueError):
        pass
    for attempt, delay in enumerate((0.9, 1.5, 2.5)):
        await asyncio.sleep(delay)
        try:
            actual = await request(host, 0x70)
        except (OSError, EOFError, ValueError):
            if attempt == 2:
                raise
            continue
        if actual == desired:
            return ack == b"\x01"
        if ack == b"\0":
            raise StationError("rejected")
    raise ReadbackError(actual, desired)


def decode(body, mac):
    obj = json.loads(body)
    if not isinstance(obj, dict) or obj.get("model") != "HA100":
        raise ValueError("Model")
    if re.sub("[:-]", "", str(obj.get("mac_address", "")).lower()) != mac:
        raise ValueError("Device")
    values = {}
    for key, raw in obj.items():
        if isinstance(raw, (int, float, str)) and not isinstance(raw, bool):
            with suppress(ValueError, OverflowError):
                number = float(raw)
                if math.isfinite(number):
                    values[key] = number
    if not {"t1tem", "intem", "abar", "rbar"}.intersection(values):
        raise ValueError("Missing data")
    return values


def endpoint_summary(block):
    """Render only IPv4 literals, never raw host or path data."""
    try:
        address = str(ipaddress.IPv4Address(block[4:132].split(b"\0")[0].decode("ascii")))
    except ValueError:
        address = "—"
    seconds = next((s + " s" for s, code in INTERVALS.items() if code == block[1]),
                   f"0x{block[1]:02X}")
    return f"{address}:{int.from_bytes(block[2:4], 'big')} · {seconds}"


async def inspect_target(data, mac, de=False):
    """Read identity and upload target without changing the saved baseline."""
    if await identity(data["host"]) != mac:
        raise StationError("device_mismatch")
    actual = await request(data["host"], 0x70)
    desired = target(data)
    def tr(en, german):
        return german if de else en

    def show(block):
        state = {0: tr("off", "inaktiv"), 1: tr("on", "aktiv")}.get(block[0], "?")
        return f"{state} · {endpoint_summary(block)}"

    same = tr("match", "gleich")
    different = tr("different", "abweichend")
    return "\n\n".join([
        f"**{tr('Station', 'Station')}** · {show(actual)}",
        f"**Home Assistant** · {show(desired)}",
        f"**{tr('Webhook path', 'Webhook-Pfad')}** · {same if actual[132:] == desired[132:] else different}",
        f"**{tr('All 164 bytes', 'Alle 164 Byte')}** · {same if actual == desired else different}",
        f"**{tr('Compared with initial backup', 'Vergleich mit erster Sicherung')}** · "
        f"{same if actual.hex() == data['backup'] else different}",
    ])
