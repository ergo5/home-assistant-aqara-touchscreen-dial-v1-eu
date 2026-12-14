"""Check the ha_driven resource comparison branches in two archived panel builds."""

import argparse
import hashlib
import struct
from pathlib import Path

from unicorn import UC_ARCH_ARM, UC_HOOK_CODE, UC_MODE_THUMB, Uc
from unicorn.arm_const import (
    UC_ARM_REG_LR,
    UC_ARM_REG_PC,
    UC_ARM_REG_R0,
    UC_ARM_REG_R1,
    UC_ARM_REG_R4,
    UC_ARM_REG_R7,
    UC_ARM_REG_R9,
    UC_ARM_REG_SP,
)

# In the two pinned builds, these comparison blocks and destinations have
# identical relative positions. The string pointers differ between builds.
BUILDS = {
    "b360065524844372d5fa047fe309583aace625eb4bd3b0d646ef730e6c1b2002": (
        "Dial V1 1.2.4_0018",
        0,
    ),
    "236198e342f331f66249faf267a8314c3dc61faa9930f46eae486a9ad47522c2": (
        "S100 1.2.0_0005",
        -0x5D8,
    ),
}
TEXT_BASE = 0x10000
COMPARE = 0x15598
ENTRY = 0xD4EF0
FALLTHROUGH = 0xD4F24
DEV_CONTROL = 0xCEF28
CASES = {
    b"20.5.85": DEV_CONTROL,
    b"20.1.85": 0xD0C7C,
    b"20.6.85": 0xD4878,
    b"20.7.85": 0xD3608,
    b"8.0.2156": 0xD3C0C,
    b"0.3.85": FALLTHROUGH,
    b"0.24.85": FALLTHROUGH,
    b"0.29.85": FALLTHROUGH,
}


def check(image: bytes, shift: int) -> None:
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    # Map empty landing pages, with only the comparison blocks populated.
    blocks = (
        (ENTRY, FALLTHROUGH),
        (0xD505E, 0xD506A),
        (0xD5100, 0xD512C),
        (0xD5146, 0xD514E),
        (0xD5168, 0xD5186),
    )
    stops = {dest + shift for dest in CASES.values()}
    addresses = stops | {COMPARE} | {start + shift for start, _ in blocks}
    for page in {address & ~4095 for address in addresses}:
        cpu.mem_map(page, 4096)
    for start, end in blocks:
        begin = start + shift
        offset = begin - TEXT_BASE
        cpu.mem_write(begin, image[offset : offset + (end - start)])

    def intercept(machine: Uc, pc: int, size: int, data: object) -> None:
        if pc in stops:
            machine.emu_stop()
            return
        if pc != COMPARE:
            return
        # These branches use only equality. Read the actual constant selected
        # by the Thumb code and substitute the synthetic input for std::string.
        offset = machine.reg_read(UC_ARM_REG_R1) - TEXT_BASE
        literal = image[offset : offset + 32].split(b"\0", 1)[0]
        if literal not in CASES:
            raise RuntimeError(f"Unexpected comparison at file offset {offset:#x}")
        machine.reg_write(UC_ARM_REG_R0, int(resource != literal))
        machine.reg_write(UC_ARM_REG_PC, machine.reg_read(UC_ARM_REG_LR))

    cpu.hook_add(UC_HOOK_CODE, intercept)
    for resource, dest in CASES.items():
        cpu.emu_start((ENTRY + shift) | 1, 0, count=64)
        if cpu.reg_read(UC_ARM_REG_PC) != dest + shift:
            raise RuntimeError(f"Unexpected branch for {resource.decode()}")


