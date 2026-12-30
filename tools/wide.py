#!/usr/bin/env python3
"""16:9: more to see at both sides in every 3D view, switched while the game runs.

The game has an option of its own (Screen: Normal, Wide). Wide squeezes the race sideways by a quarter, so that a 16:9 television shows it in the
right shape. The sky and the 3D figures of some menus stay as they are, and the option is only looked at when a race or a menu is set up.

Here one number in unused memory below the program takes its place, 1 for 4:3 and 4/3 for 16:9. Before the translation (edited) both functions
that make a projection, setPrjView and grGetUsrVif1ProjMtx, are made to use it, and Wide no longer squeezes. The game's option only chooses how
the picture is split for two players then: Normal one above the other, Wide side by side.

A routine of this port runs before every picture and makes all projections again when the number has changed: after a choice in the F1 menu, and
after a quick save made with the other format or an older version. It takes the place of Setch_init_robot, which nothing in the program calls.
Names and addresses come from the debug section of SLES_513.02.
"""
FILE = "formats.txt"  # beside the program; only there if its translation needs it
FACTOR, USED = 0xFFF40, 0xFFF44  # the number, and the one the projections were made with; tools/rates.py has FFF00 to FFF27
NARROW, WIDE = 0x3F800000, 0x3FAAAAAB  # 1.0, 4/3
SET_VIEW, DRAW, ROUTINE = 0x11A0A0, 0x11B5B0, 0x1F57B0  # setPrjView, grDraw, Setch_init_robot
SHAPES = 0x29F448  # one float each 40 bytes: the shape that a view was set up with; the views 6 to 9 use the first four


def low(address, upper=0x100000):
    return address - upper & 0xFFFF


def call(address):
    return 0x0C000000 | address >> 2


def routine():
    """The new instructions of ROUTINE, from its first address."""
    shape = low(SHAPES - 6 * 40, 0x2A0000)
    code = [0x27BDFFD0,                          # addiu sp, sp, -48
            0xFFBF0020, 0xFFB00018,              # sd    ra, 32(sp); sd s0, 24(sp)
            0xFFA40000, 0xFFA50008,              # sd    a0, 0(sp); sd a1, 8(sp)
            0x3C080010,                          # lui   t0, 0x10
            0x8D090000 | low(FACTOR),            # lw    t1, FACTOR
            0x8D0A0000 | low(USED),              # lw    t2, USED
            (0x112A0000, "end"), 0x34100006,     # beq   t1, t2, end; ori s0, zero, 6
            0xAD090000 | low(USED),              # sw    t1, USED
            "view",
            0x00101080, 0x00501021, 0x000210C0,  # v0 = 40 * s0
            0x3C04002A, 0x00822021,              # a0 = 2A0000 + v0
            0x8C820000 | shape,                  # lw    v0, its shape
            0x3C053FAA, 0x34A5AAAA,              # a1 = the game's 4/3, which an older version left there when the game's option was Wide
            (0x14450000, "set"), 0x3C053F80,     # bne   v0, a1, set; lui a1, 1.0
            0xAC850000 | shape,                  # sw    a1, its shape
            "set",
            call(SET_VIEW), 0x02002021,          # jal   setPrjView; addu a0, s0, zero
            0x26100001, 0x2A02000A,              # s0 += 1; v0 = s0 < 10
            (0x14400000, "view"), 0,             # bnez  v0, view
            "end",
            0xDFBF0020, 0xDFB00018,              # ld    ra, 32(sp); ld s0, 24(sp)
            0xDFA40000, 0xDFA50008,              # ld    a0, 0(sp); ld a1, 8(sp)
            0x08000000 | DRAW >> 2, 0x27BD0030]  # j     grDraw; addiu sp, sp, 48
    at, labels = 0, {}
    for item in code:
        if isinstance(item, str):
            labels[item] = at
        else:
            at += 1
    words = [item for item in code if not isinstance(item, str)]
    return [w[0] | labels[w[1]] - i - 1 & 0xFFFF if isinstance(w, tuple) else w for i, w in enumerate(words)]


