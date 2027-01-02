# Bomberman Kart Recomp

An independent port of Bomberman Kart (ボンバーマンカート, Hudson Soft, 2001) for PlayStation 2. It compiles the game on
your computer from your own disc and runs it in a window. It works with the European disc `SLES-51302` only.

All versions are on the [Releases](https://github.com/PipeKnight/bomberman-kart/releases) page, the newest at the top.
**Nobody has played the port by hand yet**; the table below says what was tested and how.

No game data is included. You need an image of your own disc: `.iso`, or `.bin` with raw CD sectors.

## What works, and what nobody has tested

Everything was tested with programs that press the buttons, on Linux and without a screen.

| | |
| --- | --- |
| Seen working | The eight courses open at first, raced with four players, a Grand Prix cup with podium, menus and races at 16:9, Time Attack with a saved record, Battle Race with two and four players, the classic Bomberman mode with two and four players |
| Setup | From the Linux package of 1.0.4's code with a real disc image. From the AppImage of 1.0.3 also on a system without build tools, up to a race in a window on a graphics card. The Windows program of 1.0.3 under Wine: the whole setup, and the update from 1.0.2. Memory card, keys and quick saves stayed. **The Windows program of 1.0.4 was only tried with a made-up disc** |
| Speed | With four players on a split screen and a fast graphics card, four slow processor cores (Core i5-13500, 3.5 GHz) kept full speed up to 4x. Two were enough at 1x, with single late frames from 2x on. Slow graphics cards have not been measured |
| Not tested by hand | Screen, sound and films, real controllers |
| Not tested with a disc | A real Windows PC and a Mac. There the packages were only built, and tested with a made-up program |
| Challenge Games | The first type of each of the five, played to the result with four controllers |
| Random Challenge | One whole round of three games with four controllers, up to the podium |
| Not seen | The courses that are locked at first, Auto Save, a loaded ghost |

[Status](docs/STATUS.md) names the evidence, [acceptance](docs/ACCEPTANCE.md) what is open, and [launcher features](docs/LAUNCHER.md) what
the RecompLauncher profile covers.

## Download and play

The game needs a graphics card with Direct3D 12 or Vulkan, on a Mac Metal. On Windows, Intel graphics of the 4th Core generation (2013, such as HD
Graphics 4400) and older have neither. There the processor draws the picture from 1.0.0 on, and that is too slow to play.

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `BombermanKart-Windows-x64.exe`, or `BombermanKart-Easy-Setup-Windows-x64.zip` for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `BombermanKart-Linux-x64.AppImage` or `.tar.gz` | Python 3.9+ and curl; the first start downloads the build tools if the system lacks them |
| macOS 15 or later, Apple Silicon | `BombermanKart-macOS-arm64.dmg`, or the `.zip` for RecompLauncher | Xcode's command line tools, which bring Clang and Python (3.9 is enough), and CMake, Ninja and SDL2, for example `brew install cmake ninja sdl2` |

Start it and choose your disc image. The first start builds the game, which took 6 to 14 minutes in most of my tests, 26 on a busy server, and needs about 750 MB, on Windows 2.5 GB.
What only the setup needed is deleted afterwards: about 0.5 GB stay on Windows, and 40 MB plus the build tools on Linux.
A Linux system without Clang, CMake, Ninja and the SDL2 development files, such as SteamOS, downloads 320 MB of build tools into the
data folder. They take 1.5 GB there and change nothing in the system. Later starts go straight to the game. If something fails, the newest
file in the folder `logs` says why.

**The data folder** holds everything of the game: memory card, keys, quick saves, logs, the build tools and the compiled game. Deleting it removes the game.

- **Windows:** a window asks for the disc image and the settings; switched off, it comes back with `--settings` or Ctrl held at the start. The first start also asks for the folder, shows the free space of the drive and suggests `BombermanKartRecomp` beside the program. If you have played an older
  version, its folder stays in use: `%LOCALAPPDATA%\BombermanKartRecomp`. To move it, hold Shift while you start the program, or start it with `--move`. A small file `BombermanKartRecomp.txt`
  in `%LOCALAPPDATA%` only notes the folder, so that a newer program finds it. `--where` lists where everything is. The folder of another of my ports is refused, and so is a place inside it: if that game were moved or deleted later, this one's memory card would go with it.
- **Linux:** `~/.local/share/BombermanKartRecomp`. **macOS:** `~/Library/Application Support/BombermanKartRecomp`. There `BOMBERMAN_KART_DATA` or `--data-dir` names another folder.
- **RecompLauncher** chooses the folder itself.

- **F1**, or Select and Start together, opens the menu: quick saves, picture, resolution, display settings, keys, multitap, pictures a second, quit. A short note at the start says so.
- **Display settings** in F1 holds full screen, window size, VSync, less input lag and the speed in a corner. A change counts at once and is kept in `keys.ini`. With VSync off the picture may tear. If it tears with VSync on too, try *strict*, which the menu offers where it makes a difference: every picture waits its turn, with a little more delay. *Less input lag* lets no picture wait to be drawn; it can cost speed on slow PCs. Until you choose, the game runs as before. `--vsync` and `--size` at the start win over the menu, which then says so.
- **60 pictures a second:** off at first. The European game shows 50, and everything on the course is 17 % slower than the karts were made for. Choose 60 in that menu
  (from the next start) or with `--hz 60`. Clocks and time limits go on showing real seconds, the music keeps its speed, and saves work in both.
- **16:9:** choose "Picture format: 16:9" in that menu, also while driving, or start with `--widescreen`. You see more of the course at both sides, and nothing is
  stretched. The game's own option Screen: Wide is not needed. It only puts two players side by side instead of one above the other. The company's film at the start and the classic mode
  stay 4:3 with black at the sides. Title, Kart World and the choice of the language are drawings in 4:3; their edges go on mirrored and dark.
- **Three or four players** need the multitap switched on, in that menu (from the next start) or with `--multitap on`.
- Controllers are known by their model, many of them through the community's list. One that is not known joins when you press a button on it. If its buttons are in the wrong places, F1, Change keys, Gamepad buttons
  swaps them. If a pad has an X-input mode, that one is always known.
- A controller that comes back after an empty battery or a loose cable belongs to the same player as before. F1, Change keys, Gamepad buttons,
  Controllers lets the players change them.
- **The screen stays awake** while you play. Minimized, or after five minutes without input in the F1 menu, it may go to sleep as usual.
- **On Windows the start window** has full screen, picture format, resolution, pictures a second, VSync, controls, players and the graphics interface. "As set in the F1 menu" leaves a choice to the game's own menu.
- `--controls racing-triggers` puts accelerator and brake on the triggers and leaves the buttons free.
- `--help` lists every option.

| | Keyboard | Controller |
| --- | --- | --- |
| Accelerate | Up or W | Cross, or right stick up |
| Brake | Down or S | Square, or right stick down |
| Steer, move in menus | Left and Right, or A and D | left stick or D-pad |
| Drift; bomb in the classic mode | Space | Circle, also R1 for drifting |
| Use an item | E or left Shift | L1 |
| Reverse | R | Triangle |
| Look back | B | L2 or R2 |
| Change the view | C | Select |
| Confirm | Enter | Cross |
| Go on at "Press Start Button", pause, back in the menus | Escape | Start, and Triangle for back |

These keys are new in 1.0.0. If you have changed keys, your `keys.ini` stays as it is; otherwise the new ones replace the old ones. F1, Change keys changes them.
The game has other button layouts under Option, Controller, Config Buttons; the table is for its Type A.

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
ripsnort, exoteric33, Stilgear and AsuraSerph (MIT) to that revision; each file names its source. Ending the parts of the
setup together with it ([together.py](tools/together.py)) comes from my [WRC 3](https://github.com/PipeKnight/wrc-3) port,
the line for 16:9 in the menu from my Enthusia port,
the start window on Windows ([StartWindow.cs](packaging/StartWindow.cs)) from my WRC II Extreme port,
the rule that Auto resolution waits for the compiler ([auto-compiling.patch](patches/auto-compiling.patch)) from my TOCA Race Driver 3 port (61414bf) by way of WRC II Extreme,
strict VSync ([strict-vsync.patch](patches/strict-vsync.patch)), the resting screen ([screen-awake.patch](patches/screen-awake.patch)), the check of the folder on Windows and the temporary folder of the setup from my engine ps2nr (731d69c, 221f85b, 64fc91c, 5befb5e),
the search for vector programs ([vectors.py](tools/vectors.py)) from Kaido Battle 2 and Tokyo Xtreme Racer Zero,
the driving keys and the note at the start from [WRC: Rally Evolved](https://github.com/PipeKnight/wrc-rally-evolved). Achievements use
[rcheevos](https://github.com/RetroAchievements/rcheevos). MIT licence. No code comes from other Bomberman Kart
recompilation projects.

The build tools for Linux systems without any come from [conda-forge](https://conda-forge.org) and are installed with
[micromamba](https://github.com/mamba-org/mamba). They are downloaded to the player's computer and are not part of this project's files; each
package keeps its own licence. The [list of packages and the way to install them](tools/linux_tools.py) come from my
[WRC: Rally Evolved](https://github.com/PipeKnight/wrc-rally-evolved) and [Initial D](https://github.com/PipeKnight/initial-d-special-stage) ports.

How the graphics chip places smaller texture levels was measured on a console by TellowKrinkle, F0bes and refractionpcsx2
([PCSX2 discussion 5604](https://github.com/PCSX2/pcsx2/discussions/5604)). Only the finding is used, no code.

The button layouts of controllers that SDL does not know come from
[SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) at commit `70f82c2`, unchanged, under the
[zlib licence](third_party/gamecontrollerdb/LICENSE).

The icon is the game's official cover art. It belongs to its owners, Hudson Soft and Konami, and is
[not covered by the MIT licence](packaging/ICON.md).
