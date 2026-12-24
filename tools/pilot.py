"""Test driver: finish races with ordinary pad input, steering along the course's own section centres.

Runs beside the game through the PS2_DRIVE hook (patches/test-driver.patch); tools/probe.py --pilot starts it. It only
reads guest memory. Until the first race the pads follow --press; after a finish it taps Cross through the result
screens into the next race. Every input goes to inputs.txt and --replay sends such a file again without reading memory.
Addresses and offsets come from the debug section of SLES_513.02 (tools/symbols.py --types).
"""
import argparse
import math
from pathlib import Path
import struct

TASKS = 0x2A5A90          # TcbHeader; +4 next, +0x18 work
CUP = 0x2C2040            # GpWk
PADS = 0x2A51C0           # the game's decoded pad per player, 12 bytes each
RATE = 50
BUTTON = {"start": 3, "up": 4, "right": 5, "down": 6, "left": 7, "l2": 8, "r2": 9, "l1": 10, "r1": 11, "triangle": 12, "circle": 13, "cross": 14, "square": 15}
CROSS, SQUARE = 1 << 14, 1 << 15
# Offsets in the player structure, logged on change.
WATCH = {"item": (0xAC4, "6i"), "damage": (0xABC, "2i"), "lap": (0xB34, "i"), "effects": (0xB50, "11B")}


class Guest:
    def __init__(self, folder):
        self.commands = open(folder / "commands", "wb", 0)
        self.replies = open(folder / "replies", "rb")

    def frame(self):
        data = self.replies.read(8)
        return struct.unpack("<Q", data)[0] if len(data) == 8 else None

    def block(self, address, size):
        self.commands.write(b"R" + struct.pack("<II", address, size))
        data = self.replies.read(size)
        if len(data) != size:
            raise SystemExit("The runner left")
        return data

    def read(self, address, form):
        return struct.unpack("<" + form, self.block(address, struct.calcsize("<" + form)))

    def answer(self, pads):
        """No pads, or None for the first one: leave it to --press."""
        for k, pad in enumerate(pads[1:], 1):       # 3 and 4 need PS2_MULTITAP=1 (patches/multitap.patch)
            self.commands.write(b"S" + struct.pack("<HBB", *pad, k))
        self.commands.write(b"G" + struct.pack("<HBB", *pads[0], 0) if pads and pads[0] else b"N")


def race(guest):
    """The game task's work area: the only one whose first pointers lead to players 0, 1, ..."""
    task, seen = TASKS, set()
    while 0x100000 <= task < 0x1FFFF00 and task not in seen:
        seen.add(task)
        node = guest.read(task, "7I")
        if 0x100000 <= node[6] < 0x1FF0000:
            table, count = guest.read(node[6], "12I"), 0
            while (count < 12 and 0x100000 <= table[count] < 0x1FFE000
                   and guest.read(table[count] + 0xA6C, "i")[0] == count):
                count += 1
            course, = guest.read(node[6] + 0x154, "I") if count else (0,)
            if 0x100000 <= course < 0x1FFF000 and 8 <= guest.read(course, "I")[0] <= 2000:
                return node[6], table[:count]
        task = node[1]
    return None


class Course:
    def __init__(self, guest, address, grip):
        count, = guest.read(address, "I")
        if not 8 <= count <= 2000:
            raise ValueError
        raw = guest.read(address + 16, f"{count * 36}f")
        self.key, self.n = (address, count, raw[24], raw[26]), count
        self.c = c = [(raw[k * 36 + 24], raw[k * 36 + 26]) for k in range(count)]
        self.step = [math.dist(c[i], c[(i + 1) % count]) for i in range(count)]
        self.limit = []
        for i in range(count):
            a, b, d = c[i - 2], c[i], c[(i + 2) % count]
            before, after = math.atan2(b[1] - a[1], b[0] - a[0]), math.atan2(d[1] - b[1], d[0] - b[0])
            bend = abs(math.remainder(after - before, math.tau)) / max(1.0, (math.dist(a, b) + math.dist(b, d)) / 2)
            self.limit.append(math.sqrt(grip / max(bend, 1e-9)))


