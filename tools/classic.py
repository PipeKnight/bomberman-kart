"""Test driver for the classic Bomberman mode: menu presses for two pads, a planned match and a log of what the game does.

Runs beside the game through the PS2_DRIVE hook like tools/pilot.py; start it with tools/probe.py --driver classic.
It only reads guest memory. Addresses come from the debug section of SLES_513.02 (bgmenu.c, harsys.c).
Every input goes to inputs.txt, which tools/pilot.py --replay can send again.
"""
import argparse
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the portable Python does not add it
from pilot import BUTTON, Guest

PLAYERS, SIZE = 0x290910, 0x1A8       # ng_player_data
MENU, SETTINGS = 0x2949A0, 0x28CA50   # bg_menu_data, stdt
MODES = 0x277A54, 0x2778E0            # game_mode, BombGameMode
MOVES = sum(1 << BUTTON[name] for name in ("up", "down", "left", "right"))
SIDES = {(1, 0): "right", (-1, 0): "left", (0, 1): "down", (0, -1): "up"}


def look(guest):
    settings = guest.read(SETTINGS, "34h")
    modes = tuple(guest.read(a, "h")[0] for a in MODES)
    raw, players = guest.block(PLAYERS, 4 * SIZE), []
    for k in range(4):
        one = raw[k * SIZE:(k + 1) * SIZE]
        flg, pad, com, kind = struct.unpack_from("<4h", one)
        node, = struct.unpack_from("<I", one, 0x150)
        cell = guest.read(node + 0xA, "2h") if flg and 0x100000 <= node < 0x1FFFF00 and not node % 4 else None
        players.append({"flg": flg, "pad": pad, "com": com, "kind": kind, "stat": struct.unpack_from("<h", one, 0xA)[0],
                        "dead": one[0x54], "wins": struct.unpack_from("<b", one, 0x7C)[0], "cell": cell})
    return {"menu": guest.read(MENU, "13h"), "rules": settings[24:34], "stage": settings[:2], "modes": modes}, players


class Bomber:
    """One pad. A plan is a generator that gives the buttons for each frame."""

    def __init__(self, player, match):
        self.k, self.match, self.plan, self.cell, self.home = player, match, None, None, None

    def walk(self, dx, dy):
        """To the neighbouring cell, then a little further to stand in its middle."""
        goal, name = (self.cell[0] + dx, self.cell[1] + dy), SIDES[dx, dy]
        for _ in range(60):
            if self.cell == goal:
                break
            yield 1 << BUTTON[name]
        for _ in range(7):
            yield 1 << BUTTON[name]
        self.match.note(f"pad {self.k + 1} {name}: at {self.cell}, wanted {goal}")

    def wait(self, frames):
        for _ in range(frames):
            yield 0

    def drop(self, name):
        self.match.note(f"pad {self.k + 1} {name} at {self.cell}")
        self.match.pressed = name
        for _ in range(5):
            yield 1 << BUTTON[name]
        yield from self.wait(5)

    def inward(self):
        """From the start corner to the two cells that are always free."""
        return 1 if self.home[0] < 10 else -1, 1 if self.home[1] < 8 else -1

    def survive(self):
        """Bomb the wall beside the corner and hide round it; then walk up and down until the round ends."""
        x, y = self.inward()
        if self.match.bomb:
            yield from self.walk(x, 0)
            yield from self.drop(self.match.bomb)
            yield from self.walk(-x, 0)
            yield from self.walk(0, y)
            yield from self.wait(250)
        while True:
            yield from self.walk(0, y if self.cell == self.home else -y)
            yield from self.wait(60)

    def lose(self, turn):
        """Walk out and back, then stay on an own bomb. Until a button has worked, try them in turn."""
        x, y = self.inward()
        yield from self.wait(450 + 150 * turn)      # one after the other, to see each pad move its own bomber
        yield from self.walk(0, y)
        yield from self.walk(0, -y)
        for name in [self.match.bomb] if self.match.bomb else ["circle", "square", "triangle", "r1", "l1"]:
            yield from self.drop(name)
            yield from self.wait(240)
        yield from self.wait(100000)


