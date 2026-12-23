"""Combine a run's captures into one small PNG contact sheet, using only the standard library."""
import argparse
from pathlib import Path
import re
import struct
import zlib


def thumbnail(path, step):
    data = path.read_bytes()
    header = re.match(rb"P6\n(\d+) (\d+)\n255\n", data)
    w, h, start = int(header[1]), int(header[2]), header.end()
    return [b"".join(data[start + 3 * (y * w + x):start + 3 * (y * w + x) + 3] for x in range(0, w - step + 1, step))
            for y in range(0, h - step + 1, step)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    p.add_argument("--columns", type=int, default=5)
    p.add_argument("--step", type=int, default=3, help="keep one pixel in STEP")
    p.add_argument("--from", dest="first", type=int, default=0)
    p.add_argument("--to", type=int, default=10**9)
    args = p.parse_args()
    paths = [f for f in sorted(args.run.glob("frame_*.ppm")) if args.first <= int(f.stem[6:]) <= args.to]
    if not paths:
        raise SystemExit("No captures in range")
    pictures = [thumbnail(f, args.step) for f in paths]
    width = max(len(row) // 3 for t in pictures for row in t) + 4
    height = max(map(len, pictures)) + 4
    lines = []
    for start in range(0, len(pictures), args.columns):
        group = pictures[start:start + args.columns]
        for y in range(height):
            line = b"".join((t[y] if y < len(t) else b"").ljust(width * 3, b"\x60") for t in group)
            lines.append(b"\0" + line.ljust(width * args.columns * 3, b"\x60"))
    chunk = lambda kind, body: (struct.pack(">I", len(body)) + kind + body
                                + struct.pack(">I", zlib.crc32(kind + body)))
    size = struct.pack(">IIBBBBB", width * args.columns, len(lines), 8, 2, 0, 0, 0)
    out = args.run / "sheet.png"
    out.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", size) + chunk(b"IDAT", zlib.compress(b"".join(lines)))
                    + chunk(b"IEND", b""))
    print(out, "|", " ".join(str(int(f.stem[6:])) for f in paths))


if __name__ == "__main__":
    main()
