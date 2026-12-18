"""Check isolated ha_driven comparison branches in two archived panel builds."""

import argparse
import hashlib
import struct
from pathlib import Path

from unicorn import UC_ARCH_ARM, UC_HOOK_CODE, UC_MODE_THUMB, Uc
from unicorn.arm_const import (
    UC_ARM_REG_C1_C0_2,
    UC_ARM_REG_FPEXC,
    UC_ARM_REG_LR,
    UC_ARM_REG_PC,
    UC_ARM_REG_R0,
    UC_ARM_REG_R1,
    UC_ARM_REG_R2,
    UC_ARM_REG_R4,
    UC_ARM_REG_R6,
    UC_ARM_REG_R7,
    UC_ARM_REG_R9,
    UC_ARM_REG_SP,
)

# Each tuple gives the build, resource/configuration shift and LAN dispatcher
# shift relative to the Dial. The string pointers differ between builds.
BUILDS = {
    "b360065524844372d5fa047fe309583aace625eb4bd3b0d646ef730e6c1b2002": (
        "Dial V1 1.2.4_0018",
        0,
        0,
    ),
    "236198e342f331f66249faf267a8314c3dc61faa9930f46eae486a9ad47522c2": (
        "S100 1.2.0_0005",
        -0x5D8,
        -0x578,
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


RESOURCE_BLOCKS = (
    (ENTRY, FALLTHROUGH),
    (0xD505E, 0xD506A),
    (0xD5100, 0xD512C),
    (0xD5146, 0xD514E),
    (0xD5168, 0xD5186),
)

# Only string comparisons are mapped. Each positive control stops at the
# first instruction after the matching branch, before the handler runs.
UNRECOGNIZED = 0x92E30
LAN_NAMES = {
    b"/lumi/lan/heartbeat": 0x92D0E,
    b"/lumi/lan/subscribe": 0x92D00,
    b"/lumi/gw/panel/config/down": UNRECOGNIZED,
    b"add_subscribe": UNRECOGNIZED,
    b"20.5.85": UNRECOGNIZED,
}
LAN_BLOCKS = (
    (0x92C80, 0x92C94),
    (0x92CA4, 0x92CB4),
    (0x92CC4, 0x92CD4),
    (0x92CE0, 0x92D00),
    (0x92D1A, 0x92D2A),
    (0x92D36, 0x92D46),
    (0x92D52, 0x92D62),
    (0x92D6E, 0x92D7E),
    (0x92D8A, 0x92D9A),
    (0x92DA8, 0x92DB8),
    (0x92DC4, 0x92DD4),
    (0x92DFE, 0x92E0E),
)


def check_names(
    image: bytes,
    shift: int,
    blocks: tuple[tuple[int, int], ...],
    cases: dict[bytes, int],
) -> None:
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    # Map empty landing pages, with only the comparison blocks populated.
    stops = {dest + shift for dest in cases.values()}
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
        if not literal or not literal.isascii() or len(literal) == 32:
            raise RuntimeError(f"Unexpected comparison at file offset {offset:#x}")
        compared.append(literal)
        machine.reg_write(UC_ARM_REG_R0, int(name != literal))
        machine.reg_write(UC_ARM_REG_PC, machine.reg_read(UC_ARM_REG_LR))

    cpu.hook_add(UC_HOOK_CODE, intercept)
    for name, dest in cases.items():
        compared = []
        cpu.emu_start((blocks[0][0] + shift) | 1, 0, count=128)
        if cpu.reg_read(UC_ARM_REG_PC) != dest + shift:
            raise RuntimeError(f"Unexpected branch for {name.decode()}")
        if dest not in (UNRECOGNIZED, FALLTHROUGH) and compared[-1:] != [name]:
            raise RuntimeError(f"No matching comparison for {name.decode()}")
        if dest == UNRECOGNIZED and len(set(compared)) != 13:
            raise RuntimeError("Incomplete LAN name comparison")
        if dest == FALLTHROUGH and set(compared) != {
            key for key, target in cases.items() if target != FALLTHROUGH
        }:
            raise RuntimeError("Incomplete resource comparison")


# The existing-record branch compares the configuration time for equality.
# "Continue" means only that this particular skip was not taken.
SKIP = 0xD44B6
CONTINUE = 0xD4212
CONFIG_CASES = (
    # operation, saved time, incoming time, expected branch
    (b"add_subscribe", 10, 10, SKIP),
    (b"add_subscribe", 10, 11, CONTINUE),
    (b"add_subscribe", 10, 9, CONTINUE),
    (b"del_subscribe", 10, 10, CONTINUE),
)


def check_config(image: bytes, shift: int) -> None:
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    # The compiler uses VFP registers to hold string pointers.
    cpu.reg_write(UC_ARM_REG_C1_C0_2, 0xF00000)
    cpu.reg_write(UC_ARM_REG_FPEXC, 1 << 30)
    init, init_end = 0xD409C + shift, 0xD40CE + shift
    start, end = 0xD41F6 + shift, CONTINUE + shift
    stops = {SKIP + shift, end}
    for page in {address & ~4095 for address in stops | {init, start, COMPARE}}:
        cpu.mem_map(page, 4096)
    cpu.mem_write(init, image[init - TEXT_BASE : init_end - TEXT_BASE])
    cpu.mem_write(start, image[start - TEXT_BASE : end - TEXT_BASE])
    saved, incoming, label = 0x200000, 0x200100, 0x200200
    cpu.mem_map(saved, 4096)
    cpu.reg_write(UC_ARM_REG_R2, label)
    cpu.reg_write(UC_ARM_REG_R4, incoming)
    cpu.reg_write(UC_ARM_REG_R6, saved)
    cpu.emu_start(init | 1, init_end, count=16)

    def intercept(machine: Uc, pc: int, size: int, data: object) -> None:
        if pc in stops:
            machine.emu_stop()
        elif pc == COMPARE:
            offset = machine.reg_read(UC_ARM_REG_R1) - TEXT_BASE
            literal = image[offset : offset + 32].split(b"\0", 1)[0]
            if machine.reg_read(UC_ARM_REG_R0) != label or literal != b"add_subscribe":
                raise RuntimeError("Unexpected configuration comparison")
            machine.reg_write(UC_ARM_REG_R0, int(operation != literal))
            machine.reg_write(UC_ARM_REG_PC, machine.reg_read(UC_ARM_REG_LR))

    cpu.hook_add(UC_HOOK_CODE, intercept)
    for operation, old, new, dest in CONFIG_CASES:
        cpu.mem_write(saved + 0xE8, struct.pack("<I", old))
        cpu.mem_write(incoming + 0xE8, struct.pack("<I", new))
        cpu.emu_start(start | 1, 0, count=16)
        if cpu.reg_read(UC_ARM_REG_PC) != dest + shift:
            raise RuntimeError(f"Unexpected branch for {operation}, {old}, {new}")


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
    label, shift, lan_shift = build
    check_names(image, shift, RESOURCE_BLOCKS, CASES)
    check_config(image, shift)
    check_routes(image, shift)
    check_names(image, lan_shift, LAN_BLOCKS, LAN_NAMES)
    print(
        f"{label} — {len(CASES)} dispatch, {len(CONFIG_CASES)} configuration, "
        f"{len(ROUTES)} routing and {len(LAN_NAMES)} LAN name cases passed."
    )


if __name__ == "__main__":
    main()