class Kart:
    """One player: steering state and the search for the item button."""

    def __init__(self, player, options):
        self.player, self.o = player, options
        self.last = self.yaw = None
        self.slow = self.back = self.held = self.press = 0
        self.tries, self.seen = [b for b in options.item.split(",") if b], None

    def drive(self, frame, data, course, log):
        position = struct.unpack_from("<f4xf", data, 0x30)
        forward = struct.unpack_from("<f4xf", data, 0x20)
        section, = struct.unpack_from("<i", data, 0xA70)
        n, c = course.n, course.c
        v = math.dist(position, self.last) * RATE if self.last else 0.0
        self.last = position
        yaw = math.atan2(forward[1], forward[0])
        rate = math.remainder(yaw - self.yaw, math.tau) if self.yaw is not None else 0.0
        self.yaw = yaw
        at = min(range(section - 4, section + 5), key=lambda i: math.dist(c[i % n], position)) % n
        look, i = 250 + 0.35 * v, at
        for reach in range(1, n):
            # Aim far ahead, but only while the straight line there stays near the centres in between.
            j = (at + reach) % n
            dx, dz = c[j][0] - position[0], c[j][1] - position[1]
            size = math.hypot(dx, dz)
            strays = size > 120 and any(
                abs(dx * (c[(at + k) % n][1] - position[1]) - dz * (c[(at + k) % n][0] - position[0])) > self.o.stray * size
                for k in range(1, reach))
            if strays:
                break
            i = j
            if size >= look:
                break
        error = math.remainder(math.atan2(c[i][1] - position[1], c[i][0] - position[0]) - yaw, math.tau)
        allowed, gone = self.o.top, 0.0
        for k in range(24):
            j = (at + k) % n
            allowed = min(allowed, math.sqrt(course.limit[j] ** 2 + 1.4 * self.o.grip * gone))
            gone += course.step[j]
        if frame % 200 == 0:
            log.write(f"{frame} P{self.player + 1} pos {position[0]:.0f},{position[1]:.0f} sec {section} v {v:.0f} "
                      f"off {math.dist(c[at], position):.0f} err {error:.2f}\n")
        if self.back:
            self.back -= 1
            return 1 << BUTTON["r1"], 128 + int(100 * math.copysign(1, error))
        self.slow = self.slow + 1 if v < 60 else 0
        if self.slow > 120:
            self.slow, self.back = 0, 70
        steer = max(-1.0, min(1.0, 2.2 * error - 5.0 * rate))
        stick = max(0, min(255, int(128 - 127 * steer)))
        buttons = SQUARE if v > allowed * 1.15 else CROSS if v < allowed else 0
        return buttons | self.items(frame, data, log), stick

    def items(self, frame, data, log):
        """Hold an item for 1.5 s, then press the item button; try the candidates until one uses the item up."""
        if not self.tries:
            return 0
        item = struct.unpack_from("<i", data, 0xAC4)[0]
        if self.press:
            self.press -= 1
            return 1 << BUTTON[self.tries[0]] if self.press > 45 else 0
        if self.seen is not None:
            if item != self.seen:
                log.write(f"{frame} P{self.player + 1} used item {self.seen} with {self.tries[0]}\n")
            elif len(self.tries) > 1:
                self.tries.append(self.tries.pop(0))
            self.seen, self.held = None, 0
        self.held = self.held + 1 if item else 0
        if self.held > 75:
            self.seen, self.press = item, 50
        return 0


