"""Build Bomberman Kart from the player's own disc image and play it: window, controllers, memory card.

The first start (or --prepare) translates and compiles the game, then plays the start of a race unseen so that every vector program is
compiled before the player needs it. Later starts verify the files and go straight to the game."""
import argparse
from contextlib import contextmanager, suppress
import hashlib
import json
import os
import platform
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))  # an isolated Python does not add it
import backend
from build import EXE, ROOT
import disc as discs
import linux_tools
import rates
import symbols
import tidy
import together
import vectors
import wide

TITLE = "Bomberman Kart"
DATA = "BOMBERMAN_KART_DATA"
CARD = "BombermanKart.ps2"
PAD_LIST = ROOT / "third_party/gamecontrollerdb/gamecontrollerdb.txt"  # button layouts of controllers that SDL does not know
LIB = ".dll" if os.name == "nt" else ".dylib" if sys.platform == "darwin" else ".so"
# From power-on without a card into the first Grand Prix race. By frame 6500 it has used all 81 vector programs that the kart and
# classic modes needed in my tests; up to frame 10600 it needs no others.
ROUTES = {"prepare": 7000}
QUIET = 5  # seconds without news before the setup says how far a long step is
PREPARING = 30 * 60  # seconds without a new picture, program or log line before the setup goes on without the rest of the vector programs
# Trigger travel in the racing layout. plPadInterrupt makes steps of 8 out of the pressures 8 to 135: 0 to 15 for the accelerator, which
# moves the kart from step 8 on, but only the lowest two bits of the step for the brake. Its strength therefore starts again at 40.
PEDALS = "72-128,16-39"
RUNNER = "build/ps2run" + EXE
TOOLS = "BOMBERMAN_KART_TOOLS"  # "tidied": the Windows program found that tidy.py has taken tools away
NEED_TOOLS = 8  # exit code for it: bring them back, then start me again
PLAYING = "playing"  # lies beside setup.lock while the game is played
ALREADY = "The game is already running. Close it before you start it again."


class WrongDisc(ValueError):
    pass


class Running(RuntimeError):
    pass


class ToolsGone(Exception):
    pass


def progress(part, text):
    """RecompLauncher shows these lines during its setup step."""
    print(f"progress {part:.2f} {text}", flush=True)


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as file:
        while block := file.read(1 << 20):
            value.update(block)
    return value.hexdigest()


def taken(handle):
    try:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return False
    return True


@contextmanager
def locked(folder):
    """One setup at a time; a second start waits for it. The game that is played afterwards keeps the lock, because the next setup removes old
    builds. A second start would wait for its end with nothing on the screen, so it is refused."""
    folder.mkdir(parents=True, exist_ok=True)
    playing, end, said = folder / PLAYING, time.monotonic() + 1800, False
    with (folder / "setup.lock").open("a+b") as handle:
        while not taken(handle):
            if playing.exists():
                raise Running(ALREADY)
            if time.monotonic() > end:
                raise RuntimeError("Another setup is still running")
            if not said:
                said = True
                progress(0, "Another setup is still running; waiting for it")
            time.sleep(0.5)
        playing.unlink(missing_ok=True)  # left by a start that was ended by force
        try:
            yield
        finally:
            playing.unlink(missing_ok=True)


def card_in_use(card):
    """Whether a game still runs whose start program is gone. It holds a lock beside its memory card, and a second game would get no card and could
    not save. After my TOCA ports (8f30352)."""
    try:
        with open(f"{card}.lock", "r+b") as file:  # one that a crash left behind can be opened and locked
            return os.name != "nt" and not taken(file)
    except FileNotFoundError:
        return False
    except PermissionError:
        return os.name == "nt"


