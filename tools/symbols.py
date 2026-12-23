"""List the functions named by the DWARF 1 .debug section left in the boot program."""
import argparse
from pathlib import Path
import struct

FUNCTIONS = {0x06: "global", 0x14: "static"}


def section(elf, wanted):
    table, = struct.unpack_from("<I", elf, 32)
    size, count, names = struct.unpack_from("<HHH", elf, 46)
    headers = [struct.unpack_from("<10I", elf, table + i * size) for i in range(count)]
    for h in headers:
        start = headers[names][4] + h[0]
        if elf[start:elf.index(b"\0", start)] == wanted:
            return elf[h[4]:h[4] + h[5]]
    raise SystemExit("No debug section")


def entries(data):
    pos = 0
    while pos + 4 <= len(data):
        length, = struct.unpack_from("<I", data, pos)
        if length < 8:
            pos += max(length, 4)
            continue
        end, at = pos + length, pos + 6
        tag, = struct.unpack_from("<H", data, pos + 4)
        found = {}
        while at + 2 <= end:
            name, = struct.unpack_from("<H", data, at)
            form, at = name & 15, at + 2
            if form in (1, 2, 6):
                value, at = struct.unpack_from("<I", data, at)[0], at + 4
            elif form == 5:
                value, at = struct.unpack_from("<H", data, at)[0], at + 2
            elif form == 7:
                value, at = None, at + 8
            elif form == 3:
                value, at = None, at + 2 + struct.unpack_from("<H", data, at)[0]
            elif form == 4:
                value, at = None, at + 4 + struct.unpack_from("<I", data, at)[0]
            elif form == 8:
                stop = data.index(b"\0", at)
                value, at = data[at:stop].decode("latin-1"), stop + 1
            else:
                raise SystemExit(f"Unknown form {form} at {pos:#x}")
            found[name & 0xFFF0] = value
        yield tag, found
        pos = end


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("elf", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    unit, rows = "?", set()
    for tag, at in entries(section(args.elf.read_bytes(), b".debug")):
        if tag == 0x11:
            unit = at.get(0x30, "?")
        elif tag in FUNCTIONS and at.get(0x110):
            rows.add((at[0x110], at.get(0x120) or 0, at.get(0x30, "?"), FUNCTIONS[tag], unit))
    args.output.write_text("".join(f"{a:08X} {b:08X} {n} {k} {u}\n" for a, b, n, k, u in sorted(rows)))
    print(len(rows), "functions in", len({r[4] for r in rows}), "source files")


if __name__ == "__main__":
    main()
