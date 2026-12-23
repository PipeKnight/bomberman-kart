"""Test driver: finish a race with ordinary pad input, steering along the course's own section centres.

Runs beside the game through the PS2_DRIVE hook (patches/test-driver.patch); tools/probe.py --pilot starts it. It
only reads guest memory. Every input goes to inputs.txt, so the race can be replayed without this program.
Addresses and offsets come from the debug section of SLES_513.02 (tools/symbols.py --types).
"""
import argparse
import json
import math
from pathlib import Path
import struct

TASKS = 0x2A5A90          # TcbHeader; +4 next, +0x18 work
CROSS, SQUARE = 1 << 14, 1 << 15
RATE = 50
# Offsets in the player structure, logged on change to explain sounds and route differences.
WATCH = {"ground": (0xA74, "i"), "damage": (0xABC, "2i"), "item": (0xAC4, "6i"), "shield": (0xAF0, "i"),
         "immune": (0xB28, "i"), "effects": (0xB50, "11B"), "backfire_limit": (0xB60, "b"),
         "tyre_sound": (0x17F4, "I"), "tyre_voice": (0x17FC, "I"), "ss_voice": (0x1800, "I"), "draft": (0xA50, "f"), "draft_gain": (0xA58, "f"), "slip": (0x6FC, "4B")}


class Guest:
    def __init__(self, folder):
        self.commands = open(folder / "commands", "wb", 0)
        self.replies = open(folder / "replies", "rb")

    def frame(self):
        data = self.replies.read(8)
        return struct.unpack("<Q", data)[0] if len(data) == 8 else None

    def read(self, address, form):
        size = struct.calcsize("<" + form)
        self.commands.write(b"R" + struct.pack("<II", address, size))
        return struct.unpack("<" + form, self.replies.read(size))

    def pad(self, buttons, stick):
        self.commands.write(b"G" + struct.pack("<HBB", buttons, stick, 0))


def race(guest):
    """The game task's work area: the only one whose first 12 pointers lead to players 0-11."""
    task, seen = TASKS, set()
    while 0x100000 <= task < 0x1FFFF00 and task not in seen:
        seen.add(task)
        following, = guest.read(task + 4, "I")
        work, = guest.read(task + 24, "I")
        if 0x100000 <= work < 0x1FF0000:
            players = guest.read(work, "12I")
            if all(0x100000 <= p < 0x1FFE000 and guest.read(p + 0xA6C, "i")[0] == i for i, p in enumerate(players)):
                return work, players
        task = following
    return None


