"""Checks of the disc reader and the player's options with made-up images. No game data."""
import argparse
import ast
import contextlib
import io
import json
import os
import re
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests")]
import desktop
import disc
import rates
import tidy
import wide


def record(name, lba, size, flags=0):
    data = bytearray(33 + len(name) + (len(name) + 1) % 2)
    data[0], data[25], data[32] = len(data), flags, len(name)
    struct.pack_into("<I4xI", data, 2, lba, size)
    data[33:33 + len(name)] = name
    return bytes(data)


def sectors(serial=b"SLES_513.02", elf=b"\x7fELF" + bytes(100), gap=0, more=0):
    """more: sectors of a file behind the program. gap: sectors in front of SYSTEM.CNF. Its directory then gives its size in bytes, not in whole sectors, as some discs do."""
    cnf = b"BOOT2 = cdrom0:\\" + serial + b";1\r\nVER = 1.01\r\nVMODE = PAL\r\n"
    volume = bytearray(2048)
    volume[:6] = b"\x01CD001"
    folder = record(b"\0", 18, 2048, 2) + record(b"\1", 18, 2048, 2) + record(b"SYSTEM.CNF;1", 19 + gap, len(cnf)) + record(serial + b";1", 20 + gap, len(elf))
    size = (len(elf) + 2047) // 2048
    folder += record(b"DATA.BIN;1", 20 + gap + size, more * 2048) if more else b""
    struct.pack_into("<I", volume, 80, 20 + gap + size + more)
    volume[156:156 + 34] = record(b"\0", 18, len(folder) if gap else 2048, 2)
    return [*[bytes(2048)] * 16, bytes(volume), bytes(2048), folder.ljust(2048, b"\0"), *[bytes(2048)] * gap, cnf.ljust(2048, b"\0"), *(elf[i:i + 2048].ljust(2048, b"\0") for i in range(0, len(elf), 2048)), *[bytes(2048)] * more]


def made_up_disc(path):
    path.write_bytes(b"".join(sectors()))
    return path


class Discs(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="images [test] ")
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def image(self, name, data, before=0, after=0):
        path = self.folder / name
        path.write_bytes(b"".join(b"\xAA" * before + s + b"\xBB" * after for s in data))
        return path

    def test_plain_and_raw_images_give_the_same_disc(self):
        plain = self.image("plain.iso", sectors())
        for name, before, after in (("mode2.bin", 24, 280), ("mode1.bin", 16, 288), ("sub.bin", 24, 376)):
            source = disc.Disc(self.image(name, sectors(), before, after))
            self.assertEqual(disc.identify(source)[:2], ("SLES-51302", "SLES_513.02"))
            info = disc.prepare(source, self.folder / name[:-4], source.file.name)
            self.assertEqual(Path(info["image"]).read_bytes(), plain.read_bytes())
            source.file.close()
        source = disc.Disc(plain)
        self.assertEqual(disc.prepare(source, self.folder / "game", plain)["image"], str(plain.resolve()))
        source.file.close()
        source = disc.Disc(self.image("gap.iso", sectors(gap=3000)))
        self.assertEqual(disc.identify(source)[0], "SLES-51302")
        source.file.close()

    def test_other_and_damaged_images_are_refused(self):
        other = disc.Disc(self.image("other.iso", sectors(b"SLES_000.01")))
        with self.assertRaisesRegex(ValueError, "found SLES-00001"):
            disc.identify(other)
        other.file.close()
        with self.assertRaisesRegex(ValueError, "neither an .iso nor a raw .bin"):
            disc.Disc(self.image("empty.iso", [bytes(2048)] * 20))
        for before, after in ((0, 0), (24, 280)):  # the program is there, a file behind it is not; the empty end of a disc may be missing
            whole = sectors(more=5)
            source = disc.Disc(self.image("cut.iso", whole[:-1], before, after))
            with self.assertRaisesRegex(ValueError, "cut short"):
                disc.identify(source)
            source.file.close()
            source = disc.Disc(self.image("whole.iso", whole, before, after))
            self.assertEqual(disc.identify(source)[0], "SLES-51302")
            source.file.close()
        short = disc.Disc(self.image("short.iso", sectors()[:20]))
        with self.assertRaisesRegex(ValueError, "truncated"):
            disc.identify(short)
        short.file.close()


@contextlib.contextmanager
def unusable_input():
    """Windows: the standard input is a number that cannot be copied, as a launcher without a console can leave it. Error 50 if this process
    has a handle of a kind that Windows refuses to copy, otherwise error 6 with a number that belongs to nothing."""
    import _winapi
    import ctypes
    from ctypes import wintypes
    kernel, me, name = ctypes.WinDLL("kernel32"), _winapi.GetCurrentProcess(), wintypes.DWORD(-10)
    kernel.SetStdHandle.argtypes = [wintypes.DWORD, wintypes.HANDLE]
    kernel.GetStdHandle.argtypes = [wintypes.DWORD]
    kernel.GetStdHandle.restype = wintypes.HANDLE

    def refusal(handle):
        try:
            _winapi.CloseHandle(_winapi.DuplicateHandle(me, handle, me, 0, True, _winapi.DUPLICATE_SAME_ACCESS))
        except OSError as error:
            return error.winerror
    handle = next((h for h in range(4, 4000, 4) if refusal(h) == 50), 0x7FFFFFF0)
    before = kernel.GetStdHandle(name)
    kernel.SetStdHandle(name, handle)
    try:
        yield refusal(handle)
    finally:
        kernel.SetStdHandle(name, before)


