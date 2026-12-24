This is the first public build of my independent port of Bomberman Kart (ボンバーマンカート, Hudson Soft, 2001). It needs your own **European PS2 disc image (SLES-51302)**, as `.iso` or as `.bin` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included.

I tested this build with programs that press the buttons, on Linux. **Nobody has played it by hand yet.**

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/bomberman-kart/releases/download/v0.1.0/BombermanKart-Windows-x64.exe), run it and select the disc image. The Easy Setup ZIP contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the AppImage, or extract the tarball and run `BombermanKart/AppRun`.
- **Apple Silicon, macOS 15+:** open the DMG and copy BombermanKart to Applications. The ZIP contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux and macOS need [build tools](https://github.com/PipeKnight/bomberman-kart/blob/v0.1.0/README.md#download-and-play). Windows downloads its tools on first use, about 320 MB. Setup compiles the game on your computer and prepares the first race. That took 6 to 14 minutes in my tests. Keep the disc image available for play.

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

- The eight courses that are open at first, raced over three laps with four players: Joy Park, W-West, Jet Port, D-Island, Jurassic, Haunted, S-Castle and Thebes.
- A whole Grand Prix cup, continued from a saved state before each race, with total result and podium. Items were picked up and used in other races.
- A whole race in widescreen.
- Time Attack, with the record still there after a restart, and a two-player and a four-player Battle Race to their results.
- The classic Bomberman mode: Single, Tag and Tandem Battle with four players to their results, on one stage.

The packages for all three systems are built and checked on GitHub's machines without game data. On Linux I also set the game up from a disc image with the AppImage and started it with every setting that the RecompLauncher profile offers.

The Windows part was tried under Wine: with the Python, compiler and scripts of the Windows package, the game was built from an `.iso`, the raw `.bin` was accepted too, and the window opened with the language selection. The EXE itself does not start in that Wine, so it has only run on GitHub's Windows machine, without a disc.

### Known limits

- Not tested by hand: the picture on a real screen, sound and films, real controllers, the multitap with four real controllers.
- Not tested with a disc: a real Windows PC and a Mac. Starting the game through RecompLauncher is untested too.
- Not played to a result: the Challenge Games and Random Challenge. I only saw them start.
- Not seen: the courses that are locked at first, Auto Save, a loaded ghost.
- In widescreen the race display and the menu text are stretched. The game draws them that way.
- A course or mode I have not played can stutter on first use while something new is compiled. Try 1x if the game is slow.

If something is wrong, please [open an issue](https://github.com/PipeKnight/bomberman-kart/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners, Hudson Soft and Konami, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/bomberman-kart/blob/v0.1.0/README.md) · [Tested routes](https://github.com/PipeKnight/bomberman-kart/blob/v0.1.0/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/bomberman-kart/blob/v0.1.0/docs/ACCEPTANCE.md)
