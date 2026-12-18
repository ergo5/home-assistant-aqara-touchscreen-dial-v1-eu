"""Check isolated UI calculations from the archived Dial V1 EU 1.2.4_0018 GUI."""

import argparse
import hashlib
import struct
from pathlib import Path

from unicorn import UC_ARCH_ARM, UC_MODE_THUMB, UC_PROT_READ, UC_PROT_WRITE, Uc
from unicorn.arm_const import (
    UC_ARM_REG_CPSR,
    UC_ARM_REG_PC,
    UC_ARM_REG_R0,
    UC_ARM_REG_R1,
    UC_ARM_REG_R4,
    UC_ARM_REG_R5,
    UC_ARM_REG_R6,
    UC_ARM_REG_R7,
    UC_ARM_REG_R8,
    UC_ARM_REG_R9,
)

GUI_SHA256 = "476a0ec5b2d075ead1ede561351f37d2060caf891edbd80e652346c74e471571"
TEXT_BASE = 0x10000  # First PT_LOAD, file offset zero in this exact build
DATA = 0x400000
STEPS = (-10, -3, -1, 0, 1, 3, 10)


def run_block(cpu: Uc, start: int, end: int) -> None:
    """Run a short Thumb block up to the exclusive end address."""
    cpu.emu_start(start | 1, end, count=16)
    if cpu.reg_read(UC_ARM_REG_PC) != end:
        raise RuntimeError(f"Unexpected exit from block {start:#x}")


def settings(cpu: Uc, current: int, step: int, low: int, high: int) -> int:
    # Nonempty, zero-based list. Supply the item count in place of a UI call.
    cpu.reg_write(UC_ARM_REG_R5, step)
    cpu.reg_write(UC_ARM_REG_R6, current)
    run_block(cpu, 0x111B12, 0x111B14)
    cpu.reg_write(UC_ARM_REG_R0, high - low + 1)
    run_block(cpu, 0x111B18, 0x111B24)
    return cpu.reg_read(UC_ARM_REG_R1)


def brightness(cpu: Uc, current: int, step: int, low: int, high: int) -> int:
    cpu.reg_write(UC_ARM_REG_R5, current)
    cpu.reg_write(UC_ARM_REG_R8, step)
    run_block(cpu, 0xCBA88, 0xCBA8A)
    # Substitute the two UI reads between addition and clamping.
    cpu.reg_write(UC_ARM_REG_R9, low)
    cpu.reg_write(UC_ARM_REG_R7, high)
    run_block(cpu, 0xCBB42, 0xCBB50)
    return cpu.reg_read(UC_ARM_REG_R7)


def temperature(cpu: Uc, current: int, step: int, low: int, high: int) -> int:
    # Synthetic object fields at +0xe8, +0xec and +0xf0.
    cpu.mem_write(DATA + 0xE8, struct.pack("<III", low, high, current))
    cpu.reg_write(UC_ARM_REG_R4, DATA)
    cpu.reg_write(UC_ARM_REG_R6, step)
    run_block(cpu, 0xCDF1C, 0xCDF32)
    run_block(cpu, 0xCDF58, 0xCDF5A)
    return cpu.reg_read(UC_ARM_REG_R5)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("aqgui", type=Path)
    args = parser.parse_args()
    image = args.aqgui.read_bytes()
    if hashlib.sha256(image).hexdigest() != GUI_SHA256:
        parser.error("Expected bin/aqgui from Dial V1 EU 1.2.4_0018 (SHA-256 mismatch)")

    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    cpu.mem_map(DATA, 4096, UC_PROT_READ | UC_PROT_WRITE)
    for page in (0xCB000, 0xCD000, 0x111000):
        offset = page - TEXT_BASE
        cpu.mem_map(page, 4096)
        cpu.mem_write(page, image[offset : offset + 4096])

    for label, calculate, low, high, sign in (
        ("Settings index", settings, 0, 9, 1),
        ("Brightness", brightness, 1, 100, 1),
        ("Colour temperature", temperature, 200, 400, -1),
    ):
        count = 0
        for current in range(low, high + 1):
            for step in STEPS:
                result = calculate(cpu, current, step, low, high)
                equal = bool(cpu.reg_read(UC_ARM_REG_CPSR) & (1 << 30))
                expected = min(high, max(low, current + sign * step))
                if result != expected or equal != (expected == current):
                    raise RuntimeError(
                        f"{label} mismatch for {current=} {step=} "
                        f"{expected=} {result=} {equal=}"
                    )
                count += 1
        print(f"{label}: {count} cases passed")


if __name__ == "__main__":
    main()