class Input(unittest.TestCase):
    @unittest.skipUnless(os.name == "nt", "only Windows copies the input for a new program")
    def test_an_unusable_input_stops_neither_the_setup_nor_the_game(self):
        import build
        import together
        with tempfile.TemporaryDirectory() as temp:
            slot = Path(temp)
            (slot / "game").mkdir()
            (slot / "game/TEST.ELF").write_bytes(b"made up")
            args = argparse.Namespace(data_dir=slot / "data", api="auto", controls="classic", multitap=None, hz=None, size=None, presentation="standard", vsync=None,
                                      scale=None, fullscreen=False, widescreen=False, no_card=True, frames=None)
            game = [sys.executable, "-I", "-c", "print('the game runs')"]

            def play():
                with mock.patch.object(desktop, "runner_command", return_value=game):
                    desktop.play(args, slot, {"program": "TEST.ELF"}, "disc.iso", sys.executable)
                self.assertIn("the game runs", next((args.data_dir / "logs").iterdir()).read_text())

            def part():
                with (slot / "part.log").open("wb") as log:
                    together.run(game, stdout=log)
            for name, start in (("version of the compiler", lambda: desktop.slot_for(slot, b"made up")), ("start of the game", play),
                                ("part of the setup", part), ("choice of the processor", lambda: build.best_cpu(sys.executable))):
                with self.subTest(name), mock.patch.dict(os.environ, CXX=sys.executable), contextlib.redirect_stdout(io.StringIO()):
                    with unusable_input() as code:
                        self.assertIn(code, (6, 50))
                        start()

    def test_every_start_with_its_output_elsewhere_names_its_input(self):
        import package
        for name in package.TOOLS:
            for call in ast.walk(ast.parse((ROOT / f"tools/{name}.py").read_text(encoding="utf-8"))):
                if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and getattr(call.func.value, "id", "") == "subprocess":
                    options = {option.arg for option in call.keywords}
                    if call.func.attr == "check_output" or options & {"stdout", "stderr", "capture_output"}:
                        self.assertTrue(options & {"stdin", "input"}, f"tools/{name}.py, line {call.lineno}")


class Rates(unittest.TestCase):
    """tools/rates.py on a made-up program that holds the old words at the right places."""

    def program(self):
        words = {}
        for at, name in rates.CONSTANTS:
            value = rates.VALUES[name]
            words[at], words[at + 4] = 0x3C020000 | value >> 16, 0x34420000 | value & 0xFFFF
        for at, (old, _) in {**rates.rewritten(), **wide.places()}.items():
            words.update({at + 4 * i: w or 0 for i, w in enumerate(old)})
        code = bytearray(max(words) + 4 - 0x100000)
        for at, w in words.items():
            struct.pack_into("<I", code, at - 0x100000, w)
        head = bytearray(0x100)
        head[:4] = b"\x7fELF"
        struct.pack_into("<I", head, 28, 52)
        struct.pack_into("<H", head, 44, 1)
        struct.pack_into("<8I", head, 52, 1, 0x100, 0x100000, 0x100000, len(code), len(code), 5, 0x80)
        return bytes(head + code)

    def test_clocks_read_the_table(self):
        old = self.program()
        new = rates.edited(old)
        self.assertEqual(len(new), len(old))
        at, _ = rates.CONSTANTS[0]
        upper, lower = struct.unpack_from("<2I", new, 0x100 + at - 0x100000)
        self.assertEqual(upper, 0x3C020010)  # lui 0x10, then a load from just below 0x100000
        self.assertEqual(0x100000 + (lower & 0xFFFF) - 0x10000, rates.PLACE["step"])
        self.assertEqual(lower >> 26, 0x23)
        lines = [[int(x, 16) for x in line.split()] for line in rates.table().splitlines()]
        self.assertEqual([a for a, _, _ in lines], list(rates.PLACE.values()))
        self.assertLess(max(a for a, _, _ in lines), 0x100000)
        self.assertEqual(lines[0][1], rates.VALUES["step"])

    def test_every_projection_takes_the_picture_format(self):
        new = rates.edited(self.program())
        word = lambda at: struct.unpack_from("<I", new, 0x100 + at - 0x100000)[0]  # noqa: E731
        code = wide.routine()
        self.assertLessEqual(4 * len(code), 0x1F59EC - wide.ROUTINE)  # the function it replaces
        self.assertEqual([word(wide.ROUTINE + 4 * i) for i in range(len(code))], code)
        self.assertEqual({word(at) for at in (0x120038, 0x20338C)}, {0x0C000000 | wide.ROUTINE >> 2})
        self.assertEqual(code[-2], 0x08000000 | wide.DRAW >> 2)  # and goes on where the calls went
        marks = wide.marks()  # of the rivals behind: up to the place where the old limits end
        self.assertEqual(0x167E34 + 4 * (len(marks) - 1) + 4 * marks[-2] - 4 * 0x10000000, 0x167EEC)
        self.assertLess(0x167E34 + 4 * len(marks), 0x167EEC)
        for i, w in [*enumerate(code), *enumerate(marks[:-2])]:
            if w >> 26 in (4, 5):  # their branches stay inside and do not end in a delay slot
                goal = i + 1 + ((w & 0xFFFF) ^ 0x8000) - 0x8000
                self.assertTrue(0 <= goal < len(code) and (code[goal - 1] >> 26 not in (2, 3, 4, 5) or marks[i] == w))
        places = [[int(x, 16) for x in line.split()] for line in wide.table().splitlines()]
        self.assertEqual([(p, a, n) for p, a, n, _ in places], [(3, wide.FACTOR, 4), (4, wide.FACTOR, 4)])
        self.assertEqual([struct.unpack("<f", struct.pack("<I", v))[0] for *_, v in places], [1.0, 1.3333333730697632])
        self.assertFalse({wide.FACTOR, wide.USED} & set(rates.PLACE.values()))

    def test_another_program_is_refused(self):
        damaged = bytearray(self.program())
        damaged[0x100 + rates.CONSTANTS[-1][0] - 0x100000] ^= 1
        with self.assertRaisesRegex(ValueError, "The program differs"):
            rates.edited(bytes(damaged))

    def test_an_unknown_program_is_translated_as_it_is(self):
        import check_package
        damaged = bytearray(self.program())
        damaged[0x100 + rates.CONSTANTS[-1][0] - 0x100000] ^= 1
        with tempfile.TemporaryDirectory() as temp:
            program, target = Path(temp) / "TEST.ELF", Path(temp) / "translate.elf"
            for name, data, fits in (("fits", self.program(), True), ("one word differs", bytes(damaged), False), ("tiny", check_package.fixture(), False)):
                with self.subTest(name), contextlib.redirect_stdout(io.StringIO()) as said:
                    program.write_bytes(data)
                    self.assertEqual(rates.prepare(program, target), fits)
                    self.assertEqual(target.read_bytes() == data, not fits)
                    self.assertEqual(rates.option(Path(temp)), ["--rates", str(Path(temp) / rates.FILE), "--patches", str(Path(temp) / wide.FILE), "--keep-flat"] if fits else [])  # also none left from before
                    self.assertEqual("no choice of 60" in said.getvalue(), not fits)
            with mock.patch.object(rates, "KNOWN", desktop.digest(program)), self.assertRaises(ValueError):  # the disc's own program has to fit
                rates.prepare(program, target)


