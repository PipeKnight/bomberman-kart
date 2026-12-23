# Bomberman Kart — development status

## 2026-12-23 · First milestone: the race starts, no race finished

Headless Linux runner on the project server: software GS, interpreted VU1, no memory
card, scripted controller input. Not playable: nobody has driven it by hand.

### Disc

| Item | Value |
| --- | --- |
| Edition | Europe `SLES-51302`, `VER = 1.01`, `VMODE = PAL`, as planned |
| Image | 498,237,440 bytes, plain 2048-byte sectors, 243,280 sectors, 19 files |
| Image SHA-256 | `dbbe8e35e462ee5bc05dbc59b9b154e37ba5944a846a05d848a50e1de76c4ad7` |
| Boot program | `SLES_513.02`, 5,033,444 bytes, the only EE program file on the disc |
| Program SHA-256 | `39a5a12bde2be9f31588d10345495e6b2c409f9ec944b39aad95f8712986b09f` |
| Modules | `IOPRP250.IMG` and 10 IRX: SIO2MAN, PADMAN, MTAPMAN, MCMAN, MCSERV, LIBSD, MODHSYN, MODMIDI, MODMSIN, MUS |
| Data | `CDDATA0–2.DIG`, `LOGO.DSI`, two `XA/*.VSD` |

The image size is that of a CD, but its sectors are plain, so no conversion was needed.
`tools/disc.py` also converts raw 2352-byte images; that path is untested on a real one.
I did not compare the image with an independent dump database.

The program keeps a DWARF 1 debug section. `tools/symbols.py` lists 3,578 named functions
from 234 source files.

### Translation

| Pass | Instructions | Functions | Entries | Units |
| --- | --- | --- | --- | --- |
| Program only | 257,682 | 2,285 | 28,811 | 66 |
| With the named functions as entries | 339,056 | 4,063 | 32,438 | 85 |

No rejected seeds and no unsupported-instruction stops in either pass. The first pass
stopped at frame 598 on `0x002025F0`, `cardCheck` in `langselect.c`, a task reached only
through a function pointer. The second pass has had no dispatch misses up to frame 5200.

### Observed

[Route](../tests/grand-prix-pal.route), 50 Hz, 640×512 captures:

| Frames | Picture | Hashes |
| --- | --- | --- |
| 660–1020 | Language selection | `language-pal.sha256` |
| 1080–1320 | Hudson logo movie | — |
| 1380–2025 | No-card prompt | `title-pal.sha256` (from 2025) |
| 2250–2520 | 3D attract sequence | `title-pal.sha256` |
| 2655–2880 | Title | `title-pal.sha256` |
| 2920–3680 | Kart World, 1 Player, Grand Prix, character | `menu-pal.sha256` |
| 3700–5200 | Kart, White Bomber cup, Joy Park A, countdown, start | `race-start-pal.sha256` |

After GO the kart accelerates while Cross is held and crosses the start line. Lap 1/3,
position 12. The race segment drew a new picture on each of its 1,520 refreshes.

A second run of the race segment from the same state matched all 31 captures. The other
segments were run once.

### Not observed

- Steering, items, a completed lap or race, results
- Sound: no audio was captured or heard
- Memory card, second controller, other modes, classic Bomberman mode
- A GPU backend, Windows, a real window or controller
- Speed: the server is shared, so no timing was taken

The four segments were run from saved states, not as one cold boot.

### Next

Drive three laps of Joy Park A with scripted steering, using the named player and course
functions to read position and direction, then record the finish and results.

### Other project

[Nanalunar/bomberman-kart-recomp](https://github.com/Nanalunar/bomberman-kart-recomp) has no
README or licence and holds generated code. I reused nothing from it.
