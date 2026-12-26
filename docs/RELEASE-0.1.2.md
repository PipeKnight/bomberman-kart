The setup now also works on Linux systems that come without build tools. SteamOS seems to be one, but I could not try a real one. If 0.1.1 already works for you, you do not need this version. The port needs your own **European PS2 disc image of Bomberman Kart (ボンバーマンカート, SLES-51302)**, as `.iso` or as `.bin` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included.

I tested this build with programs that press the buttons, on Linux. **Nobody has played it by hand yet.**

### Changes since 0.1.1

- **SteamOS and other Linux systems without build tools:** the setup stopped at once because Clang was missing. It now downloads the build tools itself: 320 MB once, 1.5 GB in the game's data folder, nothing in the system. Systems that have the tools use their own, as before.
- **When a setup fails:** the newest file in the folder `logs` now says why. On Linux, a start without RecompLauncher also shows a window with the error, and on KDE you can now choose the disc in a window.
- **Little memory:** the setup compiles fewer files at the same time when little memory is free.
- **Ending the setup early:** the unseen game that prepares the first race now ends with the setup. Before, it could go on for minutes.
- **Wrong disc:** the Windows program says which disc it found. Images in other forms, such as `.chd`, get a message that says what to do.

**Coming from 0.1.0 or 0.1.1:** the first start sets the game up once more, so keep the disc image at hand. Your memory card, keys and quick saves lie outside the part that is replaced. I checked that with the update from 0.1.0 to 0.1.1, on Linux.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/bomberman-kart/releases/download/v0.1.2/BombermanKart-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/bomberman-kart/releases/download/v0.1.2/BombermanKart-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/bomberman-kart/releases/download/v0.1.2/BombermanKart-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/bomberman-kart/releases/download/v0.1.2/BombermanKart-Linux-x64.tar.gz) and run `BombermanKart/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/bomberman-kart/releases/download/v0.1.2/BombermanKart-macOS-arm64.dmg) and copy BombermanKart to Applications. The [ZIP](https://github.com/PipeKnight/bomberman-kart/releases/download/v0.1.2/BombermanKart-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Windows downloads its build tools on first use, about 320 MB, and so does Linux if the system lacks them. Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/bomberman-kart/blob/v0.1.2/README.md#download-and-play). Setup compiles the game on your computer and prepares the first race. That took 6 to 14 minutes in most of my tests, and 26 on a busy server. Keep the disc image available for play.

### Controls

| | Keyboard | Controller |
| --- | --- | --- |
| Accelerate, confirm | Space | Cross |
| Brake | B | Square |
| Steer | A and D, or the arrow keys | left stick or D-pad |
| Use an item | left Shift | L1 |
| Reverse | F or E | R1 or Circle |
| Start | Escape | Start |
| Quick menu | F1 | Select and Start together |

The quick menu holds quick saves, picture, resolution, keys and the multitap. For analog triggers, launch with `--controls racing-triggers`.

**Three or four players:** the game expects a multitap. Switch it on in the quick menu, quit and start again, or launch with `--multitap on`. The port takes up to four game controllers then. Leave it off for one or two players.

**Widescreen:** launch with `--widescreen` and also choose Screen: Wide in the game's options.

### What I tested

- **The setup without build tools**, on a Linux server with only the programs of a published SteamOS package list in reach: the whole setup, then a start in a window on an NVIDIA card and from power-on into a Grand Prix race. The build tools came from a copy there. The same download was tried by itself for my Initial D port.
- **A system with its own tools:** nothing was downloaded, and the game drew the same pictures.
- **The Windows program**, under Wine with my disc image: it accepts the right disc, refuses other games and begins to compile.

The game's own code has not changed since 0.1.1. These were played with 0.1.0 or the versions around it:

- The eight courses that are open at first, raced over three laps with four players: Joy Park, W-West, Jet Port, D-Island, Jurassic, Haunted, S-Castle and Thebes.
- A whole Grand Prix cup, continued from a saved state before each race, with total result and podium, and a whole race in widescreen.
- The first type of each of the five Challenge Games, and one Random Challenge of three games up to the podium, with four players.
- Time Attack, with the record still there after a restart, and a two-player and a four-player Battle Race to their results.
- The classic Bomberman mode: Single, Tag and Tandem Battle with four players to their results, on one stage.

**Speed:** with four players and a fast graphics card, four slow processor cores (Core i5-13500, 3.5 GHz) kept full speed up to 4x. Two were enough at 1x, with single late pictures from 2x on.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- **A real SteamOS, its Gaming Mode and AMD Radeon cards are untested.** If it does not work for you there, please send me the newest file from the `logs` folder.
- A data folder with `(`, `)` or an apostrophe in its path can stop the setup. Choose another folder.
- Not tested by hand: the picture on a real screen, sound and films, real controllers, the multitap with four real controllers.
- Not tested with a disc: a real Windows PC and a Mac. The Windows scripts set 0.1.0 up from a disc under Wine and opened the game's window. I have not repeated that with this version.
- I have not started the game through RecompLauncher.
- Not seen: the courses that are locked at first, the other types of the Challenge Games, Auto Save, a loaded ghost.
- Slow graphics cards are not measured. Try 1x if the game is slow.
- In widescreen the race display and the menu text are stretched. The game draws them that way.
- A course or mode I have not played can stutter on first use while something new is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/bomberman-kart/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners, Hudson Soft and Konami, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/bomberman-kart/blob/v0.1.2/README.md) · [Tested routes](https://github.com/PipeKnight/bomberman-kart/blob/v0.1.2/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/bomberman-kart/blob/v0.1.2/docs/ACCEPTANCE.md)
