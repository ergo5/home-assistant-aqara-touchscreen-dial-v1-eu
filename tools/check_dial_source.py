"""Verify the internal panel action source formatter in EU build 1.2.4_0018."""

import argparse
import hashlib
from pathlib import Path

from unicorn import UC_ARCH_ARM, UC_HOOK_CODE, UC_MODE_THUMB, Uc
from unicorn.arm_const import (
    UC_ARM_REG_LR,
    UC_ARM_REG_PC,
    UC_ARM_REG_R0,
    UC_ARM_REG_R1,
    UC_ARM_REG_R2,
    UC_ARM_REG_R3,
    UC_ARM_REG_R7,
    UC_ARM_REG_SP,
)

SHA256 = "0ac586bed30de174dd89932a499494283069101d42a8b73f566272783a9ed06b"
CALLER = range(0xC1BBC, 0xC1BDE)
FORMATTER = range(0x160A8, 0x16488)
PANEL_ID = 0x200000
FRAME = 0x206000
ARGS = (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)


def read_string(cpu: Uc, address: int) -> bytes:
    return bytes(cpu.mem_read(address, 160)).split(b"\0", 1)[0]


def emulate_call(cpu: Uc, pc: int, size: int, timestamp: int) -> None:
    """Replace the clock and library calls with fixed local equivalents."""
    if pc in CALLER or pc in FORMATTER:
        return
    a, b, c, d = (cpu.reg_read(reg) for reg in ARGS)
    if pc == 0x15D18:  # clock
        a = timestamp & 0xFFFFFFFF
        cpu.reg_write(UC_ARM_REG_R1, timestamp >> 32)
    elif pc == 0x128A8:  # memset
        cpu.mem_write(a, bytes([b]) * c)
    elif pc == 0x12A8C:  # memcpy
        cpu.mem_write(a, bytes(cpu.mem_read(b, c)))
    elif pc == 0x12C90:  # strcat
        cpu.mem_write(a, read_string(cpu, a) + read_string(cpu, b) + b"\0")
    elif pc == 0x12A2C:  # strlen
        a = len(read_string(cpu, a))
    elif pc == 0x12E40:  # sprintf
        fmt = read_string(cpu, b)
        if fmt == b"%d":
            value = fmt % c
        elif fmt == b"%lld,":
            value = b"%d," % (c | (d << 32))
        elif fmt == b"%s.trg=%d":
            value = fmt % (read_string(cpu, c), d)
        else:
            raise RuntimeError(f"Unexpected format {fmt!r}")
        cpu.mem_write(a, value + b"\0")
        a = len(value)
    else:
        raise RuntimeError(f"Unexpected call at {pc:#x}")
    cpu.reg_write(UC_ARM_REG_R0, a)
    cpu.reg_write(UC_ARM_REG_PC, cpu.reg_read(UC_ARM_REG_LR))


def check(image: bytes, panel: bytes, timestamp: int) -> None:
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    # Empty pages for intercepted calls. Load only the two code ranges,
    # their literal pool and format strings from the first ELF segment.
    for page in (0x12000, 0x15000, 0x16000, 0xC1000, 0xFC000):
        cpu.mem_map(page, 4096)
    for start, end in (
        (CALLER.start, CALLER.stop),
        (FORMATTER.start, 0x164DC),
        (0xFC9E8, 0xFCA04),
    ):
        cpu.mem_write(start, image[start - 0x10000 : end - 0x10000])
    cpu.mem_map(PANEL_ID, 0x8000)
    cpu.mem_write(PANEL_ID, panel + b"\0")
    cpu.reg_write(UC_ARM_REG_R3, PANEL_ID)
    cpu.reg_write(UC_ARM_REG_R7, FRAME)
    cpu.reg_write(UC_ARM_REG_SP, FRAME - 4096)
    cpu.hook_add(UC_HOOK_CODE, emulate_call, user_data=timestamp)
    cpu.emu_start(CALLER.start | 1, CALLER.stop, count=600)
    if cpu.reg_read(UC_ARM_REG_PC) != CALLER.stop:
        raise RuntimeError("The formatter did not return to the expected instruction")
    if read_string(cpu, FRAME + 0x58) != b"45,,%d,%s.trg=3,," % (timestamp, panel):
        raise RuntimeError("Unexpected panel source fields")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sysservice", type=Path)
    args = parser.parse_args()
    image = args.sysservice.read_bytes()
    if hashlib.sha256(image).hexdigest() != SHA256:
        parser.error(
            "Expected bin/sysservice from Dial V1 EU 1.2.4_0018 (SHA-256 mismatch)"
        )
    for panel in (b"panel_test", b"panel_other"):
        for timestamp in (12345, 1234567890123):
            check(image, panel, timestamp)
    print("Panel source formatter: 4 synthetic cases passed")


if __name__ == "__main__":
    main()
