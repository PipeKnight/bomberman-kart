"""The finished Windows program on a real PC, without questions: another game's disc, the whole setup, a race at 60
with the F1 menu used while driving, and a second start. From my port of Racing Battle (3c76fb2).

  pc_check.py fetch FOLDER --from HOST:IMAGE --sha256 SUM        copy the disc image first; over four connections
  pc_check.py check FOLDER --exe PROGRAM.exe --wrong OTHER.iso   uses FOLDER/disc.iso or --disc; at most --minutes (15)
  pc_check.py stand-in FOLDER                                    the same check with made-up programs, to try this one; no download, no game

FOLDER has to be new for a stand-in and may hold only the disc image for a check. At the end everything in it is deleted, and the note of the game's folder in
%LOCALAPPDATA%. The results stay in --out. It ends early when the drive has less than --keep-free GB left, and does not begin where the game is installed already.
Keys go as messages to the game's own window and to no other, so nothing can reach another program. The game has no sound. The setup runs below normal priority,
the game itself at normal priority, as for a player. Everything ends with this program, also when that is ended from outside.
The start window and folder window are used as in tests/windows_folder.py. The pictures in --out have to be looked at by somebody."""
import argparse
import ctypes
from ctypes import wintypes
import hashlib
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import threading
import time
import zlib

HERE = Path(__file__).resolve().parent
command_line, sys.argv = sys.argv, sys.argv[:1]  # windows_folder takes its part from there
sys.path.insert(0, str(HERE))
import windows_folder as by_message  # noqa: E402
from test_tools import sectors  # noqa: E402
sys.argv = command_line
sys.path.insert(0, str(HERE.parent / "tools"))
import together  # noqa: E402

user, gdi, kernel = ctypes.WinDLL("user32", use_last_error=True), ctypes.WinDLL("gdi32"), ctypes.WinDLL("kernel32", use_last_error=True)
HANDLE = ctypes.c_void_p
for call in (user.GetDC, user.MonitorFromWindow, gdi.CreateCompatibleDC, gdi.CreateCompatibleBitmap, gdi.SelectObject, kernel.OpenProcess, kernel.CreateToolhelp32Snapshot):
    call.restype = HANDLE
FLAGS = 0x4000 | 0x08000000  # below normal, and no console window
TITLE, FILES = "Bomberman Kart", "BombermanKartRecomp"
KEYS = {"F1": (0x70, 0x3B, 0), "Down": (0x28, 0x50, 1), "Up": (0x26, 0x48, 1), "Right": (0x27, 0x4D, 1), "Left": (0x25, 0x4B, 1), "P": (0x50, 0x19, 0), "Enter": (0x0D, 0x1C, 0), "Esc": (0x1B, 0x01, 0)}
DISPLAY_PAGE = 8  # its place in the quick menu, counted from Resume


class Stop(Exception):
    pass


# --- programs and windows -------------------------------------------------------------------------------------------------------------------------

class Entry(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("usage", wintypes.DWORD), ("pid", wintypes.DWORD), ("heap", ctypes.c_size_t), ("module", wintypes.DWORD), ("threads", wintypes.DWORD),
                ("parent", wintypes.DWORD), ("priority", wintypes.LONG), ("flags", wintypes.DWORD), ("name", wintypes.WCHAR * 260)]


def image_of(pid):
    process = kernel.OpenProcess(0x1000, False, pid)
    if not process:
        return None
    size, path = wintypes.DWORD(1000), ctypes.create_unicode_buffer(1000)
    good = kernel.QueryFullProcessImageNameW(HANDLE(process), 0, path, ctypes.byref(size))
    kernel.CloseHandle(HANDLE(process))
    return path.value if good else None


def busy(seconds=2):
    """How much of the processor is in use, in percent, and for how long nobody has touched mouse and keyboard, in seconds."""
    def times():
        idle, core, own = ctypes.c_uint64(), ctypes.c_uint64(), ctypes.c_uint64()
        kernel.GetSystemTimes(ctypes.byref(idle), ctypes.byref(core), ctypes.byref(own))
        return idle.value, core.value + own.value  # the idle time is part of the core's
    before = times()
    time.sleep(seconds)
    after, last = times(), (ctypes.c_uint32 * 2)(8)
    user.GetLastInputInfo(last)
    return 100 - 100 * (after[0] - before[0]) / max(1, after[1] - before[1]), (kernel.GetTickCount() - last[1] & 0xFFFFFFFF) / 1000


