#!/usr/bin/env python3
"""Direct HAP write to the Aqara dial's hidden Software New URL characteristic.

Runs inside the Home Assistant container; reads the pairing from the config
entry HA already holds and talks to the panel itself. No new pairing is needed
and Home Assistant's own connection is left alone.

Set AQARA_HAP_TITLE to the owner's HomeKit config-entry title before use.

Modes:

    hap_dfu.py read                 # Software New Status/Number/Lumi Did
    hap_dfu.py write '<json>'       # or write @file
    hap_dfu.py run @file 30         # write, then poll the status for 30 s
    hap_dfu.py watch 60             # poll only

The setter takes a flat JSON document, not a URL:

    {"did":"lumi1.<serial>","filePath":"http://host/file.bin",
     "fileSize":"<bytes>","firmwareMD5":"<hex>","firmwareVersion":"1.2.4_0018"}

`firmwareVersion` must carry all four components or the setter counts build 0 and
rejects the document as a downgrade. `firmwareType` defaults to "main"; anything
else never reaches the burn. A wrong `firmwareMD5` stops after hashing, before
any flash, which is what the dry run relies on.

After an aborted attempt the device can keep a busy flag (`sys.matter_dfu_pending`
or the object's own active flag) and silently ignore later writes. A reboot is
expected to clear the non-persistent part, but its effect on the observed unit
has not been verified.
"""
import asyncio
import json
import os
import sys

from aiohomekit.characteristic_cache import CharacteristicCacheMemory
from aiohomekit.controller.ip.controller import IpController

CONFIG = "/config/.storage/core.config_entries"
TITLE = os.environ.get("AQARA_HAP_TITLE")

STATUS = (1, 1114123)
URL = (1, 1114124)
CHECKSUM = (1, 1114125)
NUMBER = (1, 1114126)
DID = (1, 1179651)


def pairing_data():
    if not TITLE:
        raise SystemExit("set AQARA_HAP_TITLE to the HomeKit config-entry title")
    entries = json.load(open(CONFIG))["data"]["entries"]
    for entry in entries:
        if entry.get("domain") == "homekit_controller" and entry.get("title") == TITLE:
            return entry["data"]
    raise SystemExit(f"no homekit_controller entry titled {TITLE}")


async def connect():
    from zeroconf.asyncio import AsyncZeroconf

    aiozc = AsyncZeroconf()
    controller = IpController(CharacteristicCacheMemory(), aiozc)
    pairing = controller.load_pairing("dial", pairing_data())
    if pairing is None:
        raise SystemExit("load_pairing returned None")
    await pairing._ensure_connected()
    return pairing, aiozc


async def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "read"
    if mode == "run":
        log = open("/config/tmp/run.log", "a", buffering=1)
        sys.stdout = log
        sys.stderr = log
    pairing, aiozc = await connect()
    try:
        if mode == "read":
            seen = await pairing.get_characteristics(
                [STATUS, URL, CHECKSUM, NUMBER, DID]
            )
            for (aid, iid), value in sorted(seen.items()):
                print(f"{aid}.{iid} = {value!r}")
        elif mode == "write":
            payload = sys.argv[2]
            if payload.startswith("@"):
                payload = open(payload[1:]).read().strip()
            print("writing URL payload:")
            print(payload)
            print("did =", (await pairing.get_characteristics([DID]))[DID])
            response = await pairing.put_characteristics([(1, URL[1], payload)])
            print("response =", response)
        elif mode == "run":
            payload = open(sys.argv[2]).read().strip()
            seconds = int(sys.argv[3]) if len(sys.argv) > 3 else 90

            def update(values):
                print("event:", values, flush=True)

            pairing.listeners.add(update)
            print("payload:", payload, flush=True)
            response = await pairing.put_characteristics([(1, URL[1], payload)])
            print("write response:", response, flush=True)
            for _ in range(seconds):
                await asyncio.sleep(0.5)
                status = await pairing.get_characteristics([STATUS])
                print("poll:", status, flush=True)
        elif mode == "watch":
            seconds = int(sys.argv[2]) if len(sys.argv) > 2 else 60

            def update(values):
                print("event:", values, flush=True)

            pairing.listeners.add(update)
            for _ in range(seconds):
                await asyncio.sleep(0.5)
                status = await pairing.get_characteristics([STATUS])
                print("poll:", status, flush=True)
        else:
            raise SystemExit(f"unknown mode {mode}")
    finally:
        await aiozc.async_close()


asyncio.run(main())
