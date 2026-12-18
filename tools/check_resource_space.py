"""Follow a synthetic resource update through DeviceControl, stopping before delivery."""

import argparse
import hashlib
import struct
from dataclasses import dataclass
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
    UC_ARM_REG_R3,
    UC_ARM_REG_SP,
)

from check_panel_dispatch import BUILDS, COMPARE, TEXT_BASE

# Dial virtual addresses. The S100 has the same branches at different offsets.
START = 0xD8B20
RETURN = 0xD8B40  # missing key or no callbacks, distinguished by the stored time
EMPTY_VALUE = 0xCFC7A
NO_RECORDS = 0xCFD24
NEXT_PATH = 0xCFBA0
MATCH = 0xCFB50  # before constructing any message
STOPS = {RETURN, EMPTY_VALUE, NO_RECORDS, NEXT_PATH, MATCH}
GET_LIST = 0x201000
ARGS = (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)


@dataclass(frozen=True)
class Case:
    stop: int
    name: bytes = b"level"
    device: bytes = b"lamp"
    value: bytes = b"1"
    indexed_device: bytes | None = b"lamp"
    indexed_name: bytes | None = b"level"
    callback: bool = True
    watched_device: bytes | None = b"lamp"
    watched_name: bytes = b"level"
    listed: bytes = b"peer"


CASES = (
    Case(RETURN, indexed_device=None),
    Case(RETURN, indexed_name=None),
    Case(RETURN, device=b"bulb"),
    Case(RETURN, device=b"lamp2"),
    Case(RETURN, name=b"other"),
    Case(RETURN, name=b"lev"),
    Case(RETURN, name=b"level2"),
    Case(RETURN, callback=False),
    Case(EMPTY_VALUE, value=b""),
    Case(NO_RECORDS, watched_device=None),
    Case(NEXT_PATH, watched_device=b"bulb"),
    Case(NEXT_PATH, watched_name=b"other"),
    Case(NEXT_PATH, watched_name=b"level2"),
    Case(NEXT_PATH, listed=b"else"),
    Case(MATCH),
    Case(MATCH, value=b"0"),
    # Give each name the same artificial index entry and receiver record.
    # A fictitious name is a control for the lack of a model check here.
    *(
        Case(
            MATCH,
            name,
            b"panel",
            indexed_device=b"panel",
            indexed_name=name,
            watched_device=b"panel",
            watched_name=name,
        )
        for name in (
            b"13.21.85",
            b"13.5.85",
            b"0.24.85",
            b"0.29.85",
            b"20.5.85",
            b"invented",
        )
    ),
)


