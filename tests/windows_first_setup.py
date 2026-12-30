"""Windows only: the first setup with the finished EXE as a browser saves it. windows_first_setup.py EXE DATA; loads the real build tools into DATA.

Windows marks such a file. In other ports of mine .NET then refused to load the EXE's own check of the tools, and the first setup stopped there. This
port has no such step, and this keeps it so. After the test of my Wangan Midnight port. The disc is made up and holds the tiny program of
tools/check_package.py: the setup installs the tools, builds the translator and begins to compile, once with --prepare and once as a double-click
does it, in a console window of its own. Both are ended there. No game data.

Then what tools/tidy.py does after a finished setup: the compiler that it leaves still has to compile a library, a start for playing fetches nothing, and
a setup brings the rest back from the internet. From my Rumble Racing port. The steps after this one build with exactly these tools."""
from pathlib import Path
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "tools")]
from check_package import fixture  # noqa: E402
from launcher_zip import open_zip  # noqa: E402
from test_tools import sectors  # noqa: E402
import tidy  # noqa: E402

TOOLS = "llvm-mingw/bin/clang++.exe", "cmake/bin/cmake.exe", "ninja/ninja.exe", "python/python.exe"


def named(elf):
    """The program with a debug section that names one function, main. The setup reads the names of the real one there (tools/symbols.py)."""
    entry, = struct.unpack_from("<I", elf, 24)
    one = struct.pack("<HH5sHIHI", 0x06, 0x38, b"main\0", 0x111, entry, 0x121, entry + 0x40)  # a global function: its name, start and end
    debug, names = struct.pack("<I", len(one) + 4) + one, b"\0.debug\0.shstrtab\0"
    at = len(elf) + len(debug) + len(names)
    at += -at % 4
    table = bytes(40) + struct.pack("<10I", 1, 1, 0, 0, len(elf), len(debug), 0, 0, 1, 0) + struct.pack("<10I", 8, 3, 0, 0, len(elf) + len(debug), len(names), 0, 0, 1, 0)
    whole = bytearray((elf + debug + names).ljust(at, b"\0") + table)
    struct.pack_into("<I", whole, 32, at)
    struct.pack_into("<3H", whole, 46, 40, 3, 2)
    return bytes(whole)


def follow(command, data, limit, **how):
    """Start the EXE and wait until its log shows a compile step. Returns the log's text."""
    shutil.rmtree(data / "logs", ignore_errors=True)
    setup, end, text = subprocess.Popen(command, stdin=subprocess.DEVNULL, **how), time.monotonic() + limit, ""
    while "Compiling the game" not in text and time.monotonic() < end:
        ended = setup.poll() is not None
        text = "".join(f.read_text(errors="replace") for f in sorted((data / "logs").glob("*.log")))
        if ended:
            break
        time.sleep(1)
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(setup.pid)], stdin=subprocess.DEVNULL, capture_output=True)
    setup.wait(60)
    return text


def size(folder):
    return sum(f.stat().st_size for f in folder.rglob("*") if f.is_file()) >> 20


def cleaned(exe, data, folder):
    """The clean-up with the real tools. Returns what is wrong."""
    portable, faults = data / "cache/portable", []
    there = [portable / name for name in TOOLS]
    system = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0"
    with open_zip(exe) as archive:
        archive.extract("portable.ps1", folder)

    def install(*more):  # as packaging/Launcher.cs does it; the modules of PowerShell 7 do not load in Windows PowerShell
        subprocess.run([system / "powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "RemoteSigned", "-File", folder / "portable.ps1", "-Dir", portable, *more],
                       env=dict(os.environ, PSModulePath=str(system / "Modules")), stdin=subprocess.DEVNULL, check=True, timeout=1200)
        return [file.is_file() for file in there]
    before = size(portable)
    tidy.tools(portable, data / "cache/setup/downloads")
    print(f"== the clean-up: the tools take {size(portable)} MB instead of {before}", flush=True)
    if [file.is_file() for file in there] != [True, False, False, True] or not (portable / "tidied.txt").is_file() or (portable / "llvm-mingw/python").exists():
        faults.append(f"the clean-up left something else: {[file.name for file in there if file.is_file()]}")
    (folder / "late.cpp").write_text("#include <immintrin.h>\n#include <cmath>\n#include <cstdint>\n#include <vector>\n"
                                     'extern "C" __declspec(dllexport) int late(int n) { std::vector<float> v(n, 4.0f); float s = 0; for (float x : v) s += std::sqrt(x); return int(s); }\n')
    subprocess.run([there[0], "-shared", "-O2", folder / "late.cpp", "-o", folder / "late.dll"], check=True, timeout=300, stdin=subprocess.DEVNULL)
    print(f"the compiler that stays made a library of {(folder / 'late.dll').stat().st_size} bytes", flush=True)
    if install("-Play") != [True, False, False, True]:
        faults.append("a start for playing brought tools back that only a setup needs")
    if install() != [True] * 4:
        faults.append("a setup did not bring all tools back")
    (portable / "tidied.txt").unlink()
    return faults


def main():
    exe, data = (Path(a).resolve() for a in sys.argv[1:])
    with tempfile.TemporaryDirectory(prefix="bk marked ", ignore_cleanup_errors=True) as folder:
        folder = Path(folder)
        marked = folder / exe.name
        shutil.copyfile(exe, marked)
        with open(f"{marked}:Zone.Identifier", "w") as mark:
            mark.write("[ZoneTransfer]\nZoneId=3\n")
        (folder / "disc.iso").write_bytes(b"".join(sectors(elf=named(fixture()))))
        for name, first, how in (("with --prepare", ["--prepare"], {}), ("like a double-click", [], {"creationflags": subprocess.CREATE_NEW_CONSOLE})):
            text = follow([marked, *first, "--disc", folder / "disc.iso", "--data-dir", data], data, 1500, **how)
            print(f"== {name}\n" + "\n".join(text.splitlines()[-15:]), flush=True)
            missing = [tool for tool in ("llvm-mingw/bin/clang++.exe", "ninja/ninja.exe", "python/python.exe") if not (data / "cache/portable" / tool).is_file()]
            if missing or "Compiling the game" not in text:
                sys.exit(f"The setup {name} did not begin to compile, missing {missing}")
            shutil.rmtree(data / "cache/setup", ignore_errors=True)
        # Only shown: under Wine Python has no usable output when the EXE writes into a file, while a pipe and a console work.
        with (folder / "said.txt").open("wb") as said:
            text = follow([marked, "--prepare", "--disc", folder / "disc.iso", "--data-dir", data], data, 300, stdout=said, stderr=subprocess.STDOUT)
        print("== with the output in a file: " + ("begins to compile" if "Compiling the game" in text else "stopped"), (folder / "said.txt").read_text("ascii", "replace")[-600:].replace("\ufffd", "?"), sep="\n")
        faults = cleaned(exe, data, folder)
    if faults:
        sys.exit("\n".join(faults))
    print("A marked EXE installs the build tools and begins to compile, both ways, and the tools that the clean-up takes away come back")


if __name__ == "__main__":
    main()