def programs(folder):
    """{process id: program} of everything that runs out of this folder."""
    snapshot, entry, found = kernel.CreateToolhelp32Snapshot(2, 0), Entry(), {}
    entry.size = ctypes.sizeof(Entry)
    more = kernel.Process32FirstW(HANDLE(snapshot), ctypes.byref(entry))
    while more:
        path = image_of(entry.pid)
        if path and Path(path).is_relative_to(folder):
            found[entry.pid] = Path(path)
        more = kernel.Process32NextW(HANDLE(snapshot), ctypes.byref(entry))
    kernel.CloseHandle(HANDLE(snapshot))
    return found


def owner(window):
    pid = wintypes.DWORD()
    user.GetWindowThreadProcessId(wintypes.HWND(window), ctypes.byref(pid))
    return pid.value


def game_window(folder):
    """The visible window of the ps2run.exe that runs out of this folder."""
    mine, found = {pid for pid, path in programs(folder).items() if path.name == "ps2run.exe"}, []

    def each(window, _):
        if owner(window) in mine and user.IsWindowVisible(wintypes.HWND(window)) and inside(window)[0] > 16:
            found.append(window)
        return True
    user.EnumWindows(by_message.EACH(each), 0)
    return found[0] if found else None


def inside(window):
    rect = wintypes.RECT()
    user.GetClientRect(wintypes.HWND(window), ctypes.byref(rect))
    return rect.right, rect.bottom


def screen_of(window):
    info = (ctypes.c_long * 10)(40)
    user.GetMonitorInfoW(HANDLE(user.MonitorFromWindow(wintypes.HWND(window), 2)), info)
    return info[3] - info[1], info[4] - info[2]


def picture(window, path, client=True):
    """What this window shows, also when something lies over it. A PNG at half size."""
    if not user.SendMessageTimeoutW(window, 0, 0, None, 2, 5000, None):  # WM_NULL; PrintWindow would wait for ever for a window that does not answer
        return False
    rect = wintypes.RECT()
    (user.GetClientRect if client else user.GetWindowRect)(wintypes.HWND(window), ctypes.byref(rect))
    width, height = rect.right - rect.left, rect.bottom - rect.top
    screen = user.GetDC(None)
    paper, bitmap = gdi.CreateCompatibleDC(HANDLE(screen)), gdi.CreateCompatibleBitmap(HANDLE(screen), width, height)
    before = gdi.SelectObject(HANDLE(paper), HANDLE(bitmap))
    user.PrintWindow(wintypes.HWND(window), HANDLE(paper), 3 if client else 2)
    gdi.SelectObject(HANDLE(paper), HANDLE(before))
    data, head = ctypes.create_string_buffer(width * height * 4), struct.pack("<IiiHHIIiiII", 40, width, -height, 1, 32, 0, 0, 0, 0, 0, 0)
    gdi.GetDIBits(HANDLE(paper), HANDLE(bitmap), 0, height, data, ctypes.create_string_buffer(head, len(head) + 16), 0)
    gdi.DeleteObject(HANDLE(bitmap))
    gdi.DeleteDC(HANDLE(paper))
    user.ReleaseDC(None, HANDLE(screen))
    by, data = 2 if width > 1000 else 1, memoryview(data).cast("B")
    w, h, rows = width // by, height // by, []
    for y in range(h):
        line, out = bytes(data[y * by * width * 4:(y * by + 1) * width * 4]), bytearray(w * 3)
        for c in range(3):
            out[c::3] = line[2 - c::4 * by][:w]
        rows.append(b"\0" + bytes(out))

    def part(name, body):
        return struct.pack(">I", len(body)) + name + body + struct.pack(">I", zlib.crc32(name + body))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(b"".join(rows), 6)) + part(b"IEND", b""))
    return len({bytes(row) for row in rows}) > 20  # more than an empty window


class Program(by_message.Program):
    """The finished program, started as by a double-click, but without a console window and below normal priority."""
    def __init__(self, program, out, *options):
        together.windows_job()
        end = time.monotonic() + 30
        while time.monotonic() < end and any(user.GetAsyncKeyState(key) & 0x8000 for key in (0x10, 0x11)):
            time.sleep(0.05)  # somebody types: with Shift the program would ask about moving its files, with Ctrl it shows the start window
        self.options, self.out = options, out
        self.report = out.with_suffix(".none")
        with out.open("wb") as stream:
            self.process = subprocess.Popen([str(program), *map(str, options)], cwd=program.parent, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT, creationflags=FLAGS,
                                            env={**{k: v for k, v in os.environ.items() if not k.upper().startswith("PS2_")}, "SDL_AUDIODRIVER": "dummy"})

    def said(self):
        return self.out.read_text(encoding="utf-8", errors="replace")


