import asyncio
from copy import deepcopy

import voluptuous as vol
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.storage import Store

from aiohttp import web
from homeassistant.components import webhook
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.util import dt
from . import rain
from .protocol import DOMAIN, decode

PLATFORMS = ["sensor", "button"]


class Runtime:
    def __init__(self, entry):
        self.lock = asyncio.Lock()
        self.rain_lock = asyncio.Lock()
        self.values = {}
        self.online = False
        self.cancel = None
        self.signal = DOMAIN + entry.entry_id
        self.device = DeviceInfo(identifiers={(DOMAIN, entry.unique_id)}, name=entry.title,
                                 manufacturer="Bresser", model="001B · HA100",
                                 sw_version=entry.data["version"])


def rain_store(hass, entry):
    return Store(hass, 1, f"{DOMAIN}.rain.{entry.entry_id}")


async def async_remove_entry(hass, entry):
    await rain_store(hass, entry).async_remove()


async def async_setup(hass, config):
    async def set_total(call):
        entry = hass.config_entries.async_get_entry(call.data["config_entry_id"])
        if not entry or entry.domain != DOMAIN or entry.state.value != "loaded":
            raise HomeAssistantError("Select a loaded Bresser WSLink station")
        runtime = entry.runtime_data
        key = rain.FIELDS[call.data["period"]]
        total = call.data["total_mm"]
        async with runtime.rain_lock:
            if not runtime.online or key not in runtime.values:
                raise HomeAssistantError("Wait for a live rain reading")
            state = deepcopy(runtime.rain)
            try:
                rain.correct(state, key, total, dt.now())
            except ValueError as err:
                raise HomeAssistantError(str(err)) from err
            await runtime.store.async_save(state)
            runtime.rain = state
            runtime.values[key] = total
            async_dispatcher_send(hass, runtime.signal)

    hass.services.async_register(DOMAIN, "set_precipitation_total", set_total, schema=vol.Schema({
        vol.Required("config_entry_id"): str,
        vol.Required("period"): vol.In(list(rain.FIELDS)),
        vol.Required("total_mm"): vol.All(vol.Coerce(float), vol.Range(min=0)),
    }))
    return True


async def async_setup_entry(hass, entry):
    runtime = entry.runtime_data = Runtime(entry)
    runtime.store = rain_store(hass, entry)
    runtime.rain = await runtime.store.async_load() or {}

    async def expire(now):
        runtime.online = False
        async_dispatcher_send(hass, runtime.signal)

    async def receive(hass, webhook_id, request):
        if request.remote != entry.data["host"]:
            return web.Response(status=403)
        if request.content_length is not None and request.content_length > 65536:
            return web.Response(status=413)
        body = bytearray()
        async for part in request.content.iter_chunked(4096):
            body.extend(part)
            if len(body) > 65536:
                return web.Response(status=413)
        try:
            values = decode(body, entry.unique_id)
        except (ValueError, RecursionError):
            return web.Response(status=400)
        async with runtime.rain_lock:
            state = deepcopy(runtime.rain)
            rain.update(state, values, dt.now())
            if state != runtime.rain:
                await runtime.store.async_save(state)
                runtime.rain = state
            runtime.values = {**values, "received": dt.utcnow()}
        runtime.online = True
        if runtime.cancel:
            runtime.cancel()
        runtime.cancel = async_call_later(hass, max(75, 3 * int(entry.data["interval"])), expire)
        async_dispatcher_send(hass, runtime.signal)
        return web.Response(text="success")

    webhook.async_register(hass, DOMAIN, entry.title, entry.data["token"], receive,
                           local_only=True, allowed_methods=["POST"])
    entry.async_on_unload(lambda: webhook.async_unregister(hass, entry.data["token"]))
    entry.async_on_unload(lambda: runtime.cancel() if runtime.cancel else None)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
