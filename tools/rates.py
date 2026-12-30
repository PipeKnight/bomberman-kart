#!/usr/bin/env python3
"""The 60 Hz setting: the places of the program that count in fiftieths of a second.

The European game takes one step per picture. Its karts still move by a sixtieth of a second each time, as they were made for 60 pictures a
second, but its clocks add a fiftieth, so that they show real seconds. At 50 Hz everything that moves is therefore 17 % slow, and the makers gave
the timed games more time for it (their function is called _getTimePal2Ntsc). The setting shows 60 pictures a second and lets the clocks follow.
Nothing that moves a kart is touched: recorded drives (ghosts, replays, the title's demonstrations) play the same at both rates.

A translated program cannot change its constants, so before the translation (edited) these places are made to read them from unused memory below
the program instead. The runner fills that memory with the values of the chosen rate (table) before the first instruction and after a quick save
is loaded. Names and addresses come from the debug section of SLES_513.02.

A program that differs at any of these places is translated as it is. It has no choice of 60 then, and its clocks run as on the disc.
"""
import hashlib
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the portable Python does not look beside a script
import wide  # noqa: E402

FILE = "rates.txt"  # beside the program; only there if its translation needs it
KNOWN = "39a5a12bde2be9f31588d10345495e6b2c409f9ec944b39aad95f8712986b09f"  # SHA-256 of SLES_513.02: this one has to fit
BASE = 0xFFF00  # the program starts at 100000, nothing lies below it
WORDS = {  # name: value at 50 Hz, at 60 Hz
    "step": (1 / 50, 1 / 60), "ghost": (1.2, 1.0), "t30": (40.0, 30.0), "t60": (75.0, 60.0), "t100": (120.0, 100.0), "t180": (220.0, 180.0),
    "second": (50, 60), "minute": (3000, 3600), "up": (49, 59), "divide": (0x51EB851F, 0x44444445),  # x * divide >> 36 is x / 50, x / 60
}
PLACE = {name: BASE + 4 * i for i, name in enumerate(WORDS)}

# a constant loaded by two instructions (lui, ori): the address of the first, how far the second is, what is read instead
CONSTANTS = [
    # the race clock: pl1Idle00 (player2.c)
    *((a, "step") for a in (0x1357B4, 0x1358E0, 0x135A60, 0x135B18, 0x135BE0, 0x135CB8, 0x135D00, 0x135E30, 0x135EB0)),
    # the timed games: Jirai, Slalom, mn_chicken, mn_jirai3, mn_jump, mn_packman, mn_qz, mn_sc, mn_soccer, mn_sumo, mn_survival, mn_tag (_move)
    *((a, "step") for a in (0x1B0704, 0x1D6F98, 0x1DA4E4, 0x1F4EAC, 0x1CC4F0, 0x1CF6E8, 0x1BC4E0, 0x1BAD78, 0x1CD6E4, 0x1D9B64, 0x1CEC7C, 0x1CDEDC)),
    (0x147ADC, "ghost"),  # getGhostSaveEnaTime: a ghost holds 7200 pictures, 144 s at 50 Hz and 120 s at 60 Hz
    # the round clock of the classic mode counts pictures: bg_topdata_dsp (twice), bg_win_tsk_func
    (0x24585C, "divide"), (0x2458C8, "divide"), (0x244E68, "divide"),
]
VALUES = {"step": 0x3CA3D70A, "ghost": 0x3F99999A, "divide": 0x51EB851F}


def low(name):
    return PLACE[name] - 0x100000 & 0xFFFF


