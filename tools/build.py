"""Translate the boot program and build the runner. Everything private stays under local/."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import backend

ROOT = Path(__file__).resolve().parents[1]
# Never without -ffp-contract=off: fused operations round differently from the console. The runner compiles vector programs with
# the instructions it was built for itself (runtime/src/live_build.cpp). As in the Enthusia project (f924e7e).
FLAGS = {"sse2": "-ffp-contract=off", "avx2": "-mavx2 -ffp-contract=off"}


def run(*command):
    subprocess.run([str(c) for c in command], check=True)


def sync(source, target):
    """Make target equal to source, rewriting only files whose contents differ, so Ninja rebuilds exactly those."""
    wanted = {f.relative_to(source) for f in source.rglob("*") if f.is_file()}
    for name in wanted:
        old = target / name
        if not old.is_file() or old.read_bytes() != (source / name).read_bytes():
            old.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(source / name, old)  # new modification time
    for old in [f for f in target.rglob("*") if f.is_file()]:
        if old.relative_to(target) not in wanted:
            old.unlink()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--work", type=Path, default=ROOT / "local")
    p.add_argument("--downloads", type=Path, default=ROOT / "local/downloads")
    p.add_argument("--jobs", type=int, default=6)
    p.add_argument("--tools-only", action="store_true", help="translator only; no disc required")
    p.add_argument("--entries", type=Path, help="extra entry points, one hexadecimal address per line")
    p.add_argument("--cpu", choices=FLAGS, default="sse2",
                   help="instructions the runner may use; avx2 builds the code translated for the default runner in build-avx2")
    args = p.parse_args()
    work, game = args.work.resolve(), args.work.resolve() / "game"
    prepared = work / ("src-" + backend.revision()[:12])
    backend.prepare(prepared, args.downloads.resolve())
    src = work / "src"
    sync(prepared, src)
    generated = work / "generated"
    build = work / ("build" if args.cpu == "sse2" else f"build-{args.cpu}")
    compiler = os.environ.get("CXX", "clang++")
    configure = ["cmake", "-S", src, "-B", build, "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release",
                 f"-DCMAKE_CXX_COMPILER={compiler}", f"-DCMAKE_CXX_FLAGS={FLAGS[args.cpu]}"]
    make = ["cmake", "--build", build, "-j", args.jobs, "--target"]
    cache = build / "CMakeCache.txt"
    if cache.exists() and f"CMAKE_HOME_DIRECTORY:INTERNAL={src}\n" not in cache.read_text():
        shutil.rmtree(build)  # configured for another source directory
    if args.cpu != "sse2":
        if not any(generated.glob("unit_*.cpp")):
            raise SystemExit("Build the default runner first; it translates the game")
        run(*configure, f"-DPS2_GENERATED={generated}")
        run(*make, "ps2run")
        print("runner sha256", hashlib.sha256((build / "ps2run").read_bytes()).hexdigest())
        return
    if not (build / "build.ninja").exists():
        run(*configure, "-DPS2_GENERATED=")
    run(*make, "eerecomp")
    if args.tools_only:
        return
    info = json.loads((game / "disc.json").read_text())
    elf = game / info["program"]
    stage = work / "generated.new"
    shutil.rmtree(stage, ignore_errors=True)
    command = [build / "eerecomp", elf, "--out", stage]
    if args.entries:
        command += ["--entries", args.entries]
    report = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (work / "translate.log").write_text(report.stdout)
    print(report.stdout[-1500:])
    report.check_returncode()
    if not re.search(r"rejected seeds 0\b", report.stdout):
        print("WARNING: rejected seeds; see translate.log")
    stops = sum(len(re.findall(rb"\bstop\(", u.read_bytes())) for u in stage.glob("unit_*.cpp"))
    print(f"{len(list(stage.glob('unit_*.cpp')))} units, {stops} unsupported-instruction stops")
    generated.mkdir(exist_ok=True)
    names = {f.name for f in stage.iterdir()}
    for old in list(generated.iterdir()):
        if old.name not in names:
            old.unlink()
    for item in stage.iterdir():  # keep unchanged objects reusable
        target = generated / item.name
        if not target.is_file() or target.read_bytes() != item.read_bytes():
            item.replace(target)
    shutil.rmtree(stage)
    run(*configure, f"-DPS2_GENERATED={generated}")
    run(*make, "ps2run")
    print("runner sha256", hashlib.sha256((build / "ps2run").read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
