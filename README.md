# Bomberman Kart Recomp

An independent port of Bomberman Kart (ボンバーマンカート, Hudson Soft, 2001) for PlayStation 2. It compiles the game on
your computer from your own disc and runs it in a window. It works with the European disc `SLES-51302` only.

**There is no release yet.** On Linux whole races, a Grand Prix cup and the classic Bomberman mode have been
finished with scripted controllers and no screen. Nobody has played it by hand, and Windows and macOS are untested. See
[status](docs/STATUS.md) for what has been observed and [acceptance](docs/ACCEPTANCE.md) for what is open.

No game data is included. You need an image of your own disc: `.iso`, or `.bin` with raw CD sectors.

## Playing

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `BombermanKart-Windows-x64.exe`, or the Easy Setup ZIP for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `BombermanKart-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+, Clang, CMake, Ninja, curl, SDL2 development files |
| macOS 15, Apple Silicon | `BombermanKart-macOS-arm64.dmg` | the same, for example `brew install cmake ninja sdl2` and Xcode's command line tools |

Start it and choose your disc image. The first start builds the game, which takes several minutes and about 750 MB. Later
starts go straight to the game. Memory card, keys, quick saves and logs are kept in the data folder:
`%LOCALAPPDATA%\BombermanKartRecomp`, `~/.local/share/BombermanKartRecomp` or
`~/Library/Application Support/BombermanKartRecomp`.

- **F1**, or Select and Start together, opens the menu: quick saves, picture, resolution, keys, multitap, quit.
- **Three or four players** need the multitap switched on, in that menu (from the next start) or with `--multitap on`.
- `--controls racing-triggers` puts accelerator and brake on the triggers and leaves the buttons free.
- `--help` lists every option.

## Developing

```sh
python3 tools/disc.py IMAGE local/game      # identify the disc
python3 tools/symbols.py local/game/SLES_513.02 local/game/functions.txt
awk '{print "0x"$1}' local/game/functions.txt | sort -u > local/game/entries.txt
CXX=clang++-18 python3 tools/build.py --entries local/game/entries.txt  # translate and build the runner
python3 tools/probe.py first-boot --frames 600 --every 60               # run without a window, save pictures
python3 -m unittest discover -s tests
python3 tools/package.py                    # packages for this system, in local/packages
```

For the Windows package see [docs/WINDOWS-PACKAGE.md](docs/WINDOWS-PACKAGE.md).

Images, the boot program, generated code, saves and captures stay under `local/`, outside Git.

## Credits

The runtime is [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp) at a pinned revision plus the
[patch stack](patches/order.txt) shared with my other PS2 ports. Several patches bring later upstream work by
ripsnort, exoteric33, Stilgear and AsuraSerph (MIT) to that revision; each file names its source. Achievements use
[rcheevos](https://github.com/RetroAchievements/rcheevos). MIT licence. No code comes from other Bomberman Kart
recompilation projects.
