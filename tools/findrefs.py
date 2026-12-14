#!/usr/bin/env python3
"""Locate the code sites that load the address of a given string.

Companion to `strrefs.py`: instead of annotating the whole listing, it answers
"who references this string". It matches `movw rN,#lo` followed by `movt rN,#hi`
and `ldr rN,[pc,#off]` literal-pool slots whose value equals the string address.

Read-only: it never runs or modifies the analysed file.

Usage:
    findrefs.py <elf-file> <needle> [<needle> ...]

Expected output: the virtual addresses found for each needle and the instruction
sites that load them, or `(none)`. A needle with no site is usually referenced
from a data table rather than from code.

Requires: binutils `objdump` with ARM support.
"""
import re
import subprocess
import sys

MOVW = re.compile(r"movw\s+([a-z0-9]+),\s+#(0x[0-9a-f]+|\d+)")
MOVT = re.compile(r"movt\s+([a-z0-9]+),\s+#(0x[0-9a-f]+|\d+)")
LDR = re.compile(r"ldr\s+([a-z0-9]+),\s*\[pc,\s*#(0x[0-9a-f]+|\d+)\]")


def sections(path: str) -> list[tuple[str, int, int, int]]:
    """Return (name, vma, file-offset, size) for every loadable section."""
    out = subprocess.run(["objdump", "-h", path], capture_output=True, text=True).stdout
    spans = []
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 7 and parts[0].isdigit():
            spans.append((
                parts[1].strip("*"),
                int(parts[3], 16),
                int(parts[5], 16),
                int(parts[2], 16),
            ))
    return spans


def main(path: str, needles: list[str]) -> int:
    data = open(path, "rb").read()
    spans = [s for s in sections(path) if s[0] != ".bss"]

    def to_vma(off: int) -> int:
        for _name, vma, base, size in spans:
            if base <= off < base + size:
                return vma + (off - base)
        return -1

    def to_off(vma: int) -> int:
        for _name, vma0, base, size in spans:
            if vma0 <= vma < vma0 + size:
                return base + (vma - vma0)
        return -1

    targets: dict[str, set[int]] = {}
    for needle in needles:
        blob = needle.encode("utf-8", "surrogateescape")
        pos = 0
        while True:
            idx = data.find(blob, pos)
            if idx < 0:
                break
            if idx == 0 or data[idx - 1] == 0:
                vma = to_vma(idx)
                if vma > 0:
                    targets.setdefault(needle, set()).add(vma)
            pos = idx + 1

    dis = subprocess.run(
        ["objdump", "-d", "-j", ".text", "-m", "arm", "-M", "force-thumb", path],
        capture_output=True, text=True
    ).stdout

    wanted = {a for vmas in targets.values() for a in vmas}
    pending: dict[str, int] = {}
    hits: list[tuple[int, str, int]] = []
    for line in dis.splitlines():
        m = re.search(r"^\s*([0-9a-f]+):", line)
        addr = int(m.group(1), 16) if m else -1
        w = MOVW.search(line)
        if w:
            pending[w.group(1)] = int(w.group(2), 0)
            continue
        t = MOVT.search(line)
        if t and t.group(1) in pending:
            full = pending.pop(t.group(1)) | (int(t.group(2), 0) << 16)
            if full in wanted:
                hits.append((addr, line.strip(), full))
            continue
        l = LDR.search(line)
        if l:
            slot = ((addr + 8) & ~3) + int(l.group(2), 0)
            off = to_off(slot)
            if off >= 0:
                val = int.from_bytes(data[off:off + 4], "little")
                if val in wanted:
                    hits.append((addr, line.strip(), val))

    by_addr = {a: n for n, vmas in targets.items() for a in vmas}
    print("== string addresses ==")
    for needle in needles:
        vmas = sorted(targets.get(needle, ()))
        print(f"  {needle!r}: {[hex(v) for v in vmas][:12]}{'' if len(vmas) <= 12 else ' …'}")
    print("== references ==")
    for addr, line, vma in hits:
        print(f"  {addr:#07x}  {line}  -> {by_addr.get(vma, hex(vma))!r}")
    if not hits:
        print("  (none)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1], sys.argv[2:]))
