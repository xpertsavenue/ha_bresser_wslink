import importlib.util
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch


def stub(name, **attrs):
    module = ModuleType(name)
    module.__dict__.update(attrs)
    return module


# CI runs without Home Assistant, so only the imported names are stubbed.
STUBS = [
    stub("homeassistant"),
    stub("homeassistant.components"),
    stub("homeassistant.components.sensor", SensorEntity=object),
    stub("homeassistant.core", callback=lambda func: func),
    stub("homeassistant.helpers"),
    stub("homeassistant.helpers.dispatcher", async_dispatcher_connect=None),
]
spec = importlib.util.spec_from_file_location(
    "sensor", Path(__file__).resolve().parents[1] / "custom_components/bresser_wslink/sensor.py"
)
s = importlib.util.module_from_spec(spec)
with patch.dict(sys.modules, {module.__name__: module for module in STUBS}):
    spec.loader.exec_module(s)


class TestSensor(unittest.TestCase):
    def test_state_classes(self):
        entry = SimpleNamespace(unique_id="x", runtime_data=SimpleNamespace(device={}))
        actual = {key: getattr(s.Weather(entry, key), "_attr_state_class", None) for key in s.FIELDS}
        totals = {"t1raindy", "t1rainwy", "t1rainmth", "t1rainyr"}
        without = {"received", "inbat", "t1bat", "t1wdir"}
        self.assertEqual({k for k, v in actual.items() if v == "total_increasing"}, totals)
        self.assertEqual({k for k, v in actual.items() if v is None}, without)
        self.assertEqual({v for k, v in actual.items() if k not in totals | without}, {"measurement"})