def rewritten():
    """Address: (old words, new words) of the places where more than a constant changes."""
    places = {}
    # _getTimePal2Ntsc returns 40 for 30 seconds, 75 for 60, 120 for 100, 220 for 180: load the answer, go to the end
    for at, add, name in ((0x202CD0, 10, "t30"), (0x202CEC, 15, "t60"), (0x202D08, 20, "t100"), (0x202D24, 40, "t180")):
        places[at] = [0x24840000 | add, 0x48A40800, None, 0x48221000], [0x3C020010, 0xC4400000 | low(name), 0x10000000 | (0x202D4C - at - 12) // 4, 0]
    # ng_timer_get: minutes and seconds in pictures; mult $2, $2, $3
    places[0x219458] = [0x00031080, 0x00431821, 0x00031080, 0x00621021, 0x00021040], [0x3C020010, 0x8C420000 | low("second"), 0x00431018, 0, 0]
    places[0x219490] = ([0x00031100, 0x00431023, 0x00021880, 0x00031080, 0x00431821, 0x00031080, 0x00621021, 0x00021040],
                        [0x3C020010, 0x8C420000 | low("minute"), 0x00431018, 0, 0, 0, 0, 0])
    # bg_win_tsk_func: pictures left to seconds, rounded up
    places[0x244DFC] = ([0x24930031, 0x24060032, 0x3C0451EB, 0x3487851F],
                        [0x3C070010, 0x8CE60000 | low("up"), 0x8CE70000 | low("divide"), 0x00869821])
    return places


def edited(elf):
    """The program with these places changed. Every old word is checked first."""
    data = bytearray(elf)
    offset, start, size = next(((o, v, n) for t, o, v, _, n in (struct.unpack_from("<5I", elf, struct.unpack_from("<I", elf, 28)[0] + 32 * i)
                                                               for i in range(struct.unpack_from("<H", elf, 44)[0])) if t == 1 and v <= 0x100000 < v + n), (0, 0, 0))
    size = min(size, len(elf) - offset)

    def word(at):
        if not 0 <= at - start <= size - 4:
            raise ValueError(f"The program ends before {at:X}")
        return struct.unpack_from("<I", data, offset + at - start)[0]

    def put(at, value):
        struct.pack_into("<I", data, offset + at - start, value)

    for at, name in CONSTANTS:
        upper, value = word(at), VALUES[name]
        register = upper >> 16 & 31
        second = next((a for a in range(at + 4, at + 20, 4) if word(a) >> 26 == 13 and word(a) >> 21 & 31 == register), None)
        if upper != 0x3C000000 | register << 16 | value >> 16 or second is None or word(second) & 0xFFFF != value & 0xFFFF:
            raise ValueError(f"The program differs at {at:X}")
        put(at, upper & 0xFFFF0000 | 0x10)
        put(second, 0x8C000000 | word(second) & 0x03FF0000 | low(name))
    for at, (old, new) in {**rewritten(), **wide.places()}.items():
        for i, (was, now) in enumerate(zip(old, new)):
            if was is not None and word(at + 4 * i) != was:
                raise ValueError(f"The program differs at {at + 4 * i:X}: {word(at + 4 * i):08X}")
            put(at + 4 * i, now)
    return bytes(data)


def prepare(program, target):
    """Write what is to be translated to target. True if the settings for 60 Hz and 16:9 work with it."""
    data, tables = program.read_bytes(), {program.parent / FILE: table(), program.parent / wide.FILE: wide.table()}
    for file in tables:
        file.unlink(missing_ok=True)
    try:
        target.write_bytes(edited(data))
    except ValueError as difference:
        if hashlib.sha256(data).hexdigest() == KNOWN:
            raise
        print(f"This program has no choice of 60 pictures a second and no wider view. {difference}", flush=True)
        target.write_bytes(data)
        return False
    for file, text in tables.items():
        file.write_text(text)
    return True


def option(game):
    """What the runner needs with an edited program; without it its clocks stand still. Nothing for a program that was left as it is."""
    return ["--rates", str(game / FILE), "--patches", str(game / wide.FILE), "--keep-flat"] if (game / FILE).is_file() else []


def table():
    """For the runner's --rates: address, value at 50 Hz, value at 60 Hz."""
    def bits(v):
        return struct.unpack("<I", struct.pack("<f", v))[0] if isinstance(v, float) else v
    return "".join(f"{PLACE[name]:X} {bits(a):X} {bits(b):X}\n" for name, (a, b) in WORDS.items())
