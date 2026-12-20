import secrets
from ipaddress import IPv4Address
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from .protocol import DOMAIN, INTERVALS, lan, identity, request, target


class Flow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        return await self.form("user", user_input)

    async def async_step_reconfigure(self, user_input=None):
        return await self.form("reconfigure", user_input)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return UploadOptions()

    async def async_step_review(self, user_input=None):
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            if not user_input["accept"]:
                return self.async_abort(reason="cancelled")
            # Only trust the reviewed snapshot. The button rechecks it before writing.
            return self.async_update_reload_and_abort(
                entry, data_updates={**self.pending, "last": self.snapshot.hex()}
            )
        try:
            address = str(IPv4Address(self.snapshot[4:132].split(b"\0")[0].decode("ascii")))
        except ValueError:
            address = "—"
        return self.async_show_form(
            step_id="review",
            data_schema=vol.Schema({vol.Required("accept", default=False): bool}),
            description_placeholders={
                "actual": f"{address}:{int.from_bytes(self.snapshot[2:4], 'big')}",
                "desired": f"{self.pending['receiver']}:{self.pending['port']}",
            },
        )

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
                    previous = bytes.fromhex(entry.data.get("last", entry.data["backup"]))
                    desired = target({**entry.data, **data})
                    if current not in (previous, desired):
                        self.pending, self.snapshot = data, current
                        return await self.async_step_review()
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


class UploadOptions(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        return self.async_show_menu(step_id="init", menu_options=["manual"])

    async def async_step_manual(self, user_input=None):
        entry = self.config_entry
        if user_input is not None:
            return self.async_abort(reason="closed")
        data = entry.data
        return self.async_show_form(
            step_id="manual", data_schema=vol.Schema({}),
            description_placeholders={
                "endpoint": f"{data['receiver']}:{data['port']}",
                "seconds": data["interval"],
                "path": "/api/webhook/" + data["token"],
            },
        )