class Log:
    """What the setup prints also goes to a file: a launcher may show only that it failed."""
    def __init__(self, path):
        self.path, self.screen = path, sys.stdout

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.file = self.path.open("w", encoding="utf-8", errors="replace")
        self.file.write(f"{TITLE} {version()}, setup, {time.strftime('%Y-%m-%d %H:%M:%S')}\n{system()}\n")
        sys.stdout = self
        return self

    def write(self, text):
        self.file.write(text)
        self.file.flush()
        return self.screen.write(text)

    def flush(self):
        self.screen.flush()

    def __exit__(self, kind, error, trace):
        sys.stdout = self.screen
        if isinstance(error, ToolsGone):
            self.file.close()
            self.path.unlink()  # nothing failed; the setup begins once more
            return
        if error:
            self.file.write(f"Error: {error}\n")
        self.file.close()
        if error:
            print(f"Setup log: {self.path}", flush=True)


def version():
    file = ROOT / "VERSION"
    return file.read_text().strip() if file.is_file() else "source"


def system():
    """The system, processor count and memory, for the setup log. Nothing that names the player."""
    try:
        name = re.search(r'^PRETTY_NAME="?([^"\n]*)', Path("/etc/os-release").read_text(), re.M)[1]
    except (OSError, TypeError):
        name = platform.platform()
    free = available_memory()
    return f"{name}, {platform.machine()}, {os.cpu_count()} processors" + (f", {free >> 20} MB of memory free" if free else "")


def available_memory():
    try:
        return int(re.search(r"^MemAvailable:\s*(\d+) kB", Path("/proc/meminfo").read_text(), re.M)[1]) << 10
    except (OSError, TypeError):
        return None


