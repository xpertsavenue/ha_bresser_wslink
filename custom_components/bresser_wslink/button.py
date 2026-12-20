from homeassistant.components import persistent_notification
from homeassistant.const import EntityCategory
from homeassistant.components.button import ButtonEntity
from homeassistant.exceptions import HomeAssistantError
from .protocol import DOMAIN, StationError, change, target, inspect_target


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Configure(entry, False), Configure(entry, True), Inspect(entry)])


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
                raise station_error(exc) from exc
            self.hass.config_entries.async_update_entry(entry, data={**data, "last": desired.hex()})


def station_error(exc):
    key = str(exc) if isinstance(exc, StationError) else (
        "invalid_response" if isinstance(exc, ValueError) else "connection"
    )
    return HomeAssistantError(
        translation_domain=DOMAIN, translation_key=key,
        translation_placeholders=getattr(exc, "details", None),
    )


class Inspect(ButtonEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_translation_key = "inspect"
    _attr_icon = "mdi:clipboard-check-outline"

    def __init__(self, entry):
        self.entry = entry
        self._attr_device_info = entry.runtime_data.device
        self._attr_unique_id = entry.unique_id + "_inspect"

    async def async_press(self):
        entry = self.entry
        de = self.hass.config.language.startswith("de")
        notification = f"{DOMAIN}_check_{entry.entry_id}"
        async with entry.runtime_data.lock:
            persistent_notification.async_dismiss(self.hass, notification)
            try:
                report = await inspect_target(entry.data, entry.unique_id, de)
            except (OSError, EOFError, ValueError) as exc:
                raise station_error(exc) from exc
            title = "Upload-Ziel geprüft" if de else "Upload destination checked"
            persistent_notification.async_create(
                self.hass, report, title=f"{entry.title} · {title}", notification_id=notification
            )
