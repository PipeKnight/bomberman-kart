"""Bounded headless run without a player card: captures, hashes and an honest verdict."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("name", help="fresh output directory under local/runs")
    p.add_argument("--work", type=Path, default=ROOT / "local")
    p.add_argument("--frames", type=int, default=600)
    p.add_argument("--every", type=int, default=60)
    p.add_argument("--press", action="append", default=[], metavar="FRAME:BUTTON[+BUTTON][:FRAMES]")
    p.add_argument("--route", type=Path, help="file with one --press value per line")
    p.add_argument("--save", metavar="FRAME", help="write state.bin at this frame")
    p.add_argument("--resume", type=Path)
    p.add_argument("--card", type=Path)
    p.add_argument("--set", action="append", default=[], metavar="PS2_NAME=VALUE")
    p.add_argument("--reference", type=Path, help="SHA-256 list every capture must match")
    p.add_argument("--timeout", type=int, default=3600)
    p.add_argument("rest", nargs="*", help="extra runner options after --")
    args = p.parse_args()
    work = args.work.resolve()
    game = work / "game"
    info = json.loads((game / "disc.json").read_text())
    out = work / "runs" / args.name
    out.mkdir(parents=True)
    presses = list(args.press)
    if args.route:
        presses += [line.split("#")[0].strip() for line in args.route.read_text().splitlines()
                    if line.split("#")[0].strip()]
    command = [work / "build/ps2run", game / info["program"], "--disc", info["image"], info["video"],
               "--game-dir", out, "--quick-dir", out, "--no-record", "--misses", out / "misses.txt",
               "--frames", args.frames, "--frames-dir", out, "--frame-every", args.every]
    for press in presses:
        command += ["--press", press]
    if args.save:
        command += ["--save-state", f"{args.save}:{out / 'state.bin'}"]
    if args.resume:
        command += ["--load-state", args.resume.resolve()]
    if args.card:
        command += ["--memcard", args.card.resolve()]
    command += args.rest
    env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
    env.update(PS2_GS="cpu", PS2_VU_INTERPRET="1", PS2_EE_LIVE="0", SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    env.update(item.split("=", 1) for item in args.set)
    with (out / "boot.log").open("wb") as log:
        try:
            code = subprocess.run([str(c) for c in command], env=env, stdout=log, stderr=subprocess.STDOUT,
                                  timeout=args.timeout).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    text = (out / "boot.log").read_bytes()
    stop = re.search(rb"\[ee\] stopped after (\d+) frames, (\d+) cycles: ([^\r\n]+)", text)
    hashes, shown = [], []
    for path in sorted(out.glob("frame_*.ppm")):
        data = path.read_bytes()
        header = re.match(rb"P6\n(\d+) (\d+)\n255\n", data)
        pixels = data[header.end():]
        if pixels != pixels[:3] * (len(pixels) // 3):
            shown.append(path.stem)
        hashes.append(f"{hashlib.sha256(data).hexdigest()}  {path.name}\n")
    (out / "SHA256SUMS").write_text("".join(hashes))
    print("exit", code, "|", stop[0].decode() if stop else "NO STOP LINE")
    print(len(hashes), "captures,", len(shown), "with a picture;", len(set(h[:64] for h in hashes)), "distinct;",
          "first picture:", shown[0] if shown else "none")
    misses = out / "misses.txt"
    print("dispatch misses:", len(misses.read_text().splitlines()) if misses.exists() else 0)
    if args.reference:
        same = args.reference.read_text().splitlines() == [h.rstrip() for h in hashes]
        print("reference:", "match" if same else "DIFFERENT")
    if not stop or stop[3] != b"frame limit reached" or misses.exists():
        raise SystemExit(1)


if __name__ == "__main__":
    main()
