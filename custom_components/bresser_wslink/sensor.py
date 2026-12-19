from homeassistant.components.sensor import SensorEntity
from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect

FIELDS = {
    "t1tem": ("Außentemperatur", "°C", "temperature"),
    "intem": ("Innentemperatur", "°C", "temperature"),
    "t1hum": ("Außenfeuchte", "%", "humidity"),
    "inhum": ("Innenfeuchte", "%", "humidity"),
    "t1dew": ("Taupunkt", "°C", "temperature"),
    "t1feels": ("Gefühlte Temperatur", "°C", "temperature"),
    "t1chill": ("Windchill", "°C", "temperature"),
    "abar": ("Absoluter Luftdruck", "hPa", "atmospheric_pressure"),
    "rbar": ("Relativer Luftdruck", "hPa", "atmospheric_pressure"),
    "t1rainra": ("Regenrate", "mm/h", "precipitation_intensity"),
    "t1raindy": ("Regen heute", "mm", "precipitation"),
    "t1rainhr": ("Regen Stunde", "mm", "precipitation"),
    "t1rainmth": ("Regen Monat", "mm", "precipitation"),
    "t1rainyr": ("Regen Jahr", "mm", "precipitation"),
    "t1rainwy": ("Regen Woche", "mm", "precipitation"),
    "t1ws": ("Wind", "m/s", "wind_speed"),
    "t1ws10mav": ("Windmittel 10 Minuten", "m/s", "wind_speed"),
    "t1wgust": ("Windböe", "m/s", "wind_speed"),
    "t1wdir": ("Windrichtung", "°", None),
    "t1uvi": ("UV-Index", None, None),
    "t1solrad": ("Sonnenstrahlung", "W/m²", "irradiance"),
    "t1batvt": ("Batteriespannung außen", "V", "voltage"),
    "inbat": ("Batterie innen", None, None),
    "t1bat": ("Batterie außen", None, None),
    "received": ("Letzter Empfang", None, "timestamp"),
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
        self._attr_name, self._attr_native_unit_of_measurement, self._attr_device_class = FIELDS[key]
        if key not in ("received", "inbat", "t1bat", "t1wdir") and self._attr_device_class != "precipitation":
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
            return {1: "Normal", 0: "Schwach"}.get(value)
        return value
