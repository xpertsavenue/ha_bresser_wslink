from homeassistant.const import EntityCategory
from homeassistant.components.button import ButtonEntity
from homeassistant.exceptions import HomeAssistantError
from .protocol import DOMAIN, StationError, change, target


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Configure(entry, False), Configure(entry, True)])


class Configure(ButtonEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, entry, restore):
        self.entry = entry
        self.restore = restore
        self._attr_device_info = entry.runtime_data.device
        self._attr_unique_id = entry.unique_id + ("_restore" if restore else "_apply")
        self._attr_translation_key = "restore" if restore else "configure"

    async def async_press(self):
        entry = self.entry
        async with entry.runtime_data.lock:
            data = entry.data
            original = bytes.fromhex(data["backup"])
            configured = target(data)
            previous = bytes.fromhex(data.get("last", data["backup"]))
            desired = original if self.restore else configured
            try:
                await change(data["host"], entry.unique_id, previous, desired)
            except (OSError, EOFError, ValueError) as exc:
                key = str(exc) if isinstance(exc, StationError) else (
                    "invalid_response" if isinstance(exc, ValueError) else "connection"
                )
                raise HomeAssistantError(translation_domain=DOMAIN, translation_key=key, translation_placeholders=getattr(exc, "details", None)) from exc
            self.hass.config_entries.async_update_entry(entry, data={**data, "last": desired.hex()})
