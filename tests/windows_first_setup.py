"""Windows only: the first setup with the finished EXE as a browser saves it. windows_first_setup.py EXE DATA; loads the real build tools into DATA.

Windows marks such a file. In other ports of mine .NET then refused to load the EXE's own check of the tools, and the first setup stopped there. This
port has no such step, and this keeps it so. After the test of my Wangan Midnight port. The disc is made up and holds the tiny program of
tools/check_package.py: the setup installs the tools, builds the translator and begins to compile, once with --prepare and once as a double-click
does it, in a console window of its own. Both are ended there. No game data."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "tools")]
from check_package import fixture  # noqa: E402
from test_tools import sectors  # noqa: E402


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


def main():
    exe, data = (Path(a).resolve() for a in sys.argv[1:])
    with tempfile.TemporaryDirectory(prefix="bk marked ", ignore_cleanup_errors=True) as folder:
        folder = Path(folder)
        marked = folder / exe.name
        shutil.copyfile(exe, marked)
        with open(f"{marked}:Zone.Identifier", "w") as mark:
            mark.write("[ZoneTransfer]\nZoneId=3\n")
        (folder / "disc.iso").write_bytes(b"".join(sectors(elf=fixture())))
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
    print("A marked EXE installs the build tools and begins to compile, both ways")


if __name__ == "__main__":
    main()