# Non-group record, after the subject match. These addresses are branch
# destinations before any of the agent, cloud or LAN calls are made.
NEXT_RECORD = 0xCF0E2
AGENT_PID = 0xCF2CC
AGENT_SUBJECT = 0xCF2D8
CLOUD = 0xCF2EA
LAN = 0xCF18E
ROUTES = (
    # rid, type, subjectId, pid, expected destination
    (b"level", b"subscribe", b"lamp", b"peer", LAN),
    (b"other", b"subscribe", b"lamp", b"peer", NEXT_RECORD),
    (b"level", b"other", b"lamp", b"peer", NEXT_RECORD),
    (b"level", b"subscribe", b"lamp", b"local", AGENT_PID),
    (b"level", b"subscribe", b"local", b"peer", AGENT_SUBJECT),
    (b"level", b"subscribe", b"lamp", b"", CLOUD),
)


def check_routes(image: bytes, shift: int) -> None:
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    init, init_end = 0xCF096 + shift, 0xCF0AE + shift
    start, end = 0xCF10E + shift, LAN + shift
    equal = 0xD5228 + shift
    stops = {row[-1] + shift for row in ROUTES}
    for page in {address & ~4095 for address in stops | {init, start, equal, COMPARE}}:
        cpu.mem_map(page, 4096)
    # Let the original constant loads supply the record type for comparison.
    cpu.mem_write(init, image[init - TEXT_BASE : init_end - TEXT_BASE])
    cpu.emu_start(init | 1, init_end, count=6)
    cpu.mem_write(start, image[start - TEXT_BASE : end - TEXT_BASE])

    # Stand-ins for the current record and the virtual getter. The strings
    # live in a Python mapping keyed by their addresses in the emulated code.
    stack = 0x200000
    record, control, parent, table, getter = (stack + n * 256 for n in range(1, 6))
    cpu.mem_map(stack, 4096)
    cpu.reg_write(UC_ARM_REG_SP, stack)
    cpu.reg_write(UC_ARM_REG_R9, stack + 0x90)
    for ptr, value in (
        (stack + 0xC, control),
        (control + 4, parent),
        (parent, table),
        (table + 0x14, getter | 1),
    ):
        cpu.mem_write(ptr, struct.pack("<I", value))

    def intercept(machine: Uc, pc: int, size: int, data: object) -> None:
        if pc in stops:
            machine.emu_stop()
            return
        if pc not in (getter, equal, COMPARE):
            return
        left = machine.reg_read(UC_ARM_REG_R0)
        right = machine.reg_read(UC_ARM_REG_R1)
        if pc == getter:
            strings[left] = b"local"
            machine.mem_write(left, struct.pack("<I", left + 8))
        elif pc == equal:
            machine.reg_write(UC_ARM_REG_R0, int(strings[left] == strings[right]))
        else:
            offset = right - TEXT_BASE
            literal = image[offset : offset + 32].split(b"\0", 1)[0]
            machine.reg_write(UC_ARM_REG_R0, int(strings[left] != literal))
        machine.reg_write(UC_ARM_REG_PC, machine.reg_read(UC_ARM_REG_LR))

    cpu.hook_add(UC_HOOK_CODE, intercept)
    for rid, kind, subject, pid, dest in ROUTES:
        strings = {
            stack + 0x40: b"level",
            record + 0x28: subject,
            record + 0x40: kind,
            record + 0x58: rid,
            record + 0x88: pid,
        }
        cpu.reg_write(UC_ARM_REG_R4, record)
        cpu.reg_write(UC_ARM_REG_R7, record + 0x28)
        cpu.emu_start(start | 1, 0, count=64)
        if cpu.reg_read(UC_ARM_REG_PC) != dest + shift:
            raise RuntimeError(f"Unexpected route for {rid}, {kind}, {subject}, {pid}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ha_driven", type=Path)
    args = parser.parse_args()
    image = args.ha_driven.read_bytes()
    build = BUILDS.get(hashlib.sha256(image).hexdigest())
    if build is None:
        parser.error(
            "Expected a verified Dial V1 or S100 bin/ha_driven (SHA-256 mismatch)"
        )
    label, shift = build
    check(image, shift)
    check_routes(image, shift)
    print(f"{label} — {len(CASES)} dispatch and {len(ROUTES)} routing cases passed.")


if __name__ == "__main__":
    main()
