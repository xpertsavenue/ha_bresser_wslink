import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import AsyncMock, patch

spec = importlib.util.spec_from_file_location(
    "protocol", Path(__file__).resolve().parents[1] / "custom_components/bresser_wslink/protocol.py"
)
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
HOST = "192.168.1.10"
MAC = "020000000001"
TARGET = p.target(dict(receiver="192.168.1.20", token="a"*18, port=8123, interval="12"))


class TestProtocol(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.enterContext(patch.object(p.asyncio, "sleep", new_callable=AsyncMock))

    def test_target(self):
        self.assertEqual(len(TARGET), 164)
        self.assertEqual(TARGET[:4], bytes.fromhex("01031fbb"))
        self.assertEqual(TARGET[132:].rstrip(b"\0"), b"/api/webhook/" + b"a"*18)
        with self.assertRaises(ValueError):
            p.lan("203.0.113.1")

    def test_upload(self):
        data = dict(model="HA100", mac_address="02:00:00:00:00:01", t1tem=-2.3)
        self.assertEqual(p.decode(json.dumps(data), MAC)["t1tem"], -2.3)
        with self.assertRaises(ValueError):
            p.decode(json.dumps(data), "020000000002")

    async def test_apply_and_restore(self):
        for old, new in [(bytes(164), TARGET), (TARGET, bytes(164))]:
            with patch.object(p, "identity", return_value=MAC), patch.object(
                p, "request", side_effect=[old, b"\x01", new]
            ) as request:
                self.assertTrue(await p.change(HOST, MAC, old, new))
                self.assertEqual(request.await_args_list[1].args, (HOST, 0x72, new))

    async def test_external_change(self):
        with patch.object(p, "identity", return_value=MAC), patch.object(
            p, "request", return_value=b"x"*164
        ) as request:
            with self.assertRaisesRegex(p.StationError, "external_change"):
                await p.change(HOST, MAC, bytes(164), TARGET)
            request.assert_awaited_once_with(HOST, 0x70)

    async def test_readback_required(self):
        with patch.object(p, "identity", return_value=MAC), patch.object(
            p, "request", side_effect=[bytes(164), b"\x01"] + [bytes(164)] * 3
        ):
            with self.assertRaisesRegex(p.StationError, "readback"):
                await p.change(HOST, MAC, bytes(164), TARGET)

    async def test_delayed_port(self):
        old = TARGET[:2] + (8080).to_bytes(2, "big") + TARGET[4:]
        self.assertEqual(p.ReadbackError(old, TARGET).details,
                         {"actual": "8080", "desired": "8123", "fields": "PORT"})
        with patch.object(p, "identity", return_value=MAC), patch.object(
            p, "request", side_effect=[old, TimeoutError(), old, TARGET]
        ) as request:
            await p.change(HOST, MAC, old, TARGET)
            self.assertEqual([call.args[1] for call in request.await_args_list],
                             [0x70, 0x72, 0x70, 0x70])

    async def test_busy_read(self):
        with patch.object(p, "_exchange", side_effect=[p.StationError("busy"), TARGET]):
            self.assertEqual(await p.request(HOST, 0x70), TARGET)

    async def test_inspection_is_read_only_and_redacts_paths(self):
        data = dict(host=HOST, receiver="192.168.1.20", token="a"*18, port=8123,
                    interval="12", backup=bytes(164).hex())
        before = data.copy()
        actual = p.target({**data, "token": "b"*18, "port": 8080})
        with patch.object(p, "request", side_effect=[
            bytes.fromhex("0000001b" + MAC), actual
        ]) as request:
            report = await p.inspect_target(data, MAC, True)
            self.assertEqual([call.args[1] for call in request.await_args_list],
                             [0x10, 0x70])
        self.assertEqual(before, data)
        self.assertIn("8080", report)
        self.assertIn("8123", report)
        self.assertIn("abweichend", report)
        for secret in ("a"*18, "b"*18, "/api/webhook/", MAC):
            self.assertNotIn(secret, report)

    async def test_inspection_detects_exact_match(self):
        data = dict(host=HOST, receiver="192.168.1.20", token="a"*18, port=8123,
                    interval="12", backup=TARGET.hex())
        with patch.object(p, "identity", return_value=MAC), patch.object(
            p, "request", return_value=TARGET
        ):
            report = await p.inspect_target(data, MAC)
        self.assertEqual(report.count("match"), 3)
        self.assertIn("12 s", report)