class Player(unittest.TestCase):
    def test_every_part_of_the_setup_uses_utf_8(self):
        """Python would take the old code page of Windows, and some letters of a folder's name stop the setup then. The option is not inherited."""
        for name in ("tools/desktop.py", "tools/build.py", "tools/check_package.py", "packaging/Launcher.cs"):
            text = (ROOT / name).read_text(encoding="utf-8")
            starts = text.count('[sys.executable, "-') + text.count("args.InsertRange(0, ")
            self.assertEqual(text.count('"-I", "-X", "utf8", "-B"'), starts, name)
            self.assertEqual(starts, 0 if name.endswith("build.py") else 1, name)

    def test_every_tool_starts_with_the_portable_python(self):
        """The portable Python for Windows does not look for modules beside a script; -I does the same here.
        --help must work without other programs."""
        packaged = subprocess.check_output([sys.executable, "-I", "-B", "-c", "import sys; sys.path.insert(0, sys.argv[1]); import package; "
                                            "print(*package.TOOLS)", ROOT / "tools"], text=True).split()
        self.assertIn("build", packaged)
        for path in sorted((ROOT / "tools").glob("*.py")):
            with self.subTest(path.stem):
                packaged = [name for name in packaged if name != path.stem]
                subprocess.run([sys.executable, "-I", "-B", path, "--help"], check=True, stdout=subprocess.DEVNULL, env=dict(os.environ, PATH=""))
        self.assertEqual(packaged, [], "packaged tools that do not exist")

    def test_every_launcher_argument_is_known_to_both_entry_points(self):
        options = subprocess.check_output([sys.executable, "-B", ROOT / "tools/desktop.py", "--help"], text=True)
        windows = (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8")
        profile = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        lists = [profile["prepare"]["args"], profile["start"]["args"], *(c["args"] for s in profile["settings"] for c in s["choices"])]
        for flag in {a for args in lists for a in args if a.startswith("--")}:
            self.assertIn(flag, options)
            self.assertIn(flag, windows)

    def test_every_choice_of_the_start_window_is_an_option(self):
        import shlex
        lists = re.findall(r"new StartWindow\.Setting\((.*?)\)[,)]", (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8"), re.S)
        self.assertEqual(len(lists), 8)
        for setting in lists:
            choices = [(c + "|").split("|")[:2] for c in re.findall(r'"([^"]*)"', setting)[2:]]
            self.assertEqual([options for _, options in choices].count(""), 1, setting)
            self.assertEqual(choices[0][1], "", "the first choice is the one of a new player")
            for name, options in choices:
                with mock.patch.object(sys, "argv", ["desktop.py", "--inspect-disc", "--disc", "nothing.iso", *shlex.split(options)]), contextlib.redirect_stderr(io.StringIO()) as said:
                    try:  # a wrong option ends with 2, a missing image does not
                        code = desktop.main()
                    except SystemExit as end:
                        code = end.code
                    except OSError:
                        code = 1
                self.assertNotEqual(code, 2, f"{name}: {said.getvalue()}")

    def test_launcher_goes_straight_to_the_game(self):
        start = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))["start"]
        self.assertEqual(start["opens"], "game")
        # True only while such a start asks nothing and, on Windows, leaves no console window beside the game.
        self.assertIn("--direct", start["args"])
        windows = (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8")
        self.assertIn('bool quiet = args.Contains("--direct")', windows)
        self.assertIn("if (quiet) FreeConsole();", windows)
        self.assertIn("Run(python, args, quiet)", windows)

    def test_icons_are_whole_and_alike(self):
        import icons
        png, ico, icns = ((ROOT / f"packaging/icon.{kind}").read_bytes() for kind in ("png", "ico", "icns"))
        self.assertEqual(icons.check(png, ico, icns)["png"], [512])
        self.assertIn("MIT", (ROOT / "packaging/ICON.md").read_text(encoding="utf-8"))
        other = icns.replace(icons.read_icns(icns)[0][1], icons.read_icns(icns)[0][1][:-1] + b"\0")
        for damaged in (icns[:-1], icns.replace(b"ic07", b"ic08"), other):
            with self.assertRaises(ValueError):
                icons.check(png, ico, damaged)

        def plain(size):  # a grey picture instead of the real one
            chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
            return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)) +
                    chunk(b"IDAT", zlib.compress((b"\0" + b"\x80" * 3 * size) * size)) + chunk(b"IEND", b""))
        with self.assertRaisesRegex(ValueError, "another picture"):
            icons.check(plain(512), ico, icns)

    def test_support_files_are_found_before_a_large_icon(self):
        import launcher_zip
        inner, outer = io.BytesIO(), io.BytesIO()
        with zipfile.ZipFile(inner, "w") as archive:
            archive.writestr("CMakeLists.txt", "inner")
        with zipfile.ZipFile(outer, "w") as archive:
            archive.writestr("VERSION", "1")
            archive.writestr("runtime.zip", inner.getvalue())
        with tempfile.TemporaryDirectory() as temp:
            program = Path(temp) / "program.exe"
            program.write_bytes(b"MZ" + bytes(5000) + outer.getvalue() + (ROOT / "packaging/icon.ico").read_bytes() + bytes(500))
            with launcher_zip.open_zip(program) as archive:
                self.assertEqual(archive.namelist(), ["VERSION", "runtime.zip"])
                self.assertEqual(archive.read("runtime.zip"), inner.getvalue())

    def test_the_builds_own_files_go_only_if_the_game_runs_without_them(self):
        with tempfile.TemporaryDirectory() as temp:
            slot, revision = Path(temp), "0123456789abcdef"
            built = [slot / n for n in ("generated/a.cpp", "src/runtime/a.cpp", "src-0123456789ab/a.cpp", "build/CMakeFiles/a.o", "build/libps2game.a", "build/.ninja_deps")]
            stay = [slot / n for n in (desktop.RUNNER, "build/SDL2.dll", "build/shaders-dx12/a.bin", "build/mine.cpp", "src-ffff/mine.txt", "vu/a.dll", "game/SLES_513.02")]
            for file in (*built, *stay):
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(file.name)

            def cut():
                raise KeyboardInterrupt  # ended by force in the middle

            def full():
                raise OSError("no space")
            for runs, after in ((lambda: False, built), (full, built), (cut, []), (lambda: not any(f.exists() for f in built), [])):
                with contextlib.suppress(KeyboardInterrupt):
                    self.assertEqual(tidy.build_files(slot, revision, runs), not after)
                self.assertEqual([f for f in built if f.exists()], after)
                self.assertEqual([f for f in stay if not f.exists() or f.read_text() != f.name], [])
            self.assertFalse((slot / "spare").exists() or (slot / "spent").exists())

    def test_only_downloaded_parts_of_the_tools_go(self):
        lines = [line.split("\t") for line in tidy.LIST.read_text().splitlines()]
        names = [line[1] for line in lines if line[0] == "part"]
        self.assertTrue({"cmake", "ninja", "llvm-mingw/bin/clangd.exe", "llvm-mingw/i686-w64-mingw32"} <= set(names))
        for needed in ("clang++.exe", "clang-23.exe", "ld.lld.exe", "libLLVM-23.dll", "libclang-cpp.dll", "x86_64-w64-mingw32-clang++.exe"):
            self.assertNotIn("llvm-mingw/bin/" + needed, names)
        self.assertFalse([n for n in names if "x86_64" in n or "*" in n or ".." in n or n.startswith("/")])

        def tree(root):
            files = {"llvm-mingw/bin/clang++.exe": "keep", "llvm-mingw/bin/clangd.exe": "tool", "llvm-mingw/bin/mine.exe": "keep", "llvm-mingw/python/a.py": "tool", "cmake/bin/cmake.exe": "tool",
                     "cmake/share/a.txt": "tool", "ninja/ninja.exe": "tool", "python/python.exe": "keep"}
            for name, text in files.items():
                (root / "portable" / name).parent.mkdir(parents=True, exist_ok=True)
                (root / "portable" / name).write_text(text)
            for name in ("llvm-mingw", "cmake", "ninja"):
                (root / "portable" / name / ".installed").write_text(name[0] * 64 + "\r\n")
            (root / "downloads").mkdir()
            (root / "downloads/a.zip").write_text("tool")
            return files
        with tempfile.TemporaryDirectory() as temp:
            made = Path(temp) / "list.txt"
            made.write_text("\n".join(["tool\tllvm-mingw\t" + "l" * 64, "part\tllvm-mingw/bin/clangd.exe\t4", "part\tllvm-mingw/python\t1\t" + tidy.listing([("a.py", 4)]),
                                       "tool\tcmake\t" + "c" * 64, "part\tcmake\t2\t" + tidy.listing([("bin/cmake.exe", 4), ("share/a.txt", 4)]),
                                       "tool\tninja\t" + "n" * 64, "part\tninja\t1\t" + tidy.listing([("ninja.exe", 4)]), "download\ta.zip\t4"]) + "\n")

            def go(name, change):
                root = Path(temp) / name
                files = tree(root)
                change(root)
                with mock.patch.object(tidy, "LIST", made):
                    tidy.tools(root / "portable", root / "downloads")
                self.assertFalse((root / "portable/.tidy").exists())
                self.assertEqual([n for n, t in files.items() if t == "keep" and not (root / "portable" / n).exists()], [])
                return root, {n for n, t in files.items() if t == "tool" and (root / "portable" / n).exists()}
            root, left = go("plain", lambda root: None)
            self.assertEqual(left, set())
            self.assertTrue((root / "portable/tidied.txt").is_file() and not (root / "downloads").exists())
            # one file of the player in a folder keeps the folder; another version of a tool is left alone; so is a download of another size
            root, left = go("mine", lambda root: ((root / "portable/cmake/share/mine.txt").write_text("x"), (root / "portable/llvm-mingw/python/mine.py").write_text("x"),
                                                  (root / "portable/ninja/.installed").write_text("other"), (root / "downloads/a.zip").write_text("longer")))
            self.assertEqual(left, {"llvm-mingw/python/a.py", "cmake/bin/cmake.exe", "cmake/share/a.txt", "ninja/ninja.exe"})
            self.assertTrue((root / "downloads/a.zip").exists() and (root / "portable/cmake/share/mine.txt").exists() and not (root / "portable/tidied.txt").exists())

    def test_the_made_up_program_of_the_windows_test_has_names_like_the_real_one(self):
        import symbols
        from check_package import fixture
        from windows_first_setup import named
        with tempfile.TemporaryDirectory() as temp:
            symbols.functions(named(fixture()), Path(temp) / "entries.txt")
            self.assertEqual((Path(temp) / "entries.txt").read_text(), "0x00100000\n")

    def test_patches_say_which_files_are_new(self):
        """git apply, as the build uses it, refuses a new file that a section with a git header calls an old one. The program "patch" does not, so a try with it proves nothing."""
        for name in (ROOT / "patches/order.txt").read_text().splitlines():
            old, git = "", False
            for line in (ROOT / "patches" / name).read_text(encoding="utf-8").splitlines():
                if line.startswith("diff "):
                    git = line.startswith("diff --git ")
                elif line.startswith("--- "):
                    old = line.split()[1]
                elif git and line.startswith("@@ -0,0 "):
                    self.assertEqual(old, "/dev/null", name)

    def test_a_package_is_compared_with_what_it_was_made_from(self):
        import package
        with tempfile.TemporaryDirectory() as temp:
            one, two = Path(temp) / "one", Path(temp) / "two"
            for folder in (one, two):
                (folder / "usr/share").mkdir(parents=True)
                for name in ("AppRun", "usr/share/a.txt", "usr/share/b.txt"):
                    (folder / name).write_text(name)
                if os.name != "nt":  # Windows asks for a special right to make a link
                    (folder / "link").symlink_to("usr/share/a.txt")
            self.assertEqual(package.different(one, two), [])
            (one / "usr/share/b.txt").write_text("other")
            (two / "usr/more").write_text("")
            expected = ["usr/more", "usr/share/b.txt"]
            if os.name != "nt":
                (one / "link").unlink()
                (one / "link").write_text("AppRun")  # a file in the place of a link
                (two / "AppRun").chmod(0o755)
                expected = ["AppRun", "link", *expected]
            self.assertEqual(package.different(one, two), expected)

    def test_an_interrupted_build_goes_on_with_another_cmake(self):
        import build
        with tempfile.TemporaryDirectory(prefix="build [2] ") as temp:
            temp = Path(temp).resolve()
            folder, source, old, now = temp / "build", temp / "src", temp / "old/cmake", temp / "now/cmake"
            for file in (old, now):
                file.parent.mkdir()
                file.write_text("")

            def left(used, made_from=source, names=("CMakeCache.txt", "a.obj", "build.ninja")):
                shutil.rmtree(folder, ignore_errors=True)
                folder.mkdir()
                for name in names:
                    (folder / name).write_text(f"CMAKE_COMMAND:INTERNAL={used.as_posix()}\nCMAKE_HOME_DIRECTORY:INTERNAL={made_from.as_posix()}\n")
                with mock.patch.object(build.shutil, "which", return_value=str(now)):
                    build.forget_old_places(folder, source)
                return sorted(f.name for f in folder.iterdir()) if folder.exists() else None
            whole = ["CMakeCache.txt", "a.obj", "build.ninja"]
            self.assertEqual(left(now), whole)
            self.assertEqual(left(now.parent / "../now/cmake"), whole)  # another name for the same file
            self.assertEqual(left(old), ["a.obj"])  # still there, but not the one that runs now
            old.unlink()
            self.assertEqual(left(old), ["a.obj"])
            self.assertEqual(left(now, names=whole[:2]), ["a.obj"])  # a compiler check that failed
            self.assertEqual(left(now, names=whole[1:]), ["a.obj", "build.ninja"])
            self.assertIsNone(left(now, temp / "another"))
            build.forget_old_places(folder, source)  # nothing there yet

    def test_a_finished_build_moves_with_its_compiler(self):
        said = "clang version {}\nTarget: x86_64-w64-windows-gnu\nInstalledDir: {}/bin\nConfiguration file: {}/bin/x86_64-w64-windows-gnu.cfg\n"

        def slot(number, folder):
            with mock.patch.object(desktop.shutil, "which", return_value=folder + "/bin/clang++"), \
                    mock.patch.object(desktop.subprocess, "check_output", return_value=said.format(number, folder, folder).replace("\n", "\r\n").encode()):
                return desktop.slot_for(Path("base"), b"made up")[0]
        self.assertEqual(slot("23.1.1", "C:/old place"), slot("23.1.1", "D:/new place"))
        self.assertNotEqual(slot("23.1.1", "C:/old place"), slot("23.1.2", "C:/old place"))

    def test_a_finished_setup_is_cleaned_once_and_asks_for_the_tools_only_to_compile(self):
        """setup() with a made-up build: ready at once, cleaned once, a deleted copy of a raw image made again, and only a changed game needs the tools."""
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
            temp = Path(temp).resolve()
            (temp / "disc.bin").write_bytes(b"".join(bytes(24) + data + bytes(280) for data in sectors()))
            slot = temp / "setup/slot"
            (slot / "build").mkdir(parents=True)
            (slot / desktop.RUNNER).write_text("game")
            (slot / "build/build.ninja").write_text("old")
            (slot / "tmplz5xp7ww").mkdir()  # of a clean-up that was ended by force
            (slot / "tmplz5xp7ww/misses.txt").write_text("")
            (slot / "ready.json").write_text(json.dumps({desktop.RUNNER: desktop.digest(slot / desktop.RUNNER)}))
            args = argparse.Namespace(disc=temp / "disc.bin", data_dir=temp, setup_dir=temp / "setup", direct=False, jobs=1, cpu="auto", api="software")
            with mock.patch.object(desktop, "slot_for", lambda *a: (slot, sys.executable)), mock.patch.object(desktop.linux_tools, "use", lambda *a: None), mock.patch.object(desktop, "starts", return_value=True) as starts, \
                    mock.patch.dict(os.environ, {desktop.TOOLS: "tidied"}):
                image = desktop.setup(args)[2]
                self.assertEqual(image.read_bytes(), b"".join(sectors()))
                self.assertFalse((slot / "build/build.ninja").exists())
                self.assertEqual(list(slot.glob("tmp*")), [])
                desktop.setup(args)
                self.assertEqual(starts.call_count, 1)
                image.unlink()
                args.direct = True
                self.assertRaisesRegex(RuntimeError, "run --prepare", desktop.setup, args)
                args.direct = False
                desktop.setup(args)
                self.assertTrue(image.is_file())
                (slot / desktop.RUNNER).write_text("changed")
                self.assertRaises(desktop.ToolsGone, desktop.setup, args)
                (temp / "logs").mkdir(exist_ok=True)
                with self.assertRaises(desktop.ToolsGone), desktop.Log(temp / "logs/setup-1.log"):
                    desktop.setup(args)
                self.assertFalse((temp / "logs/setup-1.log").exists())
            self.assertEqual(said.getvalue().count("Deleting what only the setup needed"), 1)

    def test_a_finished_setup_deletes_former_builds_and_those_that_broke_off(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            slot, former, broken, others = base / ("0" * 20), base / ("a" * 20), base / ("b" * 20), (base / "downloads", base / "my own folder", base / ("c" * 19))
            for folder in (slot, former, broken, *others):
                (folder / "build").mkdir(parents=True)
                (folder / "build/file").write_text("x")
            (former / "ready.json").write_text("{}")
            (base / ("d" * 20)).write_text("a file")
            desktop.delete_others(base, slot)
            self.assertEqual({f.name for f in base.iterdir()}, {slot.name, *(o.name for o in others), "d" * 20})
            self.assertTrue((slot / "build/file").is_file())

    def test_little_memory_means_fewer_compile_jobs(self):
        real = desktop.available_memory, desktop.os.cpu_count
        try:
            desktop.os.cpu_count = lambda: 16
            for free, jobs in ((None, 6), (12 << 30, 6), (2 << 30, 4), (100 << 20, 1)):
                desktop.available_memory = lambda: free
                self.assertEqual(desktop.compile_jobs(), jobs)
        finally:
            desktop.available_memory, desktop.os.cpu_count = real

    def test_a_failed_setup_leaves_a_log(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "logs/setup.log"
            with contextlib.redirect_stdout(io.StringIO()) as out, self.assertRaises(RuntimeError):
                with desktop.Log(path):
                    print("a step")
                    raise RuntimeError("a reason")
            text = path.read_text(encoding="utf-8")
            self.assertTrue("a step" in text and "Error: a reason" in text and str(path) in out.getvalue(), text)
            self.assertNotIn(str(Path.home()), text)

    def test_the_setup_says_what_became_of_the_card(self):
        start, end = "[gpu] Some Card (driver) on Vulkan", "[ee] stopped after 2 frames"
        for lines, expected in (((start, end), "Graphics card ready"), ((start,), "not prepared"), ((start, "[gpu] pipeline FAILED", end), "not prepared"),
                                (("[gpu] Vulkan has only a software adapter (llvmpipe): not used", "[gs] WebGPU unavailable, using the software renderer", end), "too slow to play")):
            with self.subTest(lines=lines), tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
                desktop.warm_card(Path(temp), [sys.executable, "-c", f"print({chr(10).join(lines)!r})"], "clang++")
                self.assertIn(expected, said.getvalue())

    def test_a_card_that_cannot_be_prepared_does_not_stop_the_setup(self):
        with tempfile.TemporaryDirectory() as temp:
            for command in ([str(Path(temp) / "missing")], [sys.executable, "-c", "raise SystemExit(3)"], [sys.executable, "-c", "print('no card')"]):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    desktop.warm_card(Path(temp), command, "clang++")
                self.assertIn("was not prepared", out.getvalue())

    def test_no_part_of_the_setup_outlives_it(self):
        part = "import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True);print('up',flush=True);time.sleep(60)"
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together;together.run([sys.executable,'-c',{part!r}])"
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()  # nothing in the setup can answer to this
            start = time.monotonic()
            process.stdout.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\nwith together.started([sys.executable,'-c','raise SystemExit(5)']) as p: p.wait()\nsys.exit(p.returncode+2)"
        self.assertEqual(subprocess.run([sys.executable, "-c", setup]).returncode, 7)

    def test_a_part_that_ends_by_the_broken_pipe_leaves_nothing_either(self):
        part = ("import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True,stdout=subprocess.DEVNULL)\n"
                "while True: print('line',flush=True);time.sleep(0.01)")  # as Ninja with a compiler of its own process group
        setup = (f"import subprocess,sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\n"
                 f"with together.started([sys.executable,'-c',{part!r}],stdout=subprocess.PIPE) as p:\n for line in p.stdout: print('up',flush=True)")
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()
            start = time.monotonic()
            process.stderr.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)

    def test_a_second_start_is_refused_while_the_game_runs(self):
        hold = (f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import desktop,pathlib\nfolder=pathlib.Path(sys.argv[1])\n"
                "with desktop.locked(folder):\n if sys.argv[2]=='plays': (folder/desktop.PLAYING).touch()\n print('up',flush=True);sys.stdin.read()")
        with tempfile.TemporaryDirectory() as temp:
            disc, folder = Path(temp) / "disc.iso", Path(temp) / "cache/setup"
            disc.write_bytes(b"".join(sectors()))
            start = [sys.executable, "-B", ROOT / "tools/desktop.py", "--disc", disc, "--data-dir", temp]
            for mode in ("--direct", "--prepare"):
                with self.subTest(mode), subprocess.Popen([sys.executable, "-B", "-c", hold, folder, "plays"], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as game:
                    self.assertEqual(game.stdout.readline().strip(), b"up")
                    second = subprocess.run([*start, mode], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
                    self.assertEqual((second.returncode, second.stderr.strip()), (3, f"{desktop.TITLE}: {desktop.ALREADY}"))
                    game.stdin.close()
            (folder / desktop.PLAYING).touch()  # a start that was ended by force leaves it behind
            second = subprocess.run([*start, "--direct"], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
            self.assertIn("The game is not prepared yet", second.stderr)
            with subprocess.Popen([sys.executable, "-B", "-c", hold, folder, "sets up"], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as other:
                self.assertEqual(other.stdout.readline().strip(), b"up")
                waits = subprocess.Popen([*start, "--direct"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                self.assertEqual(waits.stdout.readline().strip(), "progress 0.00 Another setup is still running; waiting for it")
                other.stdin.close()
                self.assertIn("The game is not prepared yet", waits.communicate(timeout=60)[1])

    def test_a_game_without_its_start_program_keeps_its_card(self):
        with tempfile.TemporaryDirectory() as temp:
            card = Path(temp) / desktop.CARD
            self.assertFalse(desktop.card_in_use(card))
            Path(f"{card}.lock").touch()  # a crash left it behind
            self.assertFalse(desktop.card_in_use(card))
            if os.name == "nt":  # what Windows says while the game holds the file
                with mock.patch("builtins.open", side_effect=PermissionError(13, "Permission denied")):
                    self.assertTrue(desktop.card_in_use(card))
            else:
                import fcntl
                with open(f"{card}.lock", "w") as game:
                    fcntl.flock(game, fcntl.LOCK_EX)
                    self.assertTrue(desktop.card_in_use(card))
                self.assertFalse(desktop.card_in_use(card))

    def test_the_package_takes_sources_and_misses_no_include(self):
        import package
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)
            (source / "runtime").mkdir()
            (source / "tests").mkdir()
            for name, content in (("CMakeLists.txt", ""), ("LICENSE", ""), ("README.md", ""), ("runtime/a.cpp", '#include "b.h"\n#include "far.h"\n'), ("runtime/b.h", ""),
                                  ("runtime/NOTICE", ""), ("runtime/notes.txt", ""), ("tests/check.py", "")):
                (source / name).write_text(content)
            names = [f.relative_to(source).as_posix() for f in package.runtime_files(source)]
            self.assertEqual(names, ["CMakeLists.txt", "LICENSE", "runtime/NOTICE", "runtime/a.cpp", "runtime/b.h"])
            self.assertFalse(any(map(package.wanted, ("tests/check.py", "runtime/../a.cpp", "other/a.cpp", "a.cpp"))))
            (source / "runtime/c.hpp").write_text('#include "table.tab"\n')
            (source / "runtime/table.tab").write_text("")
            with self.assertRaisesRegex(RuntimeError, "runtime/table.tab"):
                package.runtime_files(source)

    def test_every_part_of_the_build_shows_progress(self):
        """Also the small translator, and a build that has only a few steps left after an interruption."""
        with contextlib.redirect_stdout(io.StringIO()) as said:
            desktop.follow(["[1/2] Building CXX object a.o\n", "[2/2] Linking eerecomp\n", "80 units, 5 unsupported-instruction stops\n", "[1/300] b\n", "[3/300] b\n", "[300/300] b\n"])
            desktop.follow(["[1/1] Linking eerecomp\n", "80 units, 5 unsupported-instruction stops\n", "[1/4] b\n", "a warning\n", "[4/4] b\n"])
        self.assertEqual(said.getvalue().splitlines(), [
            "progress 0.04 Building the translator, 1 of 2", "progress 0.05 Building the translator, 2 of 2", "80 units, 5 unsupported-instruction stops",
            "progress 0.06 Compiling the game, 3 of 300", "progress 0.73 Compiling the game, 300 of 300",
            "progress 0.05 Building the translator, 1 of 1", "80 units, 5 unsupported-instruction stops", "progress 0.22 Compiling the game, 1 of 4", "a warning",
            "progress 0.73 Compiling the game, 4 of 4"])

        self.assertIn("unsupported-instruction stops\", flush=True)", (ROOT / "tools/build.py").read_text())  # held back, it would come after the last step

    def test_a_slow_build_says_every_step(self):
        with contextlib.redirect_stdout(io.StringIO()) as said, mock.patch.object(desktop, "QUIET", 0):
            desktop.follow(["80 units, 5 unsupported-instruction stops\n", *(f"[{n}/900] b\n" for n in (1, 2, 3))])
        self.assertEqual(re.findall(r"game, (\d) of 900", said.getvalue()), ["1", "2", "3"])

    def test_the_setup_shows_how_far_the_unseen_race_is(self):
        """A stand-in for the runner plays, compiles two files, makes a library of them and plays on."""
        runner = """if True:
            import pathlib, shutil, sys, time
            work = pathlib.Path(sys.argv[1]) / "vu/work-1/src"
            if sys.argv[sys.argv.index("--frames") + 1] == "1":
                print("[vu-live +0.0s] loaded 4 compiled vector programs from 2 files in vu")
                print("[ee] stopped after 1 frames, 5 cycles: frame limit reached")
                raise SystemExit
            work.mkdir(parents=True)
            pictures = pathlib.Path(sys.argv[sys.argv.index("--frames-dir") + 1])
            (pictures / "frame_00100.ppm").write_text("")
            (work / "vu1_000.cpp").write_text("void f(Vu0Regs &r, std::uint8_t *mem) {\\n" * 3)
            (work / "vu1_000.o").write_text("")
            time.sleep(2.2)
            shutil.rmtree(work.parent)  # for a moment nothing says that these three are done
            (pictures / "frame_00200.ppm").write_text("")
            time.sleep(2.2)
            print("[vu-live +9.1s] 4 new vector programs compiled in 9.0 s (4 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in", flush=True)
            time.sleep(2.2)
            print(f"[ee] stopped after {sys.argv[sys.argv.index('--frames') + 1]} frames, 5 cycles: frame limit reached")
            """
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said, mock.patch.object(desktop, "QUIET", 0):
            desktop.warm(Path(temp), [sys.executable, "-c", runner, temp], "clang++")
        self.assertEqual(re.findall(r"progress ([\d.]+) Playing the start of a race unseen, picture (\d+) of 7000, (\d) vector programs ready", said.getvalue()),
                         [("0.75", "100", "3"), ("0.76", "200", "3"), ("0.76", "200", "4")])
        self.assertIn("4 vector programs ready\n", said.getvalue())

    def test_the_setup_hands_over_every_vector_program(self):
        """Made-up vector code in the form of a boot program: one module in two upload commands, and data that only looks like a command."""
        import struct
        idle, end, jump, call, back, branch, stop = (struct.pack("<II", low, 0x2FF | up) for low, up in (
            (0x8000033C, 0), (0x8000033C, 1 << 30), (0x20 << 25, 0), (0x21 << 25, 0), (0x24 << 25 | 2 << 11, 0), (0x28 << 25, 0), (0x8000033C, 1 << 28)))
        number = struct.pack("<II", 0x21 << 25, 0x2FF | 1 << 31)  # the lower half is a number, not a call
        for_jump, no_jump = (struct.pack("<II", 8 << 25 | register << 16 | place, 0x2FF) for register, place in ((2, 80), (3, 90)))  # the jump goes by register 2
        code = bytearray(idle * 300)
        for place, one in ((2, end), (10, jump), (20, call), (30, back), (40, branch), (50, number), (60, stop), (70, for_jump), (71, no_jump), (299, end)):
            code[place * 8:place * 8 + 8] = one
        first = struct.pack("<I", 0x4A000000) + code[:2048] + bytes(4)  # 256 instructions at most in one command
        second = struct.pack("<I", 0x4A000000 | 44 << 16 | 256) + code[2048:]
        noise = struct.pack("<I", 0x4A000000 | 4 << 16) + bytes(range(1, 33))  # looks like a command, but holds no code
        runner = """if True:
            import os, pathlib, sys
            todo, frames = os.environ.get("PS2_VU_PREPARE"), sys.argv[sys.argv.index("--frames") + 1]
            if frames == "1":
                assert todo is None
                print("[vu-live +0.0s] loaded 6 compiled vector programs from 1 files in vu")
            else:
                files = sorted(pathlib.Path(todo).iterdir())
                print("files", *(file.name for file in files), {file.stat().st_size for file in files})
                print("[vu-live +9.1s] 6 new vector programs compiled in 9.0 s (4 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in")
            print(f"[ee] stopped after {frames} frames, 5 cycles: frame limit reached")
            """
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            desktop.warm(Path(temp), [sys.executable, "-c", runner], "clang++", b"\x7fELF" + first + second + bytes(4) + noise + bytes(64))
            self.assertIn("files 0_0000.bin 1_0020.bin 2_0060.bin 3_00B0.bin 4_0100.bin 5_01E8.bin 6_0280.bin {16384}", (Path(temp) / "warm-prepare.log").read_text())

    def test_the_unseen_race_ends_when_nothing_can_be_compiled(self):
        runner = "import time; print('[vu-live +0.5s] building failed twice: no more vector programs are built', flush=True); time.sleep(60)"
        began = time.monotonic()
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()), self.assertRaisesRegex(RuntimeError, "could not be compiled"):
            desktop.warm(Path(temp), [sys.executable, "-c", runner], "clang++")
        self.assertLess(time.monotonic() - began, 30)

    def test_the_unseen_race_has_a_limit(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()), mock.patch.object(desktop, "PREPARING", 1):
            with self.assertRaisesRegex(subprocess.TimeoutExpired, "after 1 seconds"):
                desktop.warm(Path(temp), [sys.executable, "-c", "import time; time.sleep(60)"], "clang++")

    def test_a_slow_race_is_not_given_up_while_it_goes_on(self):
        """A made-up game on a made-up clock draws the 100th, 200th ... picture every 100 seconds: more than two hours in all, or it stands still after the fifth."""
        from types import SimpleNamespace
        for last in (70, 5):
            clock = [0]

            @contextlib.contextmanager
            def started(command, stdout, **options):
                command = [str(part) for part in command]
                pictures = Path(command[command.index("--frames-dir") + 1]) if "--frames-dir" in command else None

                def wait(seconds):
                    clock[0] += seconds
                    if pictures and clock[0] < 7300:
                        if clock[0] % 100 == 0 and clock[0] // 100 <= last:
                            (pictures / f"frame_{clock[0]:05}.ppm").write_text("")
                        raise subprocess.TimeoutExpired("ps2run", seconds)
                    line = "] 4 new vector programs compiled in 9.0 s\nstopped after 7000" if pictures else "] loaded 4 compiled vector programs from vu\nstopped after 1"
                    stdout.write(f"{line} frames, 5 cycles: frame limit reached\n".encode())
                    return 0
                yield SimpleNamespace(wait=wait)
            with self.subTest(last), tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said, \
                    mock.patch.object(desktop.together, "started", started), mock.patch.object(desktop, "time", SimpleNamespace(monotonic=lambda: clock[0])):
                if last == 70:
                    desktop.warm(Path(temp), ["ps2run"], "clang++")
                    self.assertGreaterEqual(clock[0], 7300)
                    self.assertIn("4 vector programs ready\n", said.getvalue())
                else:
                    with self.assertRaises(subprocess.TimeoutExpired):
                        desktop.warm(Path(temp), ["ps2run"], "clang++")
                    self.assertTrue(500 + desktop.PREPARING <= clock[0] <= 520 + desktop.PREPARING, clock[0])

    def test_a_failed_preparation_does_not_end_the_setup(self):
        """Finished libraries stay and are left out only if the game does not start with them. A game that never starts is still a failure."""
        for how, error, working, left in (("too slow", subprocess.TimeoutExpired("ps2run", 3600), [True], ["one.so"]), ("no compiler", RuntimeError("made up"), [True], ["one.so"]),
                                          ("a broken library", OSError("made up"), [False, True], []), ("a broken game", RuntimeError("made up"), [False, False], None)):
            with self.subTest(how), tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
                vu = Path(temp) / "vu"
                (vu / "work-1").mkdir(parents=True)
                (vu / "one.so").write_text("")
                with mock.patch.object(desktop, "warm", side_effect=error), mock.patch.object(desktop, "starts", side_effect=working):
                    if left is None:
                        with self.assertRaisesRegex(RuntimeError, "made up"):
                            desktop.prepare(Path(temp), [], "clang++", b"")
                        continue
                    desktop.prepare(Path(temp), [], "clang++", b"")
                self.assertEqual([file.name for file in vu.iterdir()], left)
                self.assertIn("The setup goes on.", said.getvalue())
                self.assertEqual("nothing new came for 30 minutes" in said.getvalue(), how == "too slow")
        text = (ROOT / "tools/desktop.py").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"(?<!def )\bwarm\(", text.replace("warm(), but", ""))), 1)  # nobody calls it without prepare()

    def test_a_program_that_never_ends_is_stopped(self):
        with tempfile.TemporaryFile() as stream, self.assertRaises(subprocess.TimeoutExpired):
            desktop.watch([sys.executable, "-c", "import time; time.sleep(60)"], None, stream, lambda: None, timeout=1)

    def test_the_version_stands_in_one_place(self):
        import package
        for name in ("Launcher.cs", "appdata.xml"):
            source, result = (ROOT / "packaging" / name).read_text(encoding="utf-8"), package.stamped(name).decode()
            self.assertTrue("@NUMBER@" in source and package.NEXT not in source, f"{name} has a version of its own")
            self.assertFalse(re.findall("@[A-Z]+@", result), name)
        self.assertTrue((ROOT / f"docs/RELEASE-{package.NEXT}.md").is_file())

        def version(wanted):
            code = "import sys; sys.path.insert(0, 'tools'); import package; print(package.VERSION)"
            return subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, env=dict(os.environ, RELEASE_VERSION=wanted), capture_output=True, text=True)
        self.assertEqual(version("").stdout.strip(), package.NEXT + "-dev")
        self.assertEqual(version(package.NEXT).stdout.strip(), package.NEXT)
        self.assertNotEqual(version("9.9.9").returncode, 0)


if __name__ == "__main__":
    unittest.main()
