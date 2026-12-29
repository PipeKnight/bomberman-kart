"""Time two races from saved states, 1x and 2x, on two and on four processor cores: the start of a Grand Prix race with all 12 karts,
and four players on a split screen.

Meaningful only while nothing else uses the machine; the coordinator runs it. The input is recorded, so no driver process takes part:
the first scene gets it as --press and --axis, the second through four virtual controllers. Every measured run comes after an
unmeasured one at the same scale, and the script fails if a measured run compiled or interpreted a vector program. Drawing is
uncapped. Without --tiny-window it goes to SDL's dummy video driver; the program then copies every picture back from the graphics card, which a
player's PC does not do, and the figures come out too low, most of all at 2x and more. With --tiny-window the card shows the pictures itself, in a
window of 64x48 on a virtual screen (needs Xvfb and xdotool). Neither covers presenting to a real screen. Method: perf.py of
the The Fast and the Furious project.
"""
import argparse
import contextlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the portable Python does not add it
import rates

ROOT = Path(__file__).resolve().parents[1]
# scene: saved state in the work folder, its frame, recorded input
SCENES = {"race": ("runs/race1/state.bin", 5190, "grand-prix-race.inputs"),
          "four": ("runs/four-players/state.bin", 5990, "four-player-race.inputs")}
BUDGET = 20.0       # ms per frame at 50 Hz
PAUSE = 1000.0      # a longer frame means that the server's queue paused the job: the run does not count
BUTTONS = {3: "start", 4: "up", 5: "right", 6: "down", 7: "left", 8: "l2", 9: "r2", 10: "l1", 11: "r1", 12: "triangle",
           13: "circle", 14: "cross", 15: "square"}


def usable(any_core):
    """The cores this script may use now: on an Intel processor with two kinds of cores only the slow ones, unless any_core."""
    allowed, slow = sorted(os.sched_getaffinity(0)), Path("/sys/devices/cpu_atom/cpus")
    if any_core or not slow.is_file():
        return allowed
    ends = [list(map(int, part.split("-"))) for part in slow.read_text().strip().split(",")]
    return [core for core in allowed if any(e[0] <= core <= e[-1] for e in ends)]


def presses(path, end):
    """The recorded first pad as runner options."""
    rows = [tuple(map(int, line.split()[:3])) for line in path.read_text().splitlines()]
    rows = [r for r in rows if r[0] <= end]
    options, held = [], {}
    for (frame, buttons, stick), after in zip(rows, [r[0] for r in rows[1:]] + [end + 1]):
        options += ["--axis", f"{frame}:lx:{stick}:{after - frame}"]
        for bit, name in BUTTONS.items():
            if buttons >> bit & 1:
                held.setdefault(bit, frame)
            elif bit in held:
                options += ["--press", f"{held[bit]}:{name}:{frame - held.pop(bit)}"]
    for bit, frame in held.items():
        options += ["--press", f"{frame}:{BUTTONS[bit]}:{end + 1 - frame}"]
    return options


def controllers(path, first, end):
    """The recorded four pads as steps for virtual controllers (PS2_PAD_SCRIPT). Sticks are taken every fourth frame."""
    names = {12: "y", 13: "b", 14: "a", 15: "x", 10: "leftshoulder", 11: "rightshoulder"}
    rows = {int(r[0]): list(map(int, r[1:9])) for r in (line.split() for line in path.read_text().splitlines())}
    steps, now, held = [(first, f"plug {pad}") for pad in range(4)], [0, 128] * 4, {}
    for frame in range(first, end + 1):
        now = rows.get(frame, now)
        for pad in range(4):
            if frame % 4 == 0:
                steps.append((frame, f"axis {pad} leftx {max(-32768, min(32767, (now[2 * pad + 1] - 128) * 258))} 4"))
            for bit, name in names.items():
                if now[2 * pad] >> bit & 1 and frame < end:
                    held.setdefault((pad, name), frame)
                elif (pad, name) in held:
                    start = held.pop((pad, name))
                    steps.append((start, f"button {pad} {name} {frame - start}"))
    return "".join(f"{frame} {step}\n" for frame, step in sorted(steps, key=lambda s: s[0]))


