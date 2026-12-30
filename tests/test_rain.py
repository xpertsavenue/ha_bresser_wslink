import importlib.util
import json
from datetime import datetime
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "rain", Path(__file__).resolve().parents[1] / "custom_components/bresser_wslink/rain.py"
)
rain = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rain)
M, Y = rain.FIELDS.values()


class RainTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 11, 30, 23, 59)
        self.state = {}

    def send(self, month, year):
        values = {M: month, Y: year}
        rain.update(self.state, values, self.now)
        return values.get(M), values.get(Y)

    def test_reset_and_restart(self):
        self.assertEqual(self.send(24.6, 124.6), (24.6, 124.6))
        self.assertEqual(self.send(0, 0), (24.6, 124.6))
        self.state = json.loads(json.dumps(self.state))
        self.assertEqual(self.send(3, 3), (27.6, 127.6))
        self.assertEqual(self.send(3, 3), (27.6, 127.6))
        self.send(0, 0)
        self.send(0, 0)
        self.assertEqual(self.send(1, 1), (28.6, 128.6))

    def test_bad_packet(self):
        self.send(20, 200)
        self.assertEqual(self.send(-1, None), (None, None))
        self.send(0, 0)
        self.assertEqual(self.send(21, 201), (21, 201))

    def test_calendar(self):
        self.send(20, 200)
        rain.correct(self.state, Y, 500, self.now)
        self.now = datetime(2026, 12, 1)
        self.assertEqual(self.send(20, 200), (None, 500))
        self.assertEqual(self.send(1, 201), (1, 501))
        self.now = datetime(2027, 1, 1)
        self.assertEqual(self.send(0, 0), (0, 0))

    def test_correction(self):
        self.send(3, 4)
        rain.correct(self.state, M, 12.6, self.now)
        self.assertEqual(self.send(4, 5), (13.6, 5))
        for value in [-1, float("inf"), float("nan")]:
            with self.assertRaises(ValueError):
                rain.correct(self.state, M, value, self.now)
        self.send(0, 0)
        with self.assertRaises(ValueError):
            rain.correct(self.state, M, 10, self.now)