def compile_jobs():
    """Six at most. The largest compiler process seen took 350 MB, so each gets 512 MB of the free memory."""
    free = available_memory()
    return max(1, min(6, os.cpu_count() or 1, free // (512 << 20) if free else 6))


def installed(slot):
    try:
        receipt = json.loads((slot / "ready.json").read_text())
        return RUNNER in receipt and all(digest(slot / name) == value for name, value in receipt.items())
    except (OSError, ValueError, AttributeError):
        return False


def environment(slot, compiler, api="auto"):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PS2_")}
    env.update(PS2_EE_LIVE="0", PS2_VU_LIVE=str(slot / "vu"), PS2_VU_LIVE_DRAIN="1", PS2_VU_CXX=str(compiler),
               PS2_WHEEL_FFB="off", PS2_WINDOW_TITLE=TITLE, PS2_NO_LOG_COPY="1")
    if api == "software":
        env["PS2_GS"] = "cpu"
    elif api != "auto":
        env["PS2_GPU_BACKEND"] = api
    return env


def watch(command, env, stream, look, timeout=3600):
    """together.run() that calls look() once a second while the program runs. However long that takes, it is given up only after this many seconds in
    which the log did not grow and look() returned the same: a slow computer gets there as well."""
    with together.started(command, env=env, stdout=stream, stderr=subprocess.STDOUT) as part:
        seen, since = None, time.monotonic()
        while True:
            try:
                status = part.wait(1)
                break
            except subprocess.TimeoutExpired:
                pass
            now = look(), os.fstat(stream.fileno()).st_size
            if now != seen:
                seen, since = now, time.monotonic()
            elif time.monotonic() - since > timeout:
                raise subprocess.TimeoutExpired(command[0], timeout)
    if status:
        raise subprocess.CalledProcessError(status, command[0])


def programs_made(vu, text, known):
    """Vector programs finished so far: those of the finished libraries, which the log names, and those in the files compiled for the next one.
    known keeps what was counted: each file is opened once only, because Windows cannot delete a file that somebody reads."""
    made = sum(int(n) for n in re.findall(r"\] (\d+) new vector programs compiled in ", text))
    for file in vu.glob("work-*/src/vu1_*.o"):
        try:
            if file not in known:
                known[file] = len(re.findall(r"^void \w+\(Vu0Regs &r, std::uint8_t \*mem\) \{$", file.with_suffix(".cpp").read_text(errors="replace"), re.M))
            made += known[file]
        except OSError:  # the library is finished and its folder just goes away
            pass
    return made


def picture_reached(folder):
    """How far an unseen race is: the number of the last picture that the game wrote. The ones before it are deleted."""
    done = sorted((int(re.sub(r"\D", "", file.stem)), file) for file in folder.glob("*.ppm"))
    for _, file in done[:-1]:  # the last one can still be open
        with suppress(OSError):
            file.unlink()
    return done[-1][0] if done else 0


def warm(slot, command, compiler, program=b""):
    """Compile the vector programs: those of the boot program, and whatever else the unseen race starts. The software renderer draws only now and
    then, so no graphics card is needed."""
    (slot / "vu").mkdir(exist_ok=True)
    env = environment(slot, compiler, "software")
    env.update(PS2_TEST_DRAW_EVERY="1000", PS2_VU_LIVE_PRIORITY="normal", PS2_VU_LIVE_JOBS="2")
    programs = shown = reached = 0
    known, news = {}, time.monotonic()
    for part, name, frames in ((0.75, "prepare", ROUTES["prepare"]), (0.98, "reload", 1)):
        progress(part, "Checking the vector programs" if name == "reload" else "Preparing the vector programs")
        presses = []
        if name in ROUTES:
            for line in (ROOT / f"tests/{name}-pal.route").read_text().splitlines():
                if line.split("#")[0].strip():
                    presses += ["--press", line.split("#")[0].strip()]
        with tempfile.TemporaryDirectory(dir=slot) as temp:
            log = slot / f"warm-{name}.log"
            todo = Path(temp) / "programs"
            todo.mkdir()
            for file, image in vectors.images(program) if name in ROUTES else ():
                (todo / file).write_bytes(image)

            def look():  # minutes pass here on a slow computer; without a sign of life they look like a hang
                nonlocal shown, reached, news
                if "building failed" in log.read_text(errors="replace"):  # the runner compiles nothing more, and without programs the race would take an hour
                    raise RuntimeError(f"A vector program could not be compiled; see {log}")
                if name not in ROUTES or time.monotonic() - news < QUIET:
                    return shown, reached
                made = max(shown, programs_made(slot / "vu", log.read_text(errors="replace"), known))  # a library is uncounted for a moment
                picture = max(reached, picture_reached(Path(temp)))
                if (made, picture) != (shown, reached):  # how many programs there will be is not known before: some starts are the same program
                    shown, reached, news = made, picture, time.monotonic()
                    progress(part + 0.22 * picture / frames, f"Playing the start of a race unseen, picture {picture} of {frames}, {made} vector programs ready")
                return shown, reached
            with log.open("wb") as stream:
                watch([*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt",
                       "--frames", str(frames), *(["--frames-dir", temp, "--frame-every", "100"] if name in ROUTES else []), *presses],
                      dict(env, PS2_VU_PREPARE=str(todo)) if name in ROUTES else env, stream, look, PREPARING)
            missed = (Path(temp) / "misses.txt").exists()
        text = log.read_text(errors="replace")
        if missed or f"stopped after {frames} frames" not in text or "frame limit reached" not in text:
            raise RuntimeError(f"The game stopped early while preparing; see {log}")
        if "did not finish compiling" in text or "building failed" in text:
            raise RuntimeError(f"A vector program could not be compiled; see {log}")
        programs += sum(int(n) for n in re.findall(r"\] (\d+) new vector programs compiled in ", text))
    loaded = re.search(r"\] loaded (\d+) compiled vector programs from ", text)
    if not programs or not loaded or int(loaded[1]) != programs:
        raise RuntimeError(f"{programs} vector programs were compiled, but the next start loaded {loaded[1] if loaded else 'none'}")
    print(f"{programs} vector programs ready", flush=True)


def warm_card(slot, command, compiler, api="auto"):
    """Let the graphics driver compile the game's shaders now. Otherwise it does so at the first start, behind a black window. The driver keeps them
    for later starts, if it has a cache; NVIDIA's on Linux keeps them apart by DISPLAY, so the environment stays as it is. Never a reason to fail."""
    progress(0.99, "Preparing the graphics card")
    env = environment(slot, compiler, api)
    env.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PS2_NO_SDL_PICTURE="1")  # no window, but the card draws
    if sys.platform == "darwin":
        env["PS2_SDL_RENDERER"] = "1"  # SDL has no Metal window without a screen; the card's programs are made all the same
    log = slot / "warm-card.log"
    start = news = time.monotonic()

    def look():  # the driver says nothing about how far it is
        nonlocal news
        if time.monotonic() - news >= 3 * QUIET:
            news = time.monotonic()
            progress(0.99, f"Preparing the graphics card, {news - start:.0f} seconds so far")
    try:
        with tempfile.TemporaryDirectory(dir=slot, ignore_cleanup_errors=True) as temp, log.open("wb") as stream:
            watch([*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt", "--window",
                   "--frames", "2"], env, stream, look, timeout=180)
        text = log.read_text(errors="replace")
        if "using the software renderer" in text:
            print(f"No graphics card with {'Metal' if sys.platform == 'darwin' else 'Direct3D 12 or Vulkan' if os.name == 'nt' else 'Vulkan'} could be used. The processor will draw the picture, which is too slow to play", flush=True)
            return
        ready = "stopped after 2 frames" in text and re.search(r"^\[gpu\] .* on (Vulkan|Direct3D 12|Metal)$", text, re.M) and "FAILED" not in text
    except (OSError, subprocess.SubprocessError):
        ready = False
    print("Graphics card ready" if ready else f"The graphics card was not prepared, so the first start can take longer; see {log}", flush=True)


def starts(slot, command, compiler):
    """Whether the built game runs at all: one picture with the software renderer."""
    log = slot / "warm-start.log"
    try:
        with tempfile.TemporaryDirectory(dir=slot, ignore_cleanup_errors=True) as temp, log.open("wb") as stream:
            watch([*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt", "--frames", "1"],
                  environment(slot, compiler, "software"), stream, lambda: None, timeout=600)
    except (OSError, subprocess.SubprocessError):
        return False
    return "stopped after 1 frames" in log.read_text(errors="replace")


def prepare(slot, command, compiler, program):
    """warm(), but a computer that is too slow for it, or a compiler that fails, still gets its game: that compiles what is missing while it runs."""
    try:
        warm(slot, command, compiler, program)
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        for rest in (slot / "vu").glob("work-*"):
            shutil.rmtree(rest, ignore_errors=True)
        if not starts(slot, command, compiler):  # a library that was cut short, or a game that cannot run at all
            shutil.rmtree(slot / "vu", ignore_errors=True)
            (slot / "vu").mkdir(exist_ok=True)
            if not starts(slot, command, compiler):
                raise
        why = f"nothing new came for {PREPARING // 60} minutes" if isinstance(error, subprocess.TimeoutExpired) else error
        print(f"Not every vector program could be prepared: {why}\nThe setup goes on. The game compiles the rest while it runs, so it can stutter when something new "
              "appears.", flush=True)


def clean(args, slot, command, compiler):
    """Once for every finished setup. The game is ready already and stays so, whatever happens here."""
    note = slot / "tidied.txt"
    if note.exists():
        return
    print("Deleting what only the setup needed", flush=True)
    for old in slot.glob("tmp*"):  # an earlier clean-up was ended by force; whoever comes here holds the lock, so nobody uses them
        shutil.rmtree(old, ignore_errors=True)
    gone = tidy.build_files(slot, backend.revision(), lambda: starts(slot, command, compiler))
    if not gone:
        print("The files of the build stay, because the game did not start without them", flush=True)
    portable = args.data_dir / "cache/portable"
    if os.name == "nt" and Path(compiler).resolve().is_relative_to(portable):  # the tools of the start program, not a compiler of the system
        tidy.tools(portable, args.setup_dir / "downloads")
    try:
        note.write_text("done\n" if gone else "the files of the build are needed\n")
    except OSError:
        pass  # a full disk; the next start tries again


def delete_others(base, slot):
    """An update leaves the former build unused, and a setup that broke off leaves an unfinished one. No other setup works here: this one holds the lock."""
    for old in base.iterdir():
        if old != slot and re.fullmatch("[0-9a-f]{20}", old.name) and old.is_dir() and not old.is_symlink():
            shutil.rmtree(old, ignore_errors=True)


def runner_command(slot, info, image):
    return [str(slot / RUNNER), str(slot / "game" / info["program"]), "--disc", str(image), info["video"], *rates.option(slot / "game")]


def slot_for(base, elf):
    """The folder of the build that belongs to this game, this version and this compiler; None without a compiler."""
    compiler = shutil.which(os.environ.get("CXX", "clang++"))
    if not compiler:
        return None, None
    key = hashlib.sha256(elf)
    key.update(backend.revision().encode())
    said = subprocess.check_output([compiler, "--version"], stdin=subprocess.DEVNULL)
    # without the lines that name the compiler's own folder: moved together with it, a finished build stays valid
    key.update(b"\n".join(line.strip() for line in said.splitlines() if not line.startswith((b"InstalledDir:", b"Configuration file:"))))
    for name in ("build", "disc", "symbols", "rates", "wide", "desktop", "linux_tools", "vectors"):
        key.update((ROOT / f"tools/{name}.py").read_bytes())
    return base / key.hexdigest()[:20], compiler


def follow(lines):
    """Pass on what the build says and turn its steps into progress: first the translator, a minute or more on a slow computer, then the game.
    A build that goes on after an interruption has only a few steps left, so their number does not tell the two apart."""
    translated, shown, news = False, 0.0, time.monotonic()
    for line in lines:
        step = re.match(r"\[(\d+)/(\d+)\] ", line)
        if not step:
            print(line, end="", flush=True)
            translated = translated or re.match(r"\d+ units, ", line) is not None
            continue
        done, count = map(int, step.groups())
        if not translated:
            progress(0.04 + 0.01 * done / count, f"Building the translator, {done} of {count}")
        elif done / count >= shown + 0.01 or time.monotonic() - news >= QUIET:
            shown, news = done / count, time.monotonic()
            progress(0.05 + 0.68 * shown, f"Compiling the game, {done} of {count}")


def setup(args):
    base = args.setup_dir
    try:
        source = discs.Disc(args.disc)
        serial, program, elf, _ = discs.identify(source)
    except ValueError as error:
        raise WrongDisc(error)
    if sys.platform == "linux":
        linux_tools.use(base)
    slot, compiler = slot_for(base, elf)
    info = {"program": program, "video": discs.EDITIONS[serial]}
    image = args.disc
    if source.stride != 2048:  # raw CD sectors: kept once as a plain image, whatever the build
        image = base / f"{serial}-{hashlib.sha256(source.volume + elf).hexdigest()[:12]}.iso"
    if slot and installed(slot):
        if not image.is_file() and not args.direct:  # the plain copy of a raw image was deleted; nothing has to be compiled for that
            progress(0.03, "Converting the disc image")
            discs.prepare(source, slot / "game", args.disc, image)
        if image.is_file():
            print("Using the verified build", flush=True)
            if not args.direct:
                clean(args, slot, runner_command(slot, info, image), compiler)
            return slot, info, image, compiler
    if args.direct:
        raise RuntimeError("The game is not prepared yet, or its files changed; run --prepare")
    if os.environ.get(TOOLS) == "tidied":
        raise ToolsGone
    if sys.platform == "linux":
        linux_tools.provide(base, lambda part, text: progress(0.01 + 0.02 * part, text))
        slot, compiler = slot_for(base, elf)
    elif missing := [name for name, tool in (("Clang (clang++)", compiler), ("CMake", shutil.which("cmake")), ("Ninja", shutil.which("ninja"))) if not tool]:
        raise RuntimeError(f"This system lacks {', '.join(missing)}. The setup needs them to compile the game; the README says how to install them")
    progress(0.03, f"Reading {TITLE} {serial}")
    discs.prepare(source, slot / "game", args.disc, image)
    (slot / "ready.json").unlink(missing_ok=True)
    (slot / "tidied.txt").unlink(missing_ok=True)
    for rest in ("spare", "spent"):
        shutil.rmtree(slot / rest, ignore_errors=True)
    symbols.functions(elf, slot / "game/entries.txt")
    progress(0.04, "Translating the game")
    with together.started([sys.executable, "-I", "-X", "utf8", "-B", ROOT / "tools/build.py", "--work", slot, "--downloads", base / "downloads", "--jobs", str(args.jobs),
                           "--entries", slot / "game/entries.txt", "--cpu", args.cpu], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, encoding="utf-8", errors="replace") as build:
        follow(build.stdout)
        build.wait()  # its output ends a moment before it does; leaving the block then would end it by force
    if build.returncode:
        raise RuntimeError("The game could not be built; the messages above say why")
    if (slot / "vu").exists():
        shutil.rmtree(slot / "vu")  # may hold a half-written library from an interrupted setup
    prepare(slot, runner_command(slot, info, image), compiler, (slot / "game" / program).read_bytes())
    if args.api != "software":
        warm_card(slot, runner_command(slot, info, image), compiler, args.api)
    files = [slot / RUNNER, slot / "game" / program, *(slot / "game").glob(rates.FILE), *(slot / "game").glob(wide.FILE), *(slot / "build").glob("*.dll"), *(slot / "vu").glob("*" + LIB)]
    part = slot / "ready.part"
    part.write_text(json.dumps({f.relative_to(slot).as_posix(): digest(f) for f in files}, indent=2))
    part.replace(slot / "ready.json")
    delete_others(base, slot)
    clean(args, slot, runner_command(slot, info, image), compiler)
    return slot, info, image, compiler


def play(args, slot, info, image, compiler):
    data = args.data_dir
    (data / "logs").mkdir(parents=True, exist_ok=True)
    env = environment(slot, compiler, args.api)
    env.update(PS2_KEYS=str(data / "keys.ini"), PS2_PAD_PROFILE=args.controls, PS2_PAD_PEDAL_RANGE=PEDALS, PS2_PAD_LIST=str(PAD_LIST))
    if args.multitap:
        env["PS2_MULTITAP"] = "1" if args.multitap == "on" else "0"
    if args.hz:
        env["PS2_HZ"] = args.hz
    if args.size:
        env["PS2_WINDOW_SIZE"] = args.size
    if args.presentation == "sdl":
        env["PS2_SDL_RENDERER"] = "1"
    if args.vsync:
        env.update(PS2_PRESENT_MODE="fifo" if args.vsync == "on" else "immediate", SDL_RENDER_VSYNC="1" if args.vsync == "on" else "0")
    if args.scale == "low-spec":
        env.update(PS2_AUTO_SCALE="0", PS2_SCALE="1", PS2_NO_VU_THREAD="1", PS2_HW_CHECK_THREADS="0", PS2_VU_LIVE_JOBS="1")
    elif args.scale:
        env.update(PS2_SCALE="2" if args.scale == "auto" else args.scale, PS2_AUTO_SCALE="1" if args.scale == "auto" else "0")
    command = [*runner_command(slot, info, image), "--game-dir", str(data), "--quick-dir", str(data),
               "--fullscreen" if args.fullscreen else "--window"]
    if args.widescreen:
        command.append("--widescreen")
    if not args.no_card:
        if card_in_use(data / CARD):
            raise Running(ALREADY)
        command += ["--memcard", str(data / CARD)]
    if args.frames:
        command += ["--frames", str(args.frames), "--no-record"]
    log = data / "logs" / (time.strftime("%Y%m%d-%H%M%S") + f"-{os.getpid()}.log")
    print(f"Session log: {log}", flush=True)
    with log.open("wb") as stream:
        if not rates.option(slot / "game"):
            print("60 pictures a second: not available for this disc's program", flush=True)
            stream.write(b"[setup] 60 pictures a second is not available: the clocks of this disc's program were not found\n")
            stream.flush()
        code = subprocess.run(command, env=env, cwd=data, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT).returncode
    if code:
        raise RuntimeError(f"The game ended with an error ({code}); see {log}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--disc", type=Path, required=True, help="your disc image: .iso, or .bin with raw CD sectors")
    p.add_argument("--data-dir", type=Path, default=Path(os.environ.get(DATA, ROOT / "local/player")), help="memory card, keys, quick saves, logs")
    p.add_argument("--setup-dir", type=Path, help="the compiled game; default: cache/setup in the data folder")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--inspect-disc", action="store_true", help="only check the disc image")
    mode.add_argument("--prepare", action="store_true", help="set the game up without starting it")
    mode.add_argument("--direct", action="store_true", help="start a prepared game; never build")
    p.add_argument("--jobs", type=int, default=compile_jobs(), help="compile jobs at the same time")
    p.add_argument("--cpu", choices=("auto", "avx2", "sse4.1", "sse2"), default="auto")
    p.add_argument("--api", choices=("auto", "vulkan", "dx12", "software"), default="auto")
    p.add_argument("--presentation", choices=("standard", "sdl"), default="standard")
    p.add_argument("--controls", choices=("classic", "racing-triggers", "wheel"), default="classic")
    p.add_argument("--multitap", choices=("on", "off"), help="on: up to four controllers; default: the choice in the F1 menu")
    p.add_argument("--hz", choices=("50", "60"), help="pictures a second: 50 as on the disc, or 60; default: the choice in the F1 menu")
    p.add_argument("--scale", choices=("auto", "1", "2", "3", "4", "low-spec"), help="default: the choice in the F1 menu")
    p.add_argument("--size", metavar="WIDTHxHEIGHT")
    p.add_argument("--fullscreen", action="store_true")
    p.add_argument("--widescreen", action="store_true", help="16:9 for this start; default: the choice in the F1 menu")
    p.add_argument("--vsync", choices=("on", "off"))
    p.add_argument("--no-card", action="store_true")
    p.add_argument("--frames", type=int, help="stop after this many frames")
    args = p.parse_args()
    size = re.fullmatch(r"(\d{3,4})x(\d{3,4})", args.size) if args.size else None
    if args.size and not (size and 320 <= int(size[1]) <= 7680 and 240 <= int(size[2]) <= 4320):
        p.error("--size takes a window size such as 1280x960")
    if args.jobs < 1 or (args.frames is not None and args.frames < 1):
        p.error("--jobs and --frames take positive numbers")
    args.disc = args.disc.resolve(strict=True)
    if args.inspect_disc:
        print(discs.identify(discs.Disc(args.disc))[0])
        return
    args.data_dir = args.data_dir.resolve()
    args.setup_dir = (args.setup_dir or args.data_dir / "cache/setup").resolve()
    if os.name != "nt" and DATA in os.environ and "--data-dir" not in sys.argv:  # on Windows the start program has said it
        print(f"The game's files are in {args.data_dir}", flush=True)
    with locked(args.setup_dir):
        if args.direct:
            ready = setup(args)
        else:
            with Log(args.data_dir / "logs" / time.strftime("setup-%Y%m%d-%H%M%S.log")):
                ready = setup(args)
        if not args.prepare:
            (args.setup_dir / PLAYING).touch()
            play(args, *ready)


if __name__ == "__main__":
    try:
        main()
    except ToolsGone:
        sys.exit(NEED_TOOLS)
    except WrongDisc as error:
        if "--prepare" in sys.argv:
            print(f"wrong-input game {error}", flush=True)
        sys.exit(f"{TITLE}: Error: {error}")
    except Running as error:
        print(f"{TITLE}: {error}", file=sys.stderr)
        sys.exit(3)  # AppRun and the EXE say it in a window
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f"{TITLE}: Error: {error}")
