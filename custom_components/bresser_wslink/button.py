from homeassistant.const import EntityCategory
from homeassistant.components.button import ButtonEntity
from homeassistant.exceptions import HomeAssistantError
from .protocol import change, target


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
        self._attr_name = "HA-Sicherung wiederherstellen" if restore else "HA-Upload einrichten"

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
                raise HomeAssistantError("HA-Ziel nicht bestätigt. Station, WSLink und mögliche externe Änderungen prüfen.") from exc
            self.hass.config_entries.async_update_entry(entry, data={**data, "last": desired.hex()})
