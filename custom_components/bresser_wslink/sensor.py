from homeassistant.components.sensor import SensorEntity
from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect

FIELDS = {
    "t1tem": ("°C", "temperature"),
    "intem": ("°C", "temperature"),
    "t1hum": ("%", "humidity"),
    "inhum": ("%", "humidity"),
    "t1dew": ("°C", "temperature"),
    "t1feels": ("°C", "temperature"),
    "t1chill": ("°C", "temperature"),
    "abar": ("hPa", "atmospheric_pressure"),
    "rbar": ("hPa", "atmospheric_pressure"),
    "t1rainra": ("mm/h", "precipitation_intensity"),
    "t1raindy": ("mm", "precipitation"),
    "t1rainhr": ("mm", "precipitation"),
    "t1rainmth": ("mm", "precipitation"),
    "t1rainyr": ("mm", "precipitation"),
    "t1rainwy": ("mm", "precipitation"),
    "t1ws": ("m/s", "wind_speed"),
    "t1ws10mav": ("m/s", "wind_speed"),
    "t1wgust": ("m/s", "wind_speed"),
    "t1wdir": ("°", None),
    "t1uvi": (None, None),
    "t1solrad": ("W/m²", "irradiance"),
    "t1batvt": ("V", "voltage"),
    "inbat": (None, None),
    "t1bat": (None, None),
    "received": (None, "timestamp"),
}


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(Weather(entry, key) for key in FIELDS)


class Weather(SensorEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, entry, key):
        self.runtime = entry.runtime_data
        self.key = key
        self._attr_device_info = self.runtime.device
        self._attr_unique_id = entry.unique_id + "_" + key
        self._attr_translation_key = key
        self._attr_native_unit_of_measurement, self._attr_device_class = FIELDS[key]
        if key in ("inbat", "t1bat"):
            self._attr_device_class = "enum"
            self._attr_options = ["normal", "low"]
        if key in ("t1raindy", "t1rainwy", "t1rainmth", "t1rainyr"):
            self._attr_state_class = "total_increasing"
        elif key not in ("received", "inbat", "t1bat", "t1wdir"):
            self._attr_state_class = "measurement"

    async def async_added_to_hass(self):
        @callback
        def update():
            self.async_write_ha_state()
        self.async_on_remove(async_dispatcher_connect(self.hass, self.runtime.signal, update))

    @property
    def available(self):
        return (self.runtime.online or self.key == "received") and self.key in self.runtime.values

    @property
    def native_value(self):
        value = self.runtime.values.get(self.key)
        if self.key in ("inbat", "t1bat"):
            return {1: "normal", 0: "low"}.get(value)
        return value