class Pilot:
    def __init__(self, centres, grip, top, sign):
        self.c, self.grip, self.top, self.sign = centres, grip, top, sign
        self.last = self.yaw = None
        self.slow = self.back = 0
        n = len(centres)
        step = [math.dist(centres[i], centres[(i + 1) % n]) for i in range(n)]
        self.step = step
        self.limit = []
        for i in range(n):
            a, b, c = centres[i - 2], centres[i], centres[(i + 2) % n]
            turn = abs(math.remainder(math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0]), math.tau))
            bend = turn / max(1.0, (math.dist(a, b) + math.dist(b, c)) / 2)
            self.limit.append(math.sqrt(grip / max(bend, 1e-9)))

    def drive(self, position, forward, section):
        n, c = len(self.c), self.c
        v = math.dist(position, self.last) * RATE if self.last else 0.0
        self.last = position
        yaw = math.atan2(forward[1], forward[0])
        rate = math.remainder(yaw - self.yaw, math.tau) if self.yaw is not None else 0.0
        self.yaw = yaw
        at = min(range(section - 4, section + 5), key=lambda i: math.dist(c[i % n], position)) % n
        look, i = 250 + 0.35 * v, at
        while math.dist(c[i], position) < look:
            i = (i + 1) % n
        error = math.remainder(math.atan2(c[i][1] - position[1], c[i][0] - position[0]) - yaw, math.tau)
        allowed, gone = self.top, 0.0
        for k in range(24):
            j = (at + k) % n
            allowed = min(allowed, math.sqrt(self.limit[j] ** 2 + 2 * 0.7 * self.grip * gone))
            gone += self.step[j]
        off = math.dist(c[at], position)
        if self.back:
            self.back -= 1
            return SQUARE, 128 - int(100 * math.copysign(1, error) * self.sign), v, off, error
        self.slow = self.slow + 1 if v < 60 else 0
        if self.slow > 120:
            self.slow, self.back = 0, 70
        steer = max(-1.0, min(1.0, 2.2 * error - 5.0 * rate))
        stick = max(0, min(255, int(128 + 127 * steer * self.sign)))
        buttons = SQUARE if v > allowed * 1.15 else CROSS if v < allowed else 0
        return buttons, stick, v, off, error


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--grip", type=float, default=450, help="sideways acceleration, course units/s2 (26 units are 1 m)")
    p.add_argument("--top", type=float, default=1200, help="speed limit, course units/s")
    p.add_argument("--sign", type=float, default=-1, help="stick direction, -1 as measured; 0 measures it again")
    p.add_argument("--stop", type=int, default=0, help="stop driving at this frame; after the finish it taps Cross every 4 s")
    args = p.parse_args()
    guest, pilot, found, held, tried = Guest(args.folder), None, None, None, None
    done, previous, events = None, None, None
    with open(args.folder / "inputs.txt", "w") as inputs, open(args.folder / "pilot.txt", "w", 1) as log:
        while (frame := guest.frame()) is not None:
            buttons, stick = 0, 128
            if not found and frame % 10 == 0:
                found = race(guest)
                if found:
                    work, players = found
                    course, = guest.read(work + 0x154, "I")
                    count, = guest.read(course, "I")
                    raw = guest.read(course + 16, f"{count * 36}f")
                    centres = [(raw[k * 36 + 24], raw[k * 36 + 26]) for k in range(count)]
                    pilot = Pilot(centres, args.grip, args.top, args.sign)
                    log.write(f"{frame} race found, {count} sections\n")
            if found and not done:
                me = players[0]
                x, y, z = guest.read(me + 0x30, "3f")
                fx, _, fz = guest.read(me + 0x20, "3f")
                section, = guest.read(me + 0xA70, "i")
                buttons, stick, v, off, error = pilot.drive((x, z), (fx, fz), section)
                if not pilot.sign:  # measure which way the stick turns the kart
                    if tried is None and v > 150:
                        tried = frame, pilot.yaw
                    buttons, stick = CROSS, 128 if tried is None else 190
                    if tried and frame - tried[0] >= 20:
                        pilot.sign = math.copysign(1, math.remainder(pilot.yaw - tried[1], math.tau))
                        log.write(f"{frame} stick sign {pilot.sign} turned {pilot.yaw - tried[1]:.3f}\n")
                laps = [guest.read(work + 0x30 + 24 * k + 8, "i")[0] for k in range(12)]
                flags = [guest.read(work + 0x30 + 24 * k + 16, "h")[0] for k in range(12)]
                status, timer = guest.read(work + 0xFA70, "2i")
                state = laps, flags, status
                if state != previous:
                    log.write(f"{frame} laps {laps} flags {flags} status {status} timer {timer}\n")
                    previous = state
                extra = {name: guest.read(me + offset, form) for name, (offset, form) in WATCH.items()}
                if changed := {k: v for k, v in extra.items() if not events or events[k] != v}:
                    log.write(f"{frame} event {changed}\n")
                events = extra
                if frame % 100 == 0:
                    log.write(f"{frame} pos {x:.0f},{y:.0f},{z:.0f} sec {section} v {v:.0f} off {off:.0f} "
                              f"err {error:.2f} stick {stick} buttons {buttons:04x} lap {laps[0]}\n")
                if laps[0] >= 3 or args.stop and frame >= args.stop:
                    done = frame
                    log.write(f"{frame} player finished with laps {laps}\n")
            elif done:
                laps = [guest.read(work + 0x30 + 24 * k + 8, "i")[0] for k in range(12)]
                state = laps, guest.read(work + 0xFA50, "i")[0], guest.read(work + 0xFA70, "i")[0]
                if state != previous:
                    log.write(f"{frame} laps {laps} result_end {state[1]} status {state[2]}\n")
                    previous = state
            if done and frame - done >= 500 and (frame - done) % 200 < 5:
                buttons = CROSS
            guest.pad(buttons, stick)
            if (buttons, stick) != held:
                held = buttons, stick
                inputs.write(f"{frame} {buttons} {stick}\n")


if __name__ == "__main__":
    main()