# --- the check ------------------------------------------------------------------------------------------------------------------------------------

class Check:
    def __init__(self, args):
        self.args, self.good, self.began, self.why = args, True, time.monotonic(), None
        args.out.mkdir(parents=True)
        self.result = (args.out / "result.txt").open("w", encoding="utf-8")
        self.data, self.exe = args.folder / "game", args.folder / "program" / args.exe.name
        self.note = Path(os.environ["LOCALAPPDATA"]) / f"{args.files}.txt"
        self.session = self.window = self.size = self.vsync = None

    def say(self, line):
        line = f"{time.monotonic() - self.began:5.0f} s  {line}"
        print(line, flush=True)
        print(line, file=self.result, flush=True)

    def check(self, name, good, seen=""):
        self.good &= bool(good)
        self.say(("ok      " if good else "FAILED  ") + name + (f": {seen}" if seen else ""))
        return good

    def guard(self):
        """Beside everything else: space on the drive and the time. Ends our programs, and with them whatever waits for them."""
        while self.why is None:
            free = shutil.disk_usage(self.args.folder).free / 1e9
            if free < self.args.keep_free:
                self.why = f"only {free:.1f} GB free"
            elif time.monotonic() - self.began > 60 * self.args.minutes:
                self.why = f"{self.args.minutes:g} minutes are over"
            else:
                time.sleep(1)
                continue
            self.end_programs()

    def end_programs(self):
        for _ in range(20):
            left = programs(self.args.folder)
            if not left:
                return True
            for pid in sorted(left, key=lambda p: left[p] != self.exe):  # the start program first: its end takes the others along
                process = kernel.OpenProcess(1, False, pid)
                if process:
                    kernel.TerminateProcess(HANDLE(process), 9)
                    kernel.CloseHandle(HANDLE(process))
            time.sleep(0.5)
        return False

    def until(self, what, seconds, look):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if self.why:
                raise Stop(self.why)
            if got := look():
                return got
            time.sleep(0.1)
        raise Stop(f"{what}: nothing after {seconds} s")

    # the game's log and its keys
    def log(self):
        return self.session.read_text(encoding="utf-8", errors="replace")

    def key(self, key, down):
        code, scan, extended = KEYS[key]
        if Path(image_of(owner(self.window)) or "").name != "ps2run.exe":
            raise Stop("the game's window is gone")
        user.PostMessageW(wintypes.HWND(self.window), 0x100 if down else 0x101, code, 1 | scan << 16 | extended << 24 | (0 if down else 3 << 30))

    def press(self, key, times=1):
        for _ in range(times):
            self.key(key, True)
            time.sleep(0.06)
            self.key(key, False)
            time.sleep(0.25)

    def answer(self, key, pattern, name, seconds=5):
        """Press a key; the log has to say this afterwards."""
        before = len(self.log())
        self.press(key)
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if got := re.search(pattern, self.log()[before:]):
                self.check(name, True, got[0])
                time.sleep(0.5)
                return got
            time.sleep(0.1)
        self.check(name, False, self.log()[before:].strip()[-300:] or "the log says nothing")
        return None

    def shot(self, name, window=None, client=True):
        self.check(f"picture {name}.png", picture(window or self.window, self.args.out / f"{name}.png", client))

    def size_becomes(self, wanted, name):
        end = time.monotonic() + 5
        while time.monotonic() < end and inside(self.window) != wanted:
            time.sleep(0.1)
        time.sleep(0.7)
        self.check(name, inside(self.window) == wanted, f"{inside(self.window)[0]}x{inside(self.window)[1]}, wanted {wanted[0]}x{wanted[1]}")

    def page(self, row):
        """Opens the page with the display settings and goes to this line. 0: full screen."""
        if not self.answer("F1", r"the quick menu opens .*", "F1 opens the menu"):
            raise Stop("the menu does not open")
        self.press("Down", DISPLAY_PAGE)
        self.press("Enter")
        self.press("Down", row)

    def begin(self, run, seconds):
        """After the start button: until the game shows a window. Says what the setup says."""
        said = 0

        def look():
            nonlocal said
            text = run.said()
            while said < len(text) and "\n" in text[said:]:
                line, said = text[said:text.index("\n", said)].strip(), text.index("\n", said) + 1
                if re.match(r"progress 0\.\d[05] |\d+ vector programs|Graphics card|The graphics card|No graphics|Warning|Error", line):
                    self.say(f"          {line}")
            if got := re.search(r"^Session log: (.*?)\r?$", text, re.M):
                return Path(got[1])
            for window in by_message.windows(run.process.pid):
                if by_message.kind(window) == "#32770":
                    raise Stop("a message: " + " ".join(map(by_message.text, by_message.parts(window))))
            if run.process.poll() is not None:
                raise Stop(f"the program ended with {run.process.returncode}: {text.strip()[-400:]}")
            return None
        self.session = self.until("the game", seconds, look)
        self.window = self.until("the game's window", 60, lambda: game_window(self.args.folder))
        process = kernel.OpenProcess(0x200, False, owner(self.window))
        kernel.SetPriorityClass(HANDLE(process), 0x20)  # normal: on a busy computer the window would stand still otherwise
        kernel.CloseHandle(HANDLE(process))
        self.until("the card's way of showing pictures", 60, lambda: re.search(r"\[gpu\] presenting with .*\n", self.log()))
        self.say("          the processor is {:.0f} % busy, nobody has touched the computer for {:.0f} s".format(*busy()))
        for line in re.findall(r"^\[gpu\] (?:.* on (?:Vulkan|Direct3D 12)|presenting with .*)$", self.log(), re.M):
            self.say(f"          {line}")

    def close(self, run, name):
        user.PostMessageW(wintypes.HWND(self.window), 0x10, 0, 0)  # WM_CLOSE
        try:
            code = run.process.wait(60)
        except subprocess.TimeoutExpired:
            code = "none after a minute"
        self.check(f"{name}: closing the window ends the game well", code == 0, f"exit {code}")
        text = self.log()
        self.check(f"{name}: no crash in the log", "[crash" not in text)
        shutil.copy(self.session, self.args.out / f"{name}.log")
        self.say(f"          slow seconds in the log: {text.count('[video] slow second')}")

    def frames_shown(self):
        """The title says once a second how many pictures it was. Added up they give the frame, also on a slow computer."""
        said = by_message.text(self.window)
        got = re.search(r"([\d.]+) fps", said)
        return said, float(got[1]) if got else None

    def drive(self, steps):
        """Keys and other steps at frames of the game. A step that is a function may take as long as it likes, because the menu stops the game. Gives [(frame, pictures a second)]."""
        steps, total, fps, since, last, shown = sorted(steps, key=lambda s: s[0]), 0.0, 0.0, None, "", []
        end = time.monotonic() + 400
        while steps:
            if self.why:
                raise Stop(self.why)
            if time.monotonic() > end or not user.IsWindow(wintypes.HWND(self.window)):
                raise Stop(f"the drive stands at frame {total:.0f}")
            (said, now_fps), now = self.frames_shown(), time.monotonic()
            if now_fps is not None and said != last:
                fps, total = now_fps, total + now_fps * (now - since if since else 1.1)
                since, last = now, said
                shown.append((total, fps))
            frame = total + (min(now - since, 2.0) * fps if since else 0)
            while steps and frame >= steps[0][0]:
                _, what, *more = steps.pop(0)
                if callable(what):
                    what(*more)
                    (last, _), since = self.frames_shown(), time.monotonic()
                    break
                self.key(what, more[0])
            time.sleep(0.01)
        return shown

    def other_disc(self):
        done = subprocess.run([self.exe, "--inspect-disc", "--disc", self.args.wrong], stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=60, creationflags=FLAGS)
        self.check("another game's disc is refused with its name", done.returncode and "This disc starts" in done.stderr and "Expected Bomberman Kart" in done.stderr, (done.stdout + done.stderr).strip())
        known = subprocess.run([self.exe, "--inspect-disc", "--disc", self.args.disc], stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=60, creationflags=FLAGS)
        self.check("the right disc is known", known.returncode == 0 and known.stdout.strip() == "SLES-51302", (known.stdout + known.stderr).strip())

    def line(self, row, pattern, name):
        """A line of the menu's first page: one step to the right, while the game waits."""
        if not self.answer("F1", r"the quick menu opens .*", "F1 opens the menu"):
            raise Stop("the menu does not open")
        self.press("Down", row)
        self.answer("Right", pattern, name, 15)
        self.answer("F1", r"the quick menu closes .*", "F1 closes it")

    def display(self):
        self.page(1)
        self.shot("4-page")
        for step in ("the window size changes at once", "and once more"):
            if got := self.answer("Right", r"\[menu\] window_size = (\d+)x(\d+)", step):
                self.size = int(got[1]), int(got[2])
                self.size_becomes(self.size, "the window has that size")
        self.press("Down")
        words = [got and got[1] for got in (self.answer("Right", r"\[menu\] vsync = (on|off)", name) for name in ("VSync changes", "and once more"))]
        self.check("VSync went on and off", set(words) == {"on", "off"}, words)
        self.vsync = words[1]
        self.press("Down")
        self.answer("Right", r"\[menu\] less_lag = on", "less input lag on")
        self.press("Down")
        self.answer("Right", r"\[menu\] show_speed = on", "show speed on")
        self.press("Up", 4)
        screen = screen_of(self.window)
        self.press("Right")
        self.size_becomes(screen, "full screen fills the screen")
        self.shot("5-full-screen")
        self.press("Right")
        if self.size:
            self.size_becomes(self.size, "and back, with the size of before")
        self.answer("F1", r"the quick menu closes .*", "F1 closes it")

    def race(self):
        run = Program(self.exe, self.args.out / "setup.txt")
        window, field, boxes, buttons, said = run.controls()
        run.write(field, self.args.wrong)
        run.press(buttons["Start the game"])
        time.sleep(1)
        self.check("the start window refuses the other disc too and stays", "Expected Bomberman Kart" in said() and run.process.poll() is None and not self.data.exists())
        run.write(field, self.args.disc)
        user.SendMessageTimeoutW(boxes[3], 0x14E, 2, None, 2, 5000, None)  # CB_SETCURSEL: 60 pictures a second
        self.shot("1-start-window", window, False)
        run.press(buttons["Start the game"])
        field, buttons, _ = run.folder()
        run.write(field, self.data)
        run.press(buttons["Use this folder"])
        since = time.monotonic()
        self.begin(run, 60 * self.args.minutes)
        self.check("the setup is done and the game starts by itself", True, f"{(time.monotonic() - since) / 60:.1f} minutes")
        self.check("all vector programs are ready", "139 vector programs ready" in run.said())
        self.check("60 pictures a second", re.search(r"^\[rate\] 60 ", self.log(), re.M))
        # from power-on with a new memory card into the first Grand Prix race, by the European frames of tests/grand-prix-pal.route
        menus = {1020: "Enter", 1500: "P", 1700: "P", 1900: "P", 2550: "P", 2900: "P", **dict.fromkeys((3100, 3300, 3500, 3760, 3900, 4050, 4200, 4350, 4500), "Enter")}
        steps = [step for frame, key in menus.items() for step in ((frame, key, True), (frame + 8, key, False))]
        steps += [(4900, "Up", True), (5250, self.shot, "2-race"), (5340, "Up", False), (5345, self.line, 5, r"\[menu\] applied final resolution \d+x", "the resolution changes in the race"),
                  (5350, "Up", True), (5500, "Left", True), (5530, "Left", False), (5595, "Up", False), (5600, self.line, 4, r"\[menu\] picture format: 16:9", "16:9 in the race"),
                  (5610, "Up", True), (5750, self.shot, "3-wide"), (5795, "Up", False), (5800, self.display), (5810, "Up", True), (7900, self.shot, "6-later"), (8000, "Up", False)]
        shown = [fps for frame, fps in self.drive(steps) if frame > 6000]
        self.check("the race runs at full speed", shown and sorted(shown)[len(shown) // 10] >= 57, f"{len(shown)} seconds, slowest {min(shown, default=0):.0f}, middle {sorted(shown)[len(shown) // 2] if shown else 0:.0f}")
        self.check("no vector program was compiled in the race", not re.search(r"\d+ new vector programs", self.log()))
        for said_now in re.findall(r"^(?:\[video\] (?:render|Auto) |\[vu-live[^\n]*loaded).*$", self.log(), re.M)[-6:]:
            self.say(f"          {said_now}")
        self.close(run, "race")
        keys = (self.data / "keys.ini").read_text(encoding="utf-8", errors="replace")
        wanted = [f"vsync = {self.vsync}", "less_lag = on", "show_speed = on", *([f"window_size = {self.size[0]}x{self.size[1]}"] if self.size else [])]
        self.check("keys.ini keeps the four settings", all(re.search(rf"^{line}\s*$", keys, re.M) for line in wanted), ", ".join(wanted))

    def second(self):
        run = Program(self.exe, self.args.out / "second.txt")
        _, field, boxes, buttons, _ = run.controls()
        self.check("the next start knows the disc and the 60 pictures", by_message.text(field) == str(self.args.disc) and by_message.text(boxes[3]).startswith("60"), by_message.text(field))
        run.press(buttons["Start the game"])
        since = time.monotonic()
        self.begin(run, 120)
        self.check("it builds nothing", "Compiling the game" not in run.said(), f"{time.monotonic() - since:.0f} s")
        if self.size:
            self.size_becomes(self.size, "the window has the kept size")
        time.sleep(self.args.film)
        self.shot("7-second-start")
        self.close(run, "second")

    def clean(self):
        """Nothing stays but --out."""
        self.why = self.why or "the end"
        gone = self.end_programs()
        for _ in range(10):
            shutil.rmtree(self.args.folder, ignore_errors=True)
            if not self.args.folder.exists():
                break
            time.sleep(1)
        if self.note.is_file() and Path(self.note.read_text(encoding="utf-8").strip()) == self.data:
            self.note.unlink()
        self.check("no program is left, the folder and the note are deleted", gone and not self.args.folder.exists() and not self.note.exists(),
                   f"{shutil.disk_usage(self.args.out).free / 1e9:.1f} GB free")

    def run(self):
        free = shutil.disk_usage(self.args.folder).free / 1e9
        self.say(f"{free:.1f} GB free; {self.args.exe.name}, SHA-256 {hashlib.sha256(self.args.exe.read_bytes()).hexdigest()}")
        self.say("the processor is {:.0f} % busy, nobody has touched the computer for {:.0f} s".format(*busy()))
        usual = self.note.with_suffix("")
        if self.note.exists() or usual.exists():
            raise SystemExit(f"The game is installed here already ({self.note} or {usual}); nothing was started")
        if free < self.args.keep_free + 3:
            raise SystemExit(f"{free:.1f} GB free are too little; nothing was started")
        threading.Thread(target=self.guard, daemon=True).start()
        try:
            self.exe.parent.mkdir()
            shutil.copy(self.args.exe, self.exe)
            self.other_disc()
            self.race()
            self.second()
        except (Stop, SystemExit, OSError, subprocess.SubprocessError, ValueError, StopIteration) as error:
            self.check("the check went through", False, self.why or f"{type(error).__name__}: {error}")
            if self.session and self.session.is_file():
                shutil.copy(self.session, self.args.out / "last.log")
        finally:
            self.clean()
        self.say("ALL THAT A PROGRAM CAN SEE IS RIGHT; now look at the pictures" if self.good else "SOMETHING FAILED, see above")
        return self.good


# --- before it ------------------------------------------------------------------------------------------------------------------------------------

def fetch(args):
    host, image = args.source.split(":", 1)
    args.folder.mkdir(parents=True, exist_ok=True)
    target, quoted = args.folder / "disc.iso", "'" + image.replace("'", "'\\''") + "'"
    size = int(subprocess.check_output(["ssh", host, f"stat -c %s {quoted}"], stdin=subprocess.DEVNULL, text=True))
    if args.limit:
        size = min(size, args.limit)
    if (shutil.disk_usage(args.folder).free - size) / 1e9 < args.keep_free:
        raise SystemExit("Too little space for the disc image")
    block, step, since, bad = 1 << 20, (size + 4 * (1 << 20) - 1) // (4 * (1 << 20)), time.monotonic(), []
    with target.open("wb") as file:
        file.truncate(size)

    def part(number):
        first, left = number * step * block, max(0, min(step * block, size - number * step * block))
        if not left:
            return
        with target.open("r+b") as file, subprocess.Popen(["ssh", host, f"tail -c +{first + 1} {quoted} | head -c {left}"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE) as source:
            file.seek(first)
            while data := source.stdout.read(block):
                file.write(data)
                left -= len(data)
        if left:
            bad.append(number)
    threads = [threading.Thread(target=part, args=(n,)) for n in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    with target.open("rb") as file:
        found = hashlib.file_digest(file, "sha256").hexdigest()
    print(f"{size / 1e9:.2f} GB in {(time.monotonic() - since) / 60:.1f} minutes, SHA-256 {found}", flush=True)
    if bad or (args.sha256 and found != args.sha256):
        target.unlink()
        raise SystemExit("The copy is not right and was deleted")


def stand_in(args):
    """Made-up programs in the place of the setup, Python and the game; the start program is the real one with another name for its files."""
    import zipfile
    made = args.folder.with_name(args.folder.name + "-made")
    made.mkdir(parents=True)
    compiler = str(Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe")
    references = ["/r:System.Windows.Forms.dll", "/r:System.Drawing.dll", "/r:System.IO.Compression.dll", "/r:System.IO.Compression.FileSystem.dll"]
    args.files = "PcCheckStandInRecomp"
    subprocess.run([compiler, "/nologo", "/platform:x64", *references, f"/out:{made / 'python.exe'}", HERE / "pc_stand_in.cs"], check=True, stdin=subprocess.DEVNULL)
    sources = []
    for name in ("Launcher.cs", "GameFolder.cs", "StartWindow.cs"):
        text = (HERE.parent / "packaging" / name).read_text(encoding="utf-8").replace("@NUMBER@", "1.0.0").replace("@VERSION@", "1.0.0").replace(f'"{FILES}"', f'"{args.files}"')
        sources.append(made / name)
        sources[-1].write_text(text, encoding="utf-8")
    with zipfile.ZipFile(made / "support.zip", "w") as archive:
        archive.writestr("portable.ps1", by_message.INSTALLER)
    args.exe = made / "StandIn.exe"
    subprocess.run([compiler, "/nologo", "/platform:x64", *references, f"/resource:{made / 'support.zip'},Support", f"/out:{args.exe}", *sources], check=True, stdin=subprocess.DEVNULL)
    os.environ["TEST_PYTHON"] = str(made / "python.exe")
    args.folder.mkdir()
    args.disc, args.wrong = by_message.made_up_disc(args.folder / "disc.iso"), made / "other.iso"
    args.wrong.write_bytes(b"".join(sectors(serial=b"SLES_501.15", gap=3000)))
    args.film = 1
    return made


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=("fetch", "check", "stand-in"))
    p.add_argument("folder", type=Path)
    p.add_argument("--from", dest="source", help="fetch: HOST:IMAGE, read with ssh")
    p.add_argument("--sha256", help="fetch: what the image has to have")
    p.add_argument("--limit", type=int, help="fetch: only so many bytes, for a try")
    p.add_argument("--exe", type=Path)
    p.add_argument("--disc", type=Path)
    p.add_argument("--wrong", type=Path)
    p.add_argument("--out", type=Path, help="a new folder for the results; default: FOLDER-results")
    p.add_argument("--minutes", type=float, default=15)
    p.add_argument("--keep-free", type=float, default=35, help="GB")
    p.add_argument("--idle", type=float, default=0, help="begin only when nobody has touched mouse and keyboard for so many seconds")
    p.add_argument("--film", type=float, default=15, help="seconds before a picture of the running game")
    args = p.parse_args()
    args.folder, args.files, made = args.folder.resolve(), FILES, None
    args.out = (args.out or args.folder.with_name(args.folder.name + "-results")).resolve()
    user.SetProcessDpiAwarenessContext(HANDLE(-4))  # sizes in real pixels
    if args.what == "fetch":
        return fetch(args)
    if args.out.exists():
        p.error(f"{args.out} exists already")
    while args.idle and busy(1)[1] < args.idle:
        time.sleep(10)
    if args.what == "stand-in":
        if args.folder.exists():
            p.error(f"{args.folder} exists already")
        made = stand_in(args)
    else:
        args.disc = (args.disc or args.folder / "disc.iso").resolve()
        for needed in (args.exe, args.disc, args.wrong):
            if not needed or not needed.is_file():
                p.error(f"no such file: {needed}")
        args.exe, args.wrong = args.exe.resolve(), args.wrong.resolve()
        args.folder.mkdir(parents=True, exist_ok=True)
        if set(args.folder.iterdir()) - {args.folder / "disc.iso"}:
            p.error(f"{args.folder} holds other files, and everything in it would be deleted")
    try:
        sys.exit(0 if Check(args).run() else 1)
    finally:
        if made:
            shutil.rmtree(made, ignore_errors=True)


if __name__ == "__main__":
    main()
