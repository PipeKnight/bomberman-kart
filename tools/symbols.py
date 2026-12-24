"""List the functions named by the DWARF 1 .debug section left in the boot program.

--types also writes the global variables and structure members, to find game state by name."""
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
    raise ValueError("No debug section")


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
                size, = struct.unpack_from("<H", data, at)
                value, at = data[at + 2:at + 2 + size], at + 2 + size
            elif form == 4:
                value, at = None, at + 4 + struct.unpack_from("<I", data, at)[0]
            elif form == 8:
                stop = data.index(b"\0", at)
                value, at = data[at:stop].decode("latin-1"), stop + 1
            else:
                raise ValueError(f"Unknown form {form} at {pos:#x}")
            found[name & 0xFFF0] = value
        yield pos, tag, found
        pos = end


def types(data, output):
    """Location blocks: 03 ADDR = fixed address; 04 CONST 07 = member offset."""
    items = list(entries(data))
    names = {pos: at.get(0x30, "?") for pos, _, at in items}
    basic = {1: "char", 2: "schar", 3: "uchar", 4: "short", 5: "sshort", 6: "ushort", 7: "int", 8: "sint",
             9: "uint", 10: "long", 11: "slong", 12: "ulong", 13: "ptr", 14: "float", 15: "double", 20: "void"}

    def kind(at):
        if at.get(0x50) is not None:
            return basic.get(at[0x50], hex(at[0x50]))
        if at.get(0x70) is not None:
            return names.get(at[0x70], "?")
        for key, size in ((0x60, 2), (0x80, 4)):  # modified types: 01 pointer, 02 reference
            block = at.get(key)
            if block:
                last = int.from_bytes(block[-size:], "little")
                return "*" * block[:-size].count(1) + (basic.get(last, hex(last)) if size == 2 else names.get(last, "?"))
        return "?"

    unit, seen = "?", set()
    with output.open("w") as out:
        for pos, tag, at in items:
            where = at.get(0x20)
            if tag == 0x11:
                unit = at.get(0x30, "?").split("\\")[-1]
            elif tag in (0x07, 0x0C) and where and len(where) == 5 and where[0] == 3:
                row = f"VAR {int.from_bytes(where[1:], 'little'):08X} {at.get(0x30, '?')} {kind(at)} {unit}\n"
                if row not in seen:
                    seen.add(row)
                    out.write(row)
            elif tag == 0x13:
                out.write(f"STRUCT {at.get(0x30, '?')} size {at.get(0xB0) or 0:#x} {unit}\n")
            elif tag == 0x0D and where and len(where) >= 5:
                out.write(f"  +{int.from_bytes(where[1:5], 'little'):04X} {at.get(0x30, '?')} {kind(at)}\n")


def listed(data):
    unit, rows = "?", set()
    for _, tag, at in entries(data):
        if tag == 0x11:
            unit = at.get(0x30, "?")
        elif tag in FUNCTIONS and at.get(0x110):
            rows.add((at[0x110], at.get(0x120) or 0, at.get(0x30, "?"), FUNCTIONS[tag], unit))
    return rows


def functions(elf, output):
    """The start of every named function, as extra entry points for the translator."""
    output.write_text("".join(f"0x{a:08X}\n" for a in sorted({row[0] for row in listed(section(elf, b".debug"))})))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("elf", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--types", type=Path)
    args = p.parse_args()
    data = section(args.elf.read_bytes(), b".debug")
    if args.types:
        types(data, args.types)
    rows = listed(data)
    args.output.write_text("".join(f"{a:08X} {b:08X} {n} {k} {u}\n" for a, b, n, k, u in sorted(rows)))
    print(len(rows), "functions in", len({r[4] for r in rows}), "source files")


if __name__ == "__main__":
    main()
