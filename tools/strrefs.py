#!/usr/bin/env python3
"""Annotate a Thumb disassembly with `.rodata` string references.

ARM Thumb code builds string addresses with a `movw rN,#lo` / `movt rN,#hi` pair.
This script disassembles `.text` with `objdump`, resolves those pairs against the
ELF section table and prints the listing with the referenced string appended as a
comment, plus a summary of every referenced string on stderr.

Read-only: it never runs or modifies the analysed file.

Usage:
    strrefs.py <elf-file>

Requires: binutils `objdump` with ARM support, pyelftools.
"""
import re
import subprocess
import sys

MOVW = re.compile(r"movw\s+(r[0-9]+|ip|sl|fp),\s+#(0x[0-9a-f]+|\d+)")
MOVT = re.compile(r"movt\s+(r[0-9]+|ip|sl|fp),\s+#(0x[0-9a-f]+|\d+)")


def strings_at(data: bytes, off: int, limit: int = 96) -> str | None:
    end = data.find(b"\0", off, off + limit)
    if end < 0:
        return None
    raw = data[off:end]
    if len(raw) < 2 or any(b < 0x20 or b > 0x7E for b in raw):
        return None
    return raw.decode("ascii")


def vma_map(path: str) -> list[tuple[int, int, int]]:
    from elftools.elf.elffile import ELFFile

    spans = []
    with open(path, "rb") as fh:
        elf = ELFFile(fh)
        for sec in elf.iter_sections():
            if sec["sh_size"] and sec["sh_addr"] and sec.name != ".bss":
                spans.append((sec["sh_addr"], sec["sh_offset"], sec["sh_size"]))
    return spans


def main(path: str) -> int:
    data = open(path, "rb").read()
    spans = vma_map(path)
    dis = subprocess.run(
        ["objdump", "-d", "-j", ".text", "-m", "arm", "-M", "force-thumb", path],
        capture_output=True, text=True, check=True
    ).stdout

    def translate(addr: int) -> int:
        for vma, off, size in spans:
            if vma <= addr < vma + size:
                return off + (addr - vma)
        return -1

    pending: dict[str, int] = {}
    hits: dict[int, str] = {}
    for line in dis.splitlines():
        m = MOVW.search(line)
        if m:
            pending[m.group(1)] = int(m.group(2), 0)
        else:
            m = MOVT.search(line)
            if m and m.group(1) in pending:
                addr = pending.pop(m.group(1)) | (int(m.group(2), 0) << 16)
                file_off = translate(addr)
                s = None if file_off < 0 else strings_at(data, file_off)
                if s:
                    hits[addr] = s
                    line = f'{line}   ; "{s}"'
        print(line)

    print("\n; --- referenced strings ---", file=sys.stderr)
    for addr in sorted(hits):
        print(f'; {addr:#07x} "{hits[addr]}"', file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
