import secrets
import voluptuous as vol
from homeassistant import config_entries
from .protocol import DOMAIN, INTERVALS, lan, identity, request


class Flow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        return await self.form("user", user_input)

    async def async_step_reconfigure(self, user_input=None):
        return await self.form("reconfigure", user_input)

    async def form(self, step, data):
        entry = self._get_reconfigure_entry() if step == "reconfigure" else None
        defaults = data or (entry.data if entry else {})
        errors = {}
        if data:
            try:
                host = lan(data["host"])
                if host == lan(data["receiver"]):
                    raise ValueError
                mac = await identity(host)
                await self.async_set_unique_id(mac)
                if entry:
                    self._abort_if_unique_id_mismatch()
                else:
                    self._abort_if_unique_id_configured()
                current = await request(host, 0x70)
                if entry:
                    return self.async_update_reload_and_abort(entry, data_updates=data)
                firmware = await request(host, 0x30)
                if len(firmware) < 7:
                    raise ValueError
                version = " / ".join(f"{int.from_bytes(firmware[i:i+2], 'big') / 100:.2f}" for i in (3, 5))
                return self.async_create_entry(title="Bresser 001B", data={
                    **data, "token": secrets.token_hex(9), "backup": current.hex(), "version": version})
            except (OSError, EOFError, ValueError):
                errors["base"] = "cannot_connect"
        return self.async_show_form(step_id=step, errors=errors, data_schema=vol.Schema({
            vol.Required("host", default=defaults.get("host", "")): str,
            vol.Required("receiver", default=defaults.get("receiver", "")): str,
            vol.Required("port", default=defaults.get("port", 8123)): vol.All(vol.Coerce(int), vol.Range(min=1,max=65535)),
            vol.Required("interval", default=defaults.get("interval", "12")): vol.In(list(INTERVALS)),
        }))
