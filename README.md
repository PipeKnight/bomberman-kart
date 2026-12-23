# Bomberman Kart — static recompilation

An independent early port of Bomberman Kart (Hudson Soft, 2001) for PS2, targeting the
European disc `SLES-51302`. There is no playable release. See [status](docs/STATUS.md)
for what has been observed and [acceptance](docs/ACCEPTANCE.md) for the open checks.

Supply your own disc image. Images, the boot program, generated code, saves and
captures stay under `local/`, outside Git.

## Development build

Requires Python 3.10+, CMake, Ninja, curl, SDL2 development files and Clang with C++20.

```sh
python3 tools/disc.py IMAGE local/game      # identify, convert raw CD sectors if needed
python3 tools/symbols.py local/game/SLES_513.02 local/game/functions.txt
awk '{print "0x"$1}' local/game/functions.txt | sort -u > local/game/entries.txt
CXX=clang++-18 python3 tools/build.py --entries local/game/entries.txt  # translate and build the runner
python3 tools/probe.py first-boot --frames 600 --every 60
```

`probe.py` runs without a window or a player card and stores captures with SHA-256
sums in `local/runs/NAME`. It fails on missing code or an early stop.

## Credits

The runtime is [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp) at a
pinned revision plus the [patch stack](patches/order.txt) shared with my other PS2 ports.
MIT licence. No code comes from other Bomberman Kart recompilation projects.