def check(image: bytes, shift: int, list_shift: int, case: Case) -> None:
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    cpu.reg_write(UC_ARM_REG_C1_C0_2, 0xF00000)
    cpu.reg_write(UC_ARM_REG_FPEXC, 1 << 30)
    # Copy only the lookups, update loop, callback adapter and filters.
    blocks = [
        (start + shift, end + shift)
        for start, end in (
            (0xD7900, 0xD7A1C),
            (0xD82C0, 0xD839A),
            (0xD85D0, 0xD86A6),
            (START, 0xD8BF8),
            (0xD51C8, 0xD51CC),
            (0xCFD54, 0xCFD62),
            (0xCFAAC, MATCH),
            (0xCFC98, 0xCFC9E),
        )
    ]
    blocks.append((0x9F23C + list_shift, 0x9F270 + list_shift))
    clock = 0xE6D40 + shift
    stops = {pc + shift for pc in STOPS}
    pages = {addr & ~4095 for addr in stops | {clock, COMPARE}}
    for start, end in blocks:
        pages.update(range(start & ~4095, end, 4096))
    for page in pages:
        cpu.mem_map(page, 4096)
    for start, end in blocks:
        cpu.mem_write(start, image[start - TEXT_BASE : end - TEXT_BASE])

    cpu.mem_map(0x200000, 0x4000)
    cpu.reg_write(UC_ARM_REG_SP, 0x203F00)
    space, outer, inner, control, record, parent, agent = (
        0x200000 + i * 0x100 for i in range(7)
    )
    did, rid, value, listeners, copied, table, peer = (
        0x200700 + i * 0x40 for i in range(7)
    )
    entry = inner + 0x28

    def words(addr: int, *values: int) -> None:
        cpu.mem_write(addr, struct.pack(f"<{len(values)}I", *values))

    def string(addr: int, data: bytes) -> None:
        if len(data) > 15:
            raise ValueError("Expected a short string")
        words(addr, addr + 8, len(data))
        cpu.mem_write(addr + 8, data + b"\0")

    if case.indexed_device is not None:
        words(space + 0x10, outer)
        string(outer + 0x10, case.indexed_device)
    if case.indexed_name is not None:
        words(outer + 0x48, inner)
        string(inner + 0x10, case.indexed_name)
    string(entry, b"0")
    if case.callback:
        words(entry + 0x18, listeners, listeners + 4)
        words(listeners, control)
    # Use the original DeviceControl vtable for the callback and type getter.
    vtable = 0xFB03C if shift == 0 else 0xFA9E0
    cpu.mem_write(table, image[vtable - TEXT_BASE : vtable - TEXT_BASE + 16])
    words(control, table, parent)
    words(parent, parent + 8)
    words(parent + 12, GET_LIST | 1)
    words(agent + 0x20, peer, peer + 0x18)
    string(peer, case.listed)
    if case.watched_device is not None:
        words(control + 0x38, record, record + 0x90)
        string(record, b"peer")
        string(record + 0x30, case.watched_device)
        string(record + 0x48, case.watched_name)
    for reg, ptr in zip(ARGS, (space, did, rid, value)):
        cpu.reg_write(reg, ptr)
    for ptr, data in ((did, case.device), (rid, case.name), (value, case.value)):
        string(ptr, data)

    def intercept(machine: Uc, pc: int, size: int, data: object) -> None:
        if pc in stops:
            machine.emu_stop()
            return
        if pc not in (0x15FA0, COMPARE, 0x156FC, clock, 0x15458, 0x1595C, GET_LIST):
            return
        a, b, n = (machine.reg_read(reg) for reg in ARGS[:3])
        if pc == 0x15FA0:  # memcmp
            left, right = machine.mem_read(a, n), machine.mem_read(b, n)
            a = (int(left > right) - int(left < right)) & 0xFFFFFFFF
        elif pc == COMPARE:
            if a != value or image[b - TEXT_BASE : b - TEXT_BASE + 1] != b"\0":
                raise RuntimeError("Unexpected empty string comparison")
            a = len(case.value)
        elif pc == 0x156FC:  # string assignment
            if (a, b) != (entry, value):
                raise RuntimeError("Unexpected assignment")
            string(entry, case.value)
        elif pc == clock:
            a = 12345
            machine.reg_write(UC_ARM_REG_R1, 0)
        elif pc == 0x15458:  # allocate space for one callback
            if a != 4:
                raise RuntimeError("Unexpected callback count")
            a = copied
        elif pc == 0x1595C:  # memmove
            machine.mem_write(a, bytes(machine.mem_read(b, n)))
        else:
            a = agent
        machine.reg_write(UC_ARM_REG_R0, a)
        machine.reg_write(UC_ARM_REG_PC, machine.reg_read(UC_ARM_REG_LR))

    cpu.hook_add(UC_HOOK_CODE, intercept)
    cpu.emu_start((START + shift) | 1, 0, count=700)
    pc = cpu.reg_read(UC_ARM_REG_PC) - shift
    updated = (case.device, case.name) == (case.indexed_device, case.indexed_name)
    time = struct.unpack("<Q", cpu.mem_read(entry + 0x28, 8))[0]
    if pc != case.stop or time != (12345 if updated else 0):
        raise RuntimeError(f"Unexpected stop {pc:#x} or time {time} for {case}")
    ptr, length = struct.unpack("<II", cpu.mem_read(entry, 8))
    if bytes(cpu.mem_read(ptr, length)) != (case.value if updated else b"0"):
        raise RuntimeError(f"Unexpected stored value for {case}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ha_driven", type=Path)
    image = parser.parse_args().ha_driven.read_bytes()
    build = BUILDS.get(hashlib.sha256(image).hexdigest())
    if build is None:
        parser.error("Expected Dial V1 or S100 ha_driven (SHA-256 mismatch)")
    label, shift, list_shift = build
    for case in CASES:
        check(image, shift, list_shift, case)
    print(f"{label} — {len(CASES)} synthetic resource cases passed.")


if __name__ == "__main__":
    main()