def measure(rows, skip=5):
    """rows: frame, wall ms, CPU ms, waits for window and sound, shapes, interpreted vector programs. Loading takes the first few."""
    rows = rows[skip:]
    wall = sorted(float(r[1]) for r in rows)
    cpu = sorted(float(r[2]) for r in rows)
    at = lambda values, part: values[min(len(values) - 1, int(len(values) * part))]
    slowest, slow = wall[-max(1, len(wall) // 100):], wall[-max(1, len(wall) // 20):]
    return {"frames": len(wall), "average_fps": round(len(wall) * 1000 / sum(wall), 1),
            "one_percent_low_fps": round(len(slowest) * 1000 / sum(slowest), 1),
            "slowest_5_percent_fps": round(len(slow) * 1000 / sum(slow), 1),
            "median_ms": at(wall, .5), "p95_ms": at(wall, .95), "p99_ms": at(wall, .99), "worst_ms": wall[-1],
            "worst_frame": int(max(rows, key=lambda r: float(r[1]))[0]), "over_20_ms": sum(m > BUDGET for m in wall),
            "median_cpu_ms": at(cpu, .5), "average_cpu_ms": round(sum(cpu) / len(cpu), 2),
            "interpreted_vector_calls": sum(int(r[6]) for r in rows)}


def card(path):
    """The graphics card's own time per picture, from the renderer's profile: frame, number, kind, nanoseconds of each step. Every step runs
    by itself there, so the sum is rather too high than too low."""
    frames = {}
    for line in path.read_text().splitlines():
        frame, _, _, ns = line.split()[:4]
        frames[frame] = frames.get(frame, 0) + int(ns) / 1e6
    ms = sorted(frames.values())
    return {"pictures": len(ms), "average_ms": round(sum(ms) / len(ms), 2), "p95_ms": round(ms[int(len(ms) * .95)], 2), "worst_ms": round(ms[-1], 2)}


def shrink(process, env):
    """Make the program's window 64x48 as soon as it is there, because a virtual screen is slow to fill; returns the size it then has."""
    ask = lambda *words: subprocess.run(["xdotool", *words], env=env, capture_output=True, text=True, timeout=5).stdout
    while process.poll() is None:
        if window := ask("search", "--onlyvisible", "--pid", str(process.pid)).split():
            ask("windowsize", "--sync", window[-1], "64", "48")
            size = dict(line.split("=") for line in ask("getwindowgeometry", "--shell", window[-1]).split())
            return f"{size.get('WIDTH')}x{size.get('HEIGHT')}"
        time.sleep(.02)
    return "no window"


@contextlib.contextmanager
def virtual_screen(wanted):
    """A virtual screen of its own on a free display number, or nothing."""
    if not wanted:
        yield None
        return
    server = subprocess.Popen(["Xvfb", "-displayfd", "1", "-screen", "0", "640x480x24", "-nolisten", "tcp", "-noreset"],
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    try:
        number = server.stdout.readline().strip()
        if not number:
            raise RuntimeError("Xvfb did not start")
        yield ":" + number
    finally:
        server.terminate()
        server.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--work", type=Path, default=ROOT / "local")
    parser.add_argument("--scenes", nargs="+", choices=SCENES, default=list(SCENES))
    parser.add_argument("--build", default="build", help="folder of the runner in the work folder, such as build-avx2")
    parser.add_argument("--runner", type=Path)
    parser.add_argument("--frames", type=int, default=1000)
    parser.add_argument("--cores", type=int, nargs="+", default=[2, 4], help="how many of the allowed cores; 0: all")
    parser.add_argument("--any-core", action="store_true", help="also take the fast cores of a processor with two kinds; for dry runs")
    parser.add_argument("--scales", type=int, nargs="+", default=[1, 2])
    parser.add_argument("--runs", nargs="+", metavar="SCALE:CORES", help="these runs in this order, such as 4:2 4:8, instead of --scales and --cores")
    parser.add_argument("--tiny-window", action="store_true", help="let the card show the pictures in a 64x48 window on a virtual screen")
    parser.add_argument("--limit", type=float, default=1e9, metavar="SECONDS", help="start no further run after this time")
    parser.add_argument("--check-state", action="store_true", help="save a state at the end of the unmeasured runs")
    args = parser.parse_args()
    with virtual_screen(args.tiny_window) as display:
        time_races(args, display)


def time_races(args, display):
    began, method = time.monotonic(), "window 64x48, direct" if display else "no window, picture copied back"
    # 1x first: a run that is cut off then has the more important half
    runs = [tuple(map(int, r.split(":"))) for r in args.runs] if args.runs else [(s, c) for s in args.scales for c in args.cores]
    scales = list(dict.fromkeys(s for s, _ in runs))
    work = args.work.resolve()
    info = json.loads((work / "game/disc.json").read_text())
    states = {scene: (work / SCENES[scene][0]).resolve(strict=True) for scene in args.scenes}
    runner = (args.runner or work / args.build / "ps2run").resolve(strict=True)
    out, vu = (work / args.build.replace("build", kind, 1) for kind in ("perf", "perf-vu"))
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    vu.mkdir(exist_ok=True)
    allowed = lambda: usable(args.any_core)     # asked for each run: a server can move its jobs to other cores
    results = {"allowed_cores": allowed(), "load_before": os.getloadavg()}

    def run(scene, name, scale, count, prepare=False):
        cores = allowed()[:count] if count else allowed()
        if len(cores) < max(count, 1):
            raise RuntimeError(f"{max(count, 1)} slow cores wanted, {len(cores)} allowed; this script may run on {sorted(os.sched_getaffinity(0))}")
        folder = out / name
        folder.mkdir()
        first, inputs = SCENES[scene][1], ROOT / "tests" / SCENES[scene][2]
        end = first + args.frames
        env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
        env.update(PS2_EE_LIVE="0", PS2_NO_LOG_COPY="1", PS2_GPU_BACKEND="vulkan", PS2_VU_CXX=shutil.which("clang++-18") or "clang++",
                   PS2_VU_LIVE=str(vu), PS2_VU_LIVE_DRAIN="1", PS2_SCALE=str(scale), PS2_AUTO_SCALE="0", PS2_NO_LIMIT="1",
                   PS2_NO_SDL_PICTURE="1",  # without a screen SDL would draw every picture again on the processor
                   PS2_FRAME_LOG="frames.txt", SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
        if display:
            del env["PS2_NO_SDL_PICTURE"]
            env.update(SDL_VIDEODRIVER="x11", DISPLAY=display, PS2_WINDOW_SIZE="320x240")
        if scene == "four":
            (folder / "pads.txt").write_text(controllers(inputs, first, end))
            env.update(PS2_MULTITAP="1", PS2_PAD_SCRIPT=str(folder / "pads.txt"))
            pads = []
        else:
            pads = presses(inputs, end)
        command = [runner, work / "game" / info["program"], "--disc", info["image"], info["video"],
                   *rates.option(work / "game"), "--load-state", states[scene],
                   "--frames", str(end), "--window", "--game-dir", folder, "--quick-dir", folder, "--no-record",
                   "--misses", "misses.txt", *pads]
        if prepare:             # pictures to see that the scene is the right one
            env["PS2_GPU_PROFILE"] = f"{first + args.frames * 3 // 10},{first + args.frames // 2},{folder / 'card.txt'}"
            command += ["--frames-dir", folder, "--frame-at", str(first + args.frames // 2), "--frame-at", str(end - 5)]
        if prepare and args.check_state:
            command += ["--save-state", f"{end - 10}:{folder / 'state.bin'}"]
        with (folder / "run.log").open("wb") as log:
            process = subprocess.Popen([str(c) for c in command], cwd=folder, env=env, stdout=log, stderr=subprocess.STDOUT,
                                       preexec_fn=lambda: os.sched_setaffinity(0, cores))
            try:
                size = shrink(process, env) if display else ""
                while prepare and process.poll() is None and shutil.which("nvidia-smi"):    # the card's clock belongs to its own time
                    clock = subprocess.run(["nvidia-smi", "--query-gpu=clocks.gr", "--format=csv,noheader,nounits"], capture_output=True, text=True)
                    clocks.append(int(clock.stdout.split()[0]))
                    time.sleep(.3)
                process.wait(400)
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait()
        text = (folder / "run.log").read_text(errors="replace")
        misses = folder / "misses.txt"
        if process.returncode or display and (size != "64x48" or "presenting through WebGPU" not in text):
            raise RuntimeError(f"Exit code {process.returncode}, window {size or 'none'}: {folder / 'run.log'}")
        if f"stopped after {end} frames" not in text or "WebGPU unavailable" in text or misses.exists() and misses.stat().st_size:
            raise RuntimeError(f"Incomplete run or no GPU: {folder / 'run.log'}")
        return [line.split() for line in (folder / "frames.txt").read_text().splitlines()[1:]]

    print("method:", method, flush=True)
    results["method"], clocks = method, []
    known = lambda: {p.name for p in vu.iterdir()}
    for scene in args.scenes:
        for scale in scales:
            for attempt in range(1, 5):     # until every vector program of the scene is in the folder
                before = known()
                clocks.clear()
                rows = run(scene, f"{scene}-prepare-{scale}x-{attempt}", scale, 0, True)
                if known() == before and not sum(int(r[6]) for r in rows[5:]):
                    break
            else:
                raise RuntimeError("vector programs were still being compiled in the fourth unmeasured run")
            results[f"{scene}-card-{scale}x"] = card(out / f"{scene}-prepare-{scale}x-{attempt}" / "card.txt")
            if clocks:
                results[f"{scene}-card-{scale}x"]["clock_mhz"] = sorted(clocks)[len(clocks) // 2]
            print(f"{scene}-card-{scale}x", json.dumps(results[f"{scene}-card-{scale}x"]), flush=True)
    ready = known()
    for scale, count in runs:
        for scene in args.scenes:
            name = f"{scene}-{count or 'all'}-cores-{scale}x"
            if time.monotonic() - began > args.limit:
                print(f"{name}: left out, no time", flush=True)
                continue
            for attempt in range(3):
                shutil.rmtree(out / name, ignore_errors=True)
                before = allowed()
                rows = run(scene, name, scale, count)
                paused = max(float(r[1]) for r in rows[5:])
                if paused < PAUSE:
                    break
                print(f"{name}: paused for {paused / 1000:.0f} s, measuring again", flush=True)
            else:
                raise RuntimeError(f"{name}: paused three times")
            results[name] = {**measure(rows, 50 if display else 5), "cores": before[:count] if count else before}
            if allowed() != before:
                raise RuntimeError(f"{name}: the machine moved this script to other cores while measuring")
            print(name, json.dumps(results[name]), flush=True)
            if known() != ready or results[name]["interpreted_vector_calls"]:
                raise RuntimeError(f"{name}: a vector program was compiled or interpreted while measuring")
    results["load_after"] = os.getloadavg()
    results["vector_programs"] = len(ready)
    (out / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(f"load {results['load_before'][0]:.1f} before, {results['load_after'][0]:.1f} after; {len(ready)} files in {vu}; "
          f"per-frame figures: {out}/*/frames.txt")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f"perf: {error}")
