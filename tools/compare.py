"""Compare the captures two runs have in common: size of the differences, not just equality."""
import argparse
from pathlib import Path
import re


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("first", type=Path)
    p.add_argument("second", type=Path)
    args = p.parse_args()
    for a in sorted(args.first.glob("frame_*.ppm")):
        b = args.second / a.name
        if not b.exists():
            continue
        x, y = (re.sub(rb"^P6\n\d+ \d+\n255\n", b"", f.read_bytes(), count=1) for f in (a, b))
        if len(x) != len(y):
            print(a.name, "different size")
            continue
        d = [abs(m - n) for m, n in zip(x, y)]
        print(f"{a.name} equal {100 * d.count(0) / len(d):.2f}% mean {sum(d) / len(d):.3f} max {max(d)} "
              f"over 8: {100 * sum(v > 8 for v in d) / len(d):.3f}%")


if __name__ == "__main__":
    main()
