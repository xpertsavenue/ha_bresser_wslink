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
    if cmd not in (0x10, 0x30, 0x70, 0x72) or len(payload) != (164 if cmd == 0x72 else 1):
        raise ValueError("Invalid command")
    async with asyncio.timeout(6):
        reader, writer = await asyncio.open_connection(lan(host), 9000)
        try:
            writer.write(struct.pack(">HH", cmd, len(payload)) + payload)
            await writer.drain()
            reply, size = struct.unpack(">HH", await reader.readexactly(4))
            if reply != cmd + 1 or size > 512 or (cmd == 0x70 and size != 164):
                raise ValueError("Unexpected frame")
            return await reader.readexactly(size)
        finally:
            writer.close()


async def identity(host):
    data = await request(host, 0x10)
    if len(data) < 10 or data[2:4] != b"\0\x1b" or not any(data[4:10]):
        raise ValueError("Expected 001B")
    return data[4:10].hex()


class StationError(ValueError):
    """Use a stable translation key without including sensitive configuration."""


async def change(host, mac, expected, desired):
    if len(desired) != 164 or await identity(host) != mac:
        raise StationError("device_mismatch")
    current = await request(host, 0x70)
    if current == desired:
        return
    if current != expected:
        raise StationError("external_change")
    ack = None
    with suppress(OSError, EOFError, ValueError):
        ack = await request(host, 0x72, desired)
    await asyncio.sleep(0.9)
    if await request(host, 0x70) != desired:
        raise StationError("rejected" if ack == b"\0" else "readback")
    return ack == b"\x01"


def decode(body, mac):
    obj = json.loads(body)
    if not isinstance(obj, dict) or obj.get("model") != "HA100":
        raise ValueError("Model")
    if re.sub("[:-]", "", str(obj.get("mac_address", "")).lower()) != mac:
        raise ValueError("Device")
    values = {}
    for key, raw in obj.items():
        if isinstance(raw, (int, float, str)):
            with suppress(ValueError, OverflowError):
                number = float(raw)
                if math.isfinite(number):
                    values[key] = number
    if not {"t1tem", "intem", "abar", "rbar"}.intersection(values):
        raise ValueError("Missing data")
    return values