class Match:
    def __init__(self, count, winners, bomb, idle, log):
        self.winners, self.bomb, self.idle, self.log = winners, bomb, idle, log
        self.pads = [Bomber(k, self) for k in range(count)]
        self.frame = self.round = 0
        self.since = self.over = self.pressed = None

    def note(self, text):
        self.log.write(f"{self.frame} {text}\n")

    def buttons(self, frame, players, running, target):
        self.frame = frame
        alive = [bool(one["flg"] and not one["dead"]) for one in players[:len(self.pads)]]
        winners = self.winners[self.round % len(self.winners)]
        losers = [k for k in range(len(self.pads)) if k not in winners]
        nobody = [0] * len(self.pads)
        for pad, one in zip(self.pads, players):
            pad.cell = one["cell"]
        if not running:
            self.since = None
            return nobody
        if self.since is None:
            if not all(alive):
                return nobody
            self.since, self.over = frame, None
            self.note(f"round {self.round + 1}")
        if self.over is None and not (any(alive[k] for k in losers) and any(alive[k] for k in winners)):
            self.over = frame
            self.round += 1
            self.bomb = self.bomb or self.pressed
            self.note(f"round over, alive {alive}, bomb button {self.bomb}")
        if self.over is not None:
            if all(alive):
                self.since = None       # the next round has been set up
            wait = frame - self.over
            tap = wait > 300 and wait % 120 < 5 and max(one["wins"] for one in players) < target
            return [1 << BUTTON["cross"] if tap else 0] + nobody[1:]
        if frame - self.since < 300:    # "Game start"
            for pad in self.pads:
                pad.plan, pad.home = None, pad.cell
            return nobody
        out = []
        for pad in self.pads:
            if pad.plan is None:
                pad.plan = pad.survive() if pad.k in winners else pad.lose(losers.index(pad.k))
            sent = next(pad.plan)
            out.append(0 if self.idle == pad.k + 1 else sent)
        return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--menu", default="", help="presses: FRAME:PAD:BUTTON:FRAMES,...")
    p.add_argument("--confirm", type=int, default=0, help="from this frame tap Cross on pad 1 until the match starts")
    p.add_argument("--winners", default="", help="play: who survives in each round, e.g. 1,2,1 or for teams 13,24,13; the others stay on "
                                                 "an own bomb")
    p.add_argument("--bomb", default="", help="bomb button; empty: find it in the first round")
    p.add_argument("--pads", type=int, default=2, choices=(1, 2, 3, 4), help="controllers; 3 and 4 need PS2_MULTITAP=1")
    p.add_argument("--tandem", choices=("", "12", "21"), default="",
                   help="Tandem Battle: two bombers with two pads each; 12: the first of a pair moves and the second bombs, 21: the reverse")
    p.add_argument("--idle", type=int, default=0, help="leave this pad untouched, to test the assignment")
    args = p.parse_args()
    presses = [(int(a), int(b) - 1, BUTTON[c], int(d)) for a, b, c, d in (x.split(":") for x in args.menu.split(",") if x)]
    guest, seen, held = Guest(args.folder), {}, None
    with open(args.folder / "inputs.txt", "w") as inputs, open(args.folder / "classic.txt", "w", 1) as log:
        winners = [[int(x) - 1 for x in one] for one in args.winners.split(",") if one]
        match = Match(2 if args.tandem else args.pads, winners, args.bomb, 0 if args.tandem else args.idle, log) if winners else None
        while (frame := guest.frame()) is not None:
            game, players = look(guest)
            now = game | {f"P{k + 1}": one for k, one in enumerate(players)}
            for key, value in now.items():
                if seen.get(key) != value:
                    log.write(f"{frame} {key} {value}\n")
            seen = now
            pads = [sum(1 << b for at, pad, b, length in presses if pad == k and at <= frame < at + length) for k in range(args.pads)]
            running = game["modes"][1] == 1
            if args.confirm and frame >= args.confirm and not running and not (match and match.round):
                if (frame - args.confirm) % 120 < 5:
                    pads[0] |= 1 << BUTTON["cross"]
            if match:
                driven = match.buttons(frame, players, running, game["rules"][2])
                if args.tandem and not running or args.tandem and match.over is not None:
                    driven = [driven[0], 0, 0, 0]       # menus and results: pad 1
                elif args.tandem:
                    pairs = [(b & MOVES, b & ~MOVES) for b in driven]
                    driven = [b for pair in pairs for b in (pair if args.tandem == "12" else pair[::-1])]
                    driven = [0 if args.idle == k + 1 else b for k, b in enumerate(driven)]
                pads = [a | b for a, b in zip(pads, driven)]
            pads = [(buttons, 128) for buttons in pads]
            guest.answer(pads)
            if pads != held:
                held = pads
                inputs.write(" ".join(map(str, (frame, *(v for pad in pads for v in pad)))) + "\n")


if __name__ == "__main__":
    main()
