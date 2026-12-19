"""Offline tests for the single-attempt DFU dry-run runner."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch


def load_runner():
    characteristic_cache = types.ModuleType("aiohomekit.characteristic_cache")
    characteristic_cache.CharacteristicCacheMemory = object
    controller = types.ModuleType("aiohomekit.controller.ip.controller")
    controller.IpController = object
    modules = {
        "aiohomekit": types.ModuleType("aiohomekit"),
        "aiohomekit.characteristic_cache": characteristic_cache,
        "aiohomekit.controller": types.ModuleType("aiohomekit.controller"),
        "aiohomekit.controller.ip": types.ModuleType("aiohomekit.controller.ip"),
        "aiohomekit.controller.ip.controller": controller,
    }
    path = Path(__file__).resolve().parents[1] / "tools" / "hap_dfu_dryrun.py"
    spec = importlib.util.spec_from_file_location("hap_dfu_dryrun_under_test", path)
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, modules):
        spec.loader.exec_module(module)
    return module


RUNNER = load_runner()
VALID = {
    "did": "lumi1.test",
    "filePath": "http://server/dryrun.bin",
    "fileSize": "1024",
    "firmwareMD5": "0" * 64,
    "firmwareVersion": "1.2.4_0018",
}


class FakeConnection:
    def __init__(self, ev=True):
        self.ev = ev

    async def get_json(self, url):
        assert url == "/characteristics?id=1.1114123&ev=1"
        return {
            "characteristics": [
                {"aid": 1, "iid": 1114123, "value": -1, "ev": self.ev}
            ]
        }


class FakePairing:
    def __init__(self, did="lumi1.test", ev=True, subscription=None):
        self.did = did
        self.connection = FakeConnection(ev)
        self.subscription = subscription or {}
        self.listeners = set()
        self.writes = []
        self.closed = False

    async def get_characteristics(self, characteristics):
        if RUNNER.NUMBER in characteristics:
            return {
                RUNNER.STATUS: {"value": -1},
                RUNNER.NUMBER: {"value": "1.2.4_0018"},
                RUNNER.DID: {"value": self.did},
            }
        return {RUNNER.STATUS: {"value": -1}}

    async def subscribe(self, characteristics):
        assert characteristics == [RUNNER.STATUS]
        return self.subscription

    async def put_characteristics(self, characteristics):
        self.writes.append(characteristics)
        return {}

    async def close(self):
        self.closed = True


class FakeZeroconf:
    def __init__(self):
        self.closed = False

    async def async_close(self):
        self.closed = True


class PayloadTests(unittest.TestCase):
    def test_valid_payload(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "payload.json"
            path.write_text(json.dumps(VALID), encoding="utf-8")
            payload = json.loads(RUNNER.load_payload(path))
        self.assertEqual(payload, VALID)

    def test_payload_gates(self):
        cases = (
            ("fileSize", "1025"),
            ("firmwareMD5", "1" * 64),
            ("firmwareVersion", "1.2.3_0000"),
            ("filePath", "https://server/dryrun.bin"),
            ("filePath", "http://server/other.bin"),
        )
        for key, value in cases:
            with self.subTest(key=key, value=value), tempfile.TemporaryDirectory() as directory:
                payload = dict(VALID)
                payload[key] = value
                path = Path(directory) / "payload.json"
                path.write_text(json.dumps(payload), encoding="utf-8")
                with self.assertRaises(RuntimeError):
                    RUNNER.load_payload(path)

        with tempfile.TemporaryDirectory() as directory:
            payload = dict(VALID, unexpected=True)
            path = Path(directory) / "payload.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaises(RuntimeError):
                RUNNER.load_payload(path)


class RunnerTests(unittest.IsolatedAsyncioTestCase):
    async def run_with(self, pairing):
        aiozc = FakeZeroconf()

        async def connect():
            return pairing, aiozc

        with tempfile.TemporaryDirectory() as directory:
            payload = Path(directory) / "payload.json"
            log = Path(directory) / "run.log"
            payload.write_text(json.dumps(VALID), encoding="utf-8")
            argv = [
                "hap_dfu_dryrun.py",
                str(payload),
                str(log),
                "--seconds",
                "1",
            ]
            with patch.object(RUNNER, "connect", connect), patch.object(
                sys, "argv", argv
            ), contextlib.redirect_stdout(io.StringIO()):
                await RUNNER.main()
            self.assertTrue(aiozc.closed)
            return log.read_text(encoding="utf-8")

    async def test_confirmed_subscription_writes_exactly_once(self):
        pairing = FakePairing()
        log = await self.run_with(pairing)
        self.assertEqual(len(pairing.writes), 1)
        self.assertEqual(
            pairing.writes[0][0][:2], (1, RUNNER.URL[1])
        )
        self.assertTrue(pairing.closed)
        self.assertIn("raw HAP ev=1", log)
        self.assertIn("observation complete", log)

    async def test_unconfirmed_subscription_blocks_write(self):
        pairing = FakePairing(ev=False)
        with self.assertRaises(RuntimeError):
            await self.run_with(pairing)
        self.assertEqual(pairing.writes, [])
        self.assertTrue(pairing.closed)

    async def test_subscription_error_blocks_write(self):
        pairing = FakePairing(subscription={RUNNER.STATUS: {"status": -1}})
        with self.assertRaises(RuntimeError):
            await self.run_with(pairing)
        self.assertEqual(pairing.writes, [])
        self.assertTrue(pairing.closed)

    async def test_did_mismatch_blocks_write(self):
        pairing = FakePairing(did="lumi1.other")
        with self.assertRaises(RuntimeError):
            await self.run_with(pairing)
        self.assertEqual(pairing.writes, [])
        self.assertTrue(pairing.closed)

    async def test_numeric_ev_is_accepted(self):
        pairing = FakePairing(ev=1)
        await self.run_with(pairing)
        self.assertEqual(len(pairing.writes), 1)

    async def test_live_read_error_blocks_write(self):
        pairing = FakePairing()

        async def read_error(characteristics):
            return {
                RUNNER.STATUS: {"value": -1},
                RUNNER.NUMBER: {"status": -70409},
                RUNNER.DID: {"value": "lumi1.test"},
            }

        pairing.get_characteristics = read_error
        with self.assertRaisesRegex(RuntimeError, "live build read failed"):
            await self.run_with(pairing)
        self.assertEqual(pairing.writes, [])
        self.assertTrue(pairing.closed)

    async def test_connect_failure_closes_zeroconf(self):
        aiozc = FakeZeroconf()

        class FailingPairing:
            async def _ensure_connected(self):
                raise TimeoutError("connection timed out")

        pairing = FailingPairing()

        class Controller:
            def load_pairing(self, name, data):
                return pairing

        asyncio_module = types.ModuleType("zeroconf.asyncio")
        asyncio_module.AsyncZeroconf = lambda: aiozc
        modules = {
            "zeroconf": types.ModuleType("zeroconf"),
            "zeroconf.asyncio": asyncio_module,
        }
        with patch.object(RUNNER, "IpController", lambda *args: Controller()), patch.object(
            RUNNER, "pairing_data", lambda: {}
        ), patch.dict(sys.modules, modules):
            with self.assertRaises(TimeoutError):
                await RUNNER.connect()
        self.assertTrue(aiozc.closed)


if __name__ == "__main__":
    unittest.main()
