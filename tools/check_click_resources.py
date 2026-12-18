"""Trace synthetic switch clicks up to the Dial's internal report call."""

import argparse
import hashlib
import struct
from pathlib import Path

from unicorn import UC_ARCH_ARM, UC_HOOK_CODE, UC_MODE_THUMB, Uc
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP

from check_dial_source import ARGS, SHA256, read_string

# These are switch IDs in resReportWrilessClickState. They do not establish
# the physical layout, a Home Assistant button number or a rotation mapping.
SWITCHES = {
    **{0x11 + i: f"13.{4 + i}.85" for i in range(3)},
    **{0x81 + i: f"13.{21 + i}.85" for i in range(6)},
}
REPORT = 0x30494
DONE = 0x4E5BA


def check(image: bytes, switch: int, value: int, enabled: bool) -> None:
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for page in (
        0x12000,
        0x16000,
        0x30000,
        0x46000,
        0x47000,
        0x48000,
        0x4E000,
        0x100000,
        0x12E000,
        0x200000,
    ):
        cpu.mem_map(page, 4096)
    # Only the click selector, integer setter, report preparation, ID
    # formatter and their constants. The second ELF segment has a different bias.
    for start, end in (
        (0x4E158, 0x4E60C),
        (0x47E80, 0x48032),
        (0x4793C, 0x47956),
        (0x46E64, 0x46F9C),
        (0x477F8, 0x47834),
        (0x100904, 0x100970),
        (0x12E000, 0x12F000),
    ):
        bias = 0x20000 if start == 0x12E000 else 0x10000
        cpu.mem_write(start, image[start - bias : end - bias])

    def intercept(machine: Uc, pc: int, size: int, data: object) -> None:
        if pc in (REPORT, DONE):
            machine.emu_stop()
            return
        if pc not in (0x12D74, 0x12E40, 0x46B04, 0x160A8):
            return
        dest, fmt, arg, first = (machine.reg_read(reg) for reg in ARGS)
        if pc == 0x12D74:  # snprintf of the resource ID
            if read_string(machine, arg) != b"%d.%d.%d":
                raise RuntimeError("Unexpected resource format")
            rest = struct.unpack(
                "<II", machine.mem_read(machine.reg_read(UC_ARM_REG_SP), 8)
            )
            result = b"%d.%d.%d" % (first, *rest)
            if len(result) >= fmt:
                raise RuntimeError("Truncated resource name")
            machine.mem_write(dest, result + b"\0")
        elif pc == 0x12E40:  # sprintf of the integer value
            if read_string(machine, fmt) != b"%d":
                raise RuntimeError("Unexpected value format")
            machine.mem_write(dest, b"%d\0" % arg)
        # Skip local ID initialization and source formatting. Neither result
        # is needed to check the selected resource and value.
        machine.reg_write(UC_ARM_REG_PC, machine.reg_read(UC_ARM_REG_LR))

    cpu.hook_add(UC_HOOK_CODE, intercept)
    cpu.reg_write(UC_ARM_REG_SP, 0x200F00)
    for reg, data in zip(ARGS, (switch, value, int(enabled))):
        cpu.reg_write(reg, data)
    cpu.emu_start(0x4E159, 0, count=400)
    expected = SWITCHES.get(switch) if enabled else None
    if cpu.reg_read(UC_ARM_REG_PC) != (REPORT if expected else DONE):
        raise RuntimeError(f"Unexpected stop for {switch:#x}, enabled={enabled}")
    if expected:
        name, result = (read_string(cpu, cpu.reg_read(reg)) for reg in ARGS[2:])
        if (name, result) != (expected.encode(), str(value).encode()):
            raise RuntimeError(f"Unexpected resource or value for {switch:#x}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sysservice", type=Path)
    image = parser.parse_args().sysservice.read_bytes()
    if hashlib.sha256(image).hexdigest() != SHA256:
        parser.error("Expected Dial V1 EU 1.2.4_0018 sysservice (SHA-256 mismatch)")
    for switch in SWITCHES:
        check(image, switch, 1, True)
        check(image, switch, 2, True)
        check(image, switch, 1, False)
    check(image, 0x87, 1, True)
    print(f"Dial V1 — {3 * len(SWITCHES) + 1} synthetic click cases passed.")


if __name__ == "__main__":
    main()
