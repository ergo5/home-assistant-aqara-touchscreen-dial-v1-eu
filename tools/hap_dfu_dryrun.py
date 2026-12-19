#!/usr/bin/env python3
"""Run exactly one gated, wrong-checksum DFU dry run against the Aqara dial.

Runs inside the Home Assistant container. Set AQARA_HAP_TITLE to the owner's
HomeKit config-entry title. The payload must describe a 1024-byte plain-HTTP
object named dryrun.bin, declare firmware 1.2.4_0018 and contain 64 zero hex
characters as its deliberately wrong checksum.

    python3 hap_dfu_dryrun.py PAYLOAD_JSON LOG_FILE [--seconds 120]

The runner validates a fresh live DID/build read and confirms ev=1 for the
status characteristic before the sole firmware-document write. The HAP exchange
contains two PUTs: one notification subscription to STATUS, then one firmware
document to URL. An empty URL-write response is ambiguous; only the HTTP server
GET count and status events can show whether a transfer started. The runner has
no retry, reflash, reboot or unsubscribe path. Closing the pairing is the only
cleanup.
"""
import argparse
import asyncio
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
from urllib.parse import urlparse

from aiohomekit.characteristic_cache import CharacteristicCacheMemory
from aiohomekit.controller.ip.controller import IpController

CONFIG = "/config/.storage/core.config_entries"
TITLE = os.environ.get("AQARA_HAP_TITLE")
EXPECTED_VERSION = "1.2.4_0018"
EXPECTED_SIZE = "1024"
EXPECTED_CHECKSUM = "0" * 64

STATUS = (1, 1114123)
URL = (1, 1114124)
NUMBER = (1, 1114126)
DID = (1, 1179651)

LOG_PATH = None


def emit(message):
    line = f"{datetime.now(timezone.utc).isoformat()} {message}"
    print(line, flush=True)
    if LOG_PATH is not None:
        with LOG_PATH.open("a", encoding="utf-8") as log:
            log.write(line + "\n")


def pairing_data():
    if not TITLE:
        raise RuntimeError("set AQARA_HAP_TITLE to the HomeKit config-entry title")
    with open(CONFIG, encoding="utf-8") as config:
        entries = json.load(config)["data"]["entries"]
    for entry in entries:
        if entry.get("domain") == "homekit_controller" and entry.get("title") == TITLE:
            return entry["data"]
    raise RuntimeError("no matching homekit_controller config entry")


def load_payload(path):
    with path.open(encoding="utf-8") as source:
        payload = json.load(source)
    required = {"did", "filePath", "fileSize", "firmwareMD5", "firmwareVersion"}
    if not isinstance(payload, dict) or not required <= payload.keys():
        raise RuntimeError("payload must be the flat firmware JSON document")
    if set(payload) - required - {"firmwareType"}:
        raise RuntimeError("payload contains unexpected keys")
    if not isinstance(payload["did"], str) or not payload["did"].startswith("lumi1."):
        raise RuntimeError("payload DID has an unexpected shape")
    if payload["fileSize"] != EXPECTED_SIZE:
        raise RuntimeError("payload size must be the string 1024")
    if payload["firmwareMD5"] != EXPECTED_CHECKSUM:
        raise RuntimeError("payload checksum must be exactly 64 zero characters")
    if payload["firmwareVersion"] != EXPECTED_VERSION:
        raise RuntimeError("payload version must be 1.2.4_0018")
    if payload.get("firmwareType", "main") != "main":
        raise RuntimeError("payload firmwareType must be main")
    url = urlparse(payload["filePath"])
    if url.scheme != "http" or not url.netloc or url.path != "/dryrun.bin":
        raise RuntimeError("payload URL must be plain HTTP with path /dryrun.bin")
    return json.dumps(payload, separators=(",", ":"))


async def connect():
    from zeroconf.asyncio import AsyncZeroconf

    aiozc = AsyncZeroconf()
    controller = IpController(CharacteristicCacheMemory(), aiozc)
    pairing = controller.load_pairing("dial-dryrun", pairing_data())
    if pairing is None:
        await aiozc.async_close()
        raise RuntimeError("load_pairing returned None")
    try:
        await pairing._ensure_connected()
    except Exception:
        await aiozc.async_close()
        raise
    return pairing, aiozc


async def close_pairing(pairing, aiozc):
    if pairing is not None:
        try:
            await pairing.close()
        except Exception as exc:
            emit(f"pairing close warning: {type(exc).__name__}")
    if aiozc is not None:
        await aiozc.async_close()


async def main():
    global LOG_PATH
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("payload", type=Path)
    parser.add_argument("log", type=Path)
    parser.add_argument("--seconds", type=int, default=120)
    args = parser.parse_args()
    if not 1 <= args.seconds <= 120:
        parser.error("--seconds must be between 1 and 120")
    LOG_PATH = args.log

    pairing = None
    aiozc = None
    write_call_attempted = False
    try:
        payload = load_payload(args.payload)
        emit("preflight payload shape valid; no device write has occurred")
        pairing, aiozc = await connect()
        seen = await pairing.get_characteristics([STATUS, NUMBER, DID])
        for characteristic, label in ((NUMBER, "build"), (DID, "DID")):
            if "value" not in seen[characteristic]:
                raise RuntimeError(f"live {label} read failed: {seen[characteristic]!r}")
        if seen[NUMBER]["value"] != EXPECTED_VERSION:
            raise RuntimeError(f"live build is not {EXPECTED_VERSION}")
        if seen[DID]["value"] != json.loads(payload)["did"]:
            raise RuntimeError("live DID does not match payload")
        emit(f"preflight live build={EXPECTED_VERSION}; DID matches; status={seen[STATUS]!r}")

        def update(values):
            if STATUS in values:
                emit(f"event status={values[STATUS]!r}")

        pairing.listeners.add(update)
        subscription = await pairing.subscribe([STATUS])
        if subscription:
            raise RuntimeError(f"subscription returned errors: {subscription!r}")
        readback = await pairing.connection.get_json(
            f"/characteristics?id={STATUS[0]}.{STATUS[1]}&ev=1"
        )
        rows = [
            row
            for row in readback.get("characteristics", [])
            if row.get("aid") == STATUS[0] and row.get("iid") == STATUS[1]
        ]
        if len(rows) != 1 or rows[0].get("ev") not in (True, 1):
            raise RuntimeError("status notification subscription was not confirmed by ev=1")
        emit("preflight notifications confirmed by raw HAP ev=1")

        write_call_attempted = True
        emit("writing the firmware document exactly once")
        response = await pairing.put_characteristics([(1, URL[1], payload)])
        emit(
            f"sole write response={response!r}; an empty response is ambiguous, "
            "use the HTTP GET count and status events as transfer evidence"
        )

        for _ in range(args.seconds * 2):
            await asyncio.sleep(0.5)
            try:
                current = await pairing.get_characteristics([STATUS])
                emit(f"poll status={current[STATUS]!r}")
            except Exception as exc:
                emit(f"poll warning: {type(exc).__name__}: {exc}")
        emit(
            "observation complete; no further device writes will occur; "
            "zero HTTP GETs is not a successful transfer and must not trigger a retry"
        )
    except Exception as exc:
        emit(
            f"abort type={type(exc).__name__} "
            f"write_call_attempted={write_call_attempted}: {exc}"
        )
        raise
    finally:
        await close_pairing(pairing, aiozc)
        emit("pairing closed")


if __name__ == "__main__":
    asyncio.run(main())