def marks():
    """The limits of a rival's mark in move_cockpit200, 320 or 160 to both sides, times the number."""
    return [0x8E830004, 0x3C010010,              # lw    v1, 4(s4): how the screen is split; lui at, 0x10
            0xC4200000 | low(FACTOR),            # lwc1  f0, FACTOR
            0x2C630002, 0x3C024320,              # sltiu v1, v1, 2; lui v0, 160.0
            0x10600002, 0, 0x3C0243A0,           # beqz  v1, over; over the next: lui v0, 320.0
            0x44820800, 0, 0x46000842,           # mtc1  v0, f1; mul.s f1, f1, f0
            0x46000864, 0x44030800,              # cvt.w.s f1, f1; mfc1 v1, f1
            0x8E820078, 0x000210C0, 0x02822821,  # a1 = s4 + 8 * the mark's number
            0x8CA20080,                          # lw    v0, 128(a1)
            0x0062082A, 0x10200002, 0, 0x00601021,  # v0 = min(v0, v1)
            0x00031823,                          # negu  v1, v1
            0x0043082A, 0x10200002, 0, 0x00601021,  # v0 = max(v0, v1)
            0xACA20080,                          # sw    v0, 128(a1)
            0x10000012, 0]                       # b     167eec


def places():
    """Address: (old words, new words), as in tools/rates.py."""
    use = [0x3C010010, 0xC4200000 | low(FACTOR)]  # lui at, 0x10; lwc1 f0, FACTOR
    new = routine()
    return {
        SET_VIEW + 0x13C: ([0, 0, call(0x1183D0), 0], [*use, call(0x1183D0), 0x4600B582]),               # mul.s f22, f22, f0
        0x11A75C: ([0, 0, call(0x1183D0), 0], [use[0], use[1] | 1 << 16, call(0x1183D0), 0x4601BDC2]),  # lwc1 f1; mul.s f23, f23, f1
        # defScreenSet, defScreenSet2, defScreenSet3: Wide squeezes by 1.0 instead of 4/3
        0x14E3FC: ([0x3C033FAA, 0x3463AAAA], [0x3C033F80, 0x34630000]),
        0x14ED44: ([0x3C033FAA, 0x3463AAAA], [0x3C033F80, 0x34630000]),
        0x14F434: ([0x3C023FAA, 0x3442AAAA], [0x3C023F80, 0x34420000]),
        # move_cockpit200: the mark of a rival behind is drawn like the display, which the runner makes narrower; so its place is one of 4:3
        0x167DBC: ([0x46000006, 0x46000803, 0, 0xE7A000B0], [use[0], 0x46000803, use[1] | 1 << 16, 0x46010002]),  # div.s; mul.s f0, f0, f1
        0x167DD4: ([0], [0xE7A000B0]),  # swc1 f0, 176(sp)
        0x167E34: ([0, 0x8E830004, 0x10600003, 0x24020001] + [None] * (len(marks()) - 4), marks()),
        # draw of plcAllow.c: the same for the mark above a rival ahead
        0x163C74: ([0x27A30054], [use[0]]),
        0x163C7C: ([0xC4610000], [0xC7A10054]),  # lwc1 f1, 84(sp)
        0x163C98: ([0xE4600000, 0xC7A10050, 0x46000006], [0xC7A10050, use[1] | 2 << 16, 0x46020842]),  # lwc1 f1; lwc1 f2; mul.s f1, f1, f2
        # mainProc, VSyncBom (the classic mode)
        0x120038: ([call(DRAW)], [call(ROUTINE)]),
        0x20338C: ([call(DRAW)], [call(ROUTINE)]),
        ROUTINE: ([None] * len(new), new),
    }


def table():
    """For the runner's --patches: place 3 counts while the picture is 4:3, place 4 while it is 16:9."""
    return f"3 {FACTOR:x} 4 {NARROW:x}\n4 {FACTOR:x} 4 {WIDE:x}\n"
