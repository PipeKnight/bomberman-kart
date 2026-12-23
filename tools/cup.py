"""Drive a cup: run each race with a few driver settings from the same state and carry the best finish forward.

Like a player using Retry. Nothing is written to guest memory. Leaves NAME-rN-V runs and a summary in local/runs."""
import argparse
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = (("150", ""), ("450", ""), ("90", ""), ("150", "l1"), ("90", "l1"), ("220", "l1"))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("name")
    p.add_argument("state", type=Path)
    p.add_argument("--first", type=int, default=1, help="number of the race the state leads into")
    p.add_argument("--races", type=int, default=1)
    p.add_argument("--start", type=int, required=True, help="frame number of the state")
    p.add_argument("--length", type=int, default=14200, help="frames per race including results and loading")
    p.add_argument("--tries", type=int, default=3)
    p.add_argument("--skip", type=int, default=0, help="settings already tried")
    p.add_argument("--good", type=int, default=5, help="points that end the search early")
    args = p.parse_args()
    state, start = args.state, args.start
    for race in range(args.first, args.first + args.races):
        best = None
        for number, (grip, item) in list(enumerate(SETTINGS))[args.skip:args.skip + args.tries]:
            run, end = f"{args.name}-r{race}-{number}", start + args.length
            subprocess.run([sys.executable, "-B", ROOT / "tools/probe.py", run, "--gs", "vulkan", "--pilot",
                            f"--pilot-arg=--grip={grip}", f"--pilot-arg=--item={item}", "--resume", state, "--frames",
                            str(end), "--every", "250", "--save", str(end - 10), "--timeout", "480", *(["--pilot-arg=--between"] if race > 1 else [])],
                           stdout=subprocess.DEVNULL)
            folder = ROOT / "local/runs" / run
            cups = re.findall(r"^\d+ cup \d+ races \d+ current (\d+) points \((\d+),.*", (folder / "pilot.txt").read_text(), re.M)
            before, after = int(cups[0][1]), max(int(c[1]) for c in cups)
            print(f"race {race} grip {grip} item {item or 'none'}: +{after - before} points, race counter {cups[-1][0]}", flush=True)
            if best is None or after - before > best[0]:
                best = after - before, folder / "state.bin", end - 10
            if best[0] >= args.good:
                break
        if not best[0]:
            raise SystemExit("No points in any try")
        state, start = best[1:]
        print("continue from", state.parent.name, "frame", start, flush=True)


if __name__ == "__main__":
    main()
