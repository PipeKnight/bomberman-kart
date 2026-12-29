"""Bounded headless run without a player card: captures, hashes and an honest verdict."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the portable Python does not add it
import rates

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
    p.add_argument("--runner", type=Path, help="default: build/ps2run")
    p.add_argument("--gs", choices=("cpu", "vulkan"), default="cpu")
    p.add_argument("--vu", choices=("interpret", "compile"), help="default: compile with vulkan, else interpret")
    p.add_argument("--sound", action="store_true", help="save the sound chip output as chip.wav")
    p.add_argument("--pilot", action="store_true", help="let tools/pilot.py drive")
    p.add_argument("--driver", default="pilot", choices=("pilot", "classic"), help="which driver --pilot starts")
    p.add_argument("--pilot-arg", action="append", default=[], help="option for tools/pilot.py, as --name=value")
    p.add_argument("rest", nargs="*", help="extra runner options after --")
    p.add_argument("--build", default="build", help="folder of the runner in the work folder, such as build-avx2")
    p.add_argument("--window", action="store_true", help="run the window's code on SDL's dummy screen, e.g. with PS2_PAD_SCRIPT")
    p.add_argument("--after-finish", type=int, default=0, metavar="FRAMES", help="with --pilot: end the run this long after its first finish")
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
    command = [args.runner.resolve() if args.runner else work / args.build / "ps2run", game / info["program"], "--disc", info["image"], info["video"],
               *rates.option(game), "--game-dir", out, "--quick-dir", out, "--no-record", "--misses", out / "misses.txt",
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
    if args.window:
        command += ["--window"]
    env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
    env.update(PS2_EE_LIVE="0", PS2_NO_LOG_COPY="1", SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    if args.gs == "cpu":
        env["PS2_GS"] = "cpu"
    else:
        env["PS2_GPU_BACKEND"] = "vulkan"
    if (args.vu or ("interpret" if args.gs == "cpu" else "compile")) == "interpret":
        env["PS2_VU_INTERPRET"] = "1"
    else:
        vu = work / args.build.replace("build", "vu", 1)     # vector programs per kind of runner
        vu.mkdir(exist_ok=True)
        env.update(PS2_VU_LIVE=str(vu), PS2_VU_LIVE_DRAIN="1", PS2_VU_LIVE_JOBS="2",
                   PS2_VU_CXX=shutil.which(os.environ.get("CXX", "clang++")))
    if args.sound:
        env["PS2_DUMP_AUDIO"] = str(out / "chip.wav")
    env.update(item.split("=", 1) for item in args.set)
    pilot = None
    if args.pilot:
        for name in ("commands", "replies"):
            os.mkfifo(out / name)
        env["PS2_DRIVE"] = f"{out / 'commands'},{out / 'replies'}"
        pilot = subprocess.Popen([sys.executable, "-B", ROOT / f"tools/{args.driver}.py", out, *args.pilot_arg])
    with (out / "boot.log").open("wb") as log:
        runner = subprocess.Popen([str(c) for c in command], env=env, stdout=log, stderr=subprocess.STDOUT)
        code, end, finish = None, time.monotonic() + args.timeout if args.timeout else None, None
        while code is None:
            try:
                code = runner.wait(1)
            except subprocess.TimeoutExpired:
                if args.after_finish and (out / "pilot.txt").exists():
                    finish = finish or re.search(r"(?m)^(\d+) finished$", (out / "pilot.txt").read_text())
                    last = max((int(f.stem[6:]) for f in out.glob("frame_*.ppm")), default=0)
                    if finish and last >= int(finish[1]) + args.after_finish:
                        code = "ended after the finish"
                if end and time.monotonic() > end:
                    code = "timeout"
                if code:
                    runner.kill()
                    runner.wait()
    if pilot:
        try:
            pilot.wait(10)
        except subprocess.TimeoutExpired:
            pilot.kill()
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
    if code == "ended after the finish":
        print("finish at frame", finish[1])
    elif not stop or stop[3] != b"frame limit reached":
        raise SystemExit(1)
    if misses.exists():
        raise SystemExit(1)


if __name__ == "__main__":
    main()
