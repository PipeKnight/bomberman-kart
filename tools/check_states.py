"""Feed a runner saved states that it must accept or refuse. A refusal means: exit code 1, a [state] line with the reason, no crash.

    python3 -B tools/check_states.py --runner local/build/ps2run --state local/runs/X/state.bin [--older local/runs/Y/state.bin]

From one good state it makes files of a newer and of a too old version, cut-off ones and one that is no state at all. A state of
version 11 is made from one of version 12 by taking out the field that version 12 added (patches/spu2-reverb-state.patch).
"""
import argparse
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the portable Python does not add it
import rates

ROOT = Path(__file__).resolve().parents[1]
MAGIC = b"PS2STATE"


def tag(name):
    return name.encode().ljust(8, b"\0")


def version(data):
    return struct.unpack_from("<I", data, 8)[0]


def as_version(data, number):
    return data[:8] + struct.pack("<I", number) + data[12:]


def without_echo(data):
    """Version 12 to 11: the last 16 bytes of the sound chip's part, which ends where the next part's tag begins."""
    start = data.index(tag("spu2"), 0x2000000) + 8
    ends = [data.find(tag(name), start) for name in ("cdvd", "cdvdfsv", "iophw", "iopio", "iopkern", "iop", "ioplibs", "sif", "sio2", "end")]
    end = min(e for e in ends if e > 0)
    return as_version(data[:end - 16] + data[end:], 11)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--runner", type=Path, required=True)
    p.add_argument("--state", type=Path, required=True, help="a state of the runner's own version, or of a newer one")
    p.add_argument("--reads", type=int, required=True, help="the newest version this runner reads")
    p.add_argument("--older", type=Path, help="a state of version 12, to load as it is and as version 11")
    p.add_argument("--work", type=Path, default=ROOT / "local")
    args = p.parse_args()
    work = args.work.resolve()
    info = json.loads((work / "game/disc.json").read_text())
    good = args.state.read_bytes()
    cases = [("own" if version(good) <= args.reads else "newer build's", good, version(good) <= args.reads),
             ("next version", as_version(good, args.reads + 1), False), ("version 3", as_version(good, 3), False),
             ("half the file", good[:len(good) // 2], False), ("last byte missing", good[:-1], False),
             ("header only", good[:12], False), ("empty", b"", False), ("other file", b"\x7fELF" + good[4:], False)]
    if args.older:
        old = args.older.read_bytes()
        if version(old) != 12:
            sys.exit("--older needs a state of version 12")
        cases += [("version 12", old, args.reads >= 12), ("version 11", without_echo(old), args.reads >= 11)]
    failed = 0
    env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
    env.update(PS2_EE_LIVE="0", PS2_GS="cpu", PS2_VU_INTERPRET="1", PS2_NO_LOG_COPY="1", PS2_TEST_DRAW_EVERY="100000",
               SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as folder:
        for name, data, accept in cases:
            path = Path(folder) / "test.state"
            path.write_bytes(data)
            command = [args.runner.resolve(), work / "game" / info["program"], "--disc", info["image"], info["video"],
                       *rates.option(work / "game"), "--game-dir", folder,
                       "--quick-dir", folder, "--no-record", "--load-state", path, "--frames", "1"]
            done = subprocess.run([str(c) for c in command], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300,
                                  cwd=folder)
            lines = [line for line in done.stdout.decode(errors="replace").splitlines() if line.startswith("[state]")]
            if accept:
                fine = done.returncode == 0 and any("loaded frame" in line for line in lines)
            else:
                fine = done.returncode == 1 and any("cannot load" in line for line in lines)
            failed += not fine
            print("ok  " if fine else "FAIL", f"{name}: exit {done.returncode}, {lines[0] if lines else 'no [state] line'}", flush=True)
    sys.exit(bool(failed))


if __name__ == "__main__":
    main()