def try_buttons(guest, folder):
    found, start = None, None
    with open(folder / "buttons.txt", "w", 1) as log:
        while (frame := guest.frame()) is not None:
            found, start = found or race(guest), start or frame
            name = [*BUTTON, "square+down"][(frame - start) // 100 % (len(BUTTON) + 1)]
            phase, hold = (frame - start) % 100, sum(1 << BUTTON[b] for b in name.split("+"))
            if found and phase in (0, 90):
                x, y, z = guest.read(found[1][0] + 0x30, "3f")
                log.write(f"{frame} {name} at {phase}: pos {x:.0f},{z:.0f} pad {guest.block(PADS, 12).hex()}\n")
            guest.answer([(hold if name != "start" and 5 <= phase < 90 else 0, 128)])


def replay(guest, path):
    rows = [tuple(map(int, line.split())) for line in path.read_text().splitlines()]
    pads, at = [], 0
    while (frame := guest.frame()) is not None:
        while at < len(rows) and rows[at][0] <= frame:
            r = rows[at][1:]
            pads, at = [r[k:k + 2] if r[k] >= 0 else None for k in range(0, len(r), 2)], at + 1
        guest.answer(pads)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--players", type=int, default=1, choices=(1, 2, 3, 4), help="3 and 4 need PS2_MULTITAP=1")
    p.add_argument("--grip", type=float, default=450, help="sideways acceleration, course units/s2 (26 units are 1 m)")
    p.add_argument("--top", type=float, default=1200, help="speed limit, course units/s")
    p.add_argument("--stray", type=float, default=70, help="how far the aimed line may pass from the section centres")
    p.add_argument("--try-buttons", action="store_true", help="hold each button in turn; log the decoded pad and position")
    p.add_argument("--item", default="l1", help="item button, or several to try in turn; empty: none")
    p.add_argument("--taps", type=int, default=120, help="frames between Cross taps after a finish; 0: none")
    p.add_argument("--second", default="", help="menu presses for pad 2: FRAME:BUTTON:FRAMES,...")
    p.add_argument("--idle", type=int, default=0, help="leave this player's pad untouched, to test the assignment")
    p.add_argument("--watch", action="store_true", help="press nothing; write player 1's position for every frame to watch.txt")
    p.add_argument("--only", type=int, default=0, help="drive with this player's pad and leave the others untouched")
    p.add_argument("--between", action="store_true", help="the state lies between races: tap into the next one")
    p.add_argument("--replay", type=Path)
    args = p.parse_args()
    if args.watch:
        guest, player = Guest(args.folder), None
        with open(args.folder / "watch.txt", "w") as out:
            while (frame := guest.frame()) is not None:
                player = player or (race(guest) or (0, [0]))[1][0]
                if player:
                    out.write("{} {:.2f} {:.2f} {:.2f}\n".format(frame, *guest.read(player + 0x30, "3f")))
                guest.answer([])
        return
    second = [(int(a), BUTTON[b], int(c)) for a, b, c in (x.split(":") for x in args.second.split(",") if x)]
    guest = Guest(args.folder)
    if args.replay:
        replay(guest, args.replay)
        return
    if args.try_buttons:
        try_buttons(guest, args.folder)
        return
    found = course = held = cup = laps = None
    finished, fresh, grid, began, karts, seen = None, 0, False, -99, [], {}
    with open(args.folder / "inputs.txt", "w") as inputs, open(args.folder / "pilot.txt", "w", 1) as log:
        while (frame := guest.frame()) is not None:
            if args.between:
                finished, args.between, began = frame - 300, False, frame
            pads = [None] if finished is None else [(0, 128)]
            if args.players > 1:
                pads.append((sum(1 << b for at, b, length in second if at <= frame < at + length), 128))
                pads += [(0, 128)] * (args.players - 2)
            if not found and frame % 10 == 0 and (found := race(guest)):
                course = None
                karts = [Kart(k, args) for k in range(min(args.players, len(found[1])))]
                log.write(f"{frame} race found: {len(found[1])} karts\n")
            if found:
                work, players = found
                area = guest.block(work, 0x158)
                if struct.unpack_from(f"<{len(players)}I", area) != players:
                    log.write(f"{frame} race left\n")
                    found = None
            if found:
                status, = guest.read(work + 0xFA70, "i")
                infos = [struct.unpack_from("<iih", area, 0x38 + 24 * k) for k in range(len(players))]
                state = [i[0] for i in infos], [i[2] for i in infos], status
                if state != laps:
                    log.write(f"{frame} laps {state[0]} finished {state[1]} status {status}\n")
                    laps = state
                racing = status == 2 and not all(state[1][:len(karts)])
                fresh = fresh + 1 if racing and min(state[0]) >= 0 else 0
                grid = grid or status == 1
                if finished is not None and (fresh > 100 or grid and racing or fresh and frame - began < 30):
                    finished, grid, karts = None, False, [Kart(k, args) for k in range(len(karts))]
                    log.write(f"{frame} new race\n")
                if finished is None and all(state[1][:len(karts)]):
                    finished, grid = frame, False
                    log.write(f"{frame} finished\n")
                if finished is None and status == 2:
                    if course is None or frame % 100 == 0:
                        address = struct.unpack_from("<I", area, 0x154)[0]
                        head = address, *guest.read(address, "I"), *guest.read(address + 16 + 96, "f4xf")
                        if course is None or head != course.key:
                            course = Course(guest, address, args.grip)
                            log.write(f"{frame} course with {course.n} sections\n")
                    pads = []
                    for kart in karts:
                        data = guest.block(players[kart.player], 0xB68)
                        sent = kart.drive(frame, data, course, log) if not state[1][kart.player] else (0, 128)
                        pads.append((0, 128) if args.idle == kart.player + 1 or args.only not in (0, kart.player + 1) else sent)
                        now = {k: struct.unpack_from("<" + form, data, at) for k, (at, form) in WATCH.items()}
                        change = {k: v for k, v in now.items() if seen.get((kart.player, k)) != v}
                        if change:
                            log.write(f"{frame} P{kart.player + 1} {change}\n")
                            seen.update({(kart.player, k): v for k, v in change.items()})
                    if len(karts) > 1 and frame % 200 == 0:
                        decoded = guest.block(PADS, 12 * len(karts))
                        log.write(f"{frame} sent {pads} decoded {[decoded[k:k + 12].hex() for k in range(0, len(decoded), 12)]}\n")
            if finished is not None and args.taps and (frame - finished) % args.taps < 5 and frame - finished > 300:
                pads = [(CROSS, 128)] + pads[1:]
            if frame % 25 == 0:
                g = guest.block(CUP, 0x1B0)
                now = (*struct.unpack_from("<2i", g), struct.unpack_from("<i", g, 0x88)[0],
                       struct.unpack_from("<12i", g, 0x8C), struct.unpack_from("<i", g, 0x1AC)[0], g[0xF5])
                if now != cup:
                    log.write(f"{frame} cup {now[0]} races {now[1]} current {now[2]} points {now[3]} ranking {now[4]} "
                              f"end {now[5]}\n")
                    cup = now
            guest.answer(pads)
            if pads != held:
                held = list(pads)
                inputs.write(" ".join(map(str, (frame, *(v for pad in pads for v in pad or (-1, 128))))) + "\n")


if __name__ == "__main__":
    main()
