This update shortens the black window at the first start and fixes sound and full screen problems on some computers. The port needs your own **European PS2 disc image of Bomberman Kart (ボンバーマンカート, SLES-51302)**, as `.iso` or as `.bin` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included.

I tested this build with programs that press the buttons, on Linux. **Nobody has played it by hand yet.**

### Changes since 0.1.0

- **Shorter wait at the first start:** the setup now also prepares the graphics card. The window then stayed black for about 2 instead of 17 seconds on my busy test computer (Linux, NVIDIA). Other systems and cards are not tested.
- **No sound driver:** the game now also starts on a computer without a usable sound driver, without sound.
- **No sound device:** light scenes such as menus no longer run 3 to 6% too fast.
- **Full screen on Linux:** without a window manager, full screen now shows the whole picture instead of a cut-off part.
- **NVIDIA cards on Linux:** some starts send pictures to the card very slowly. The game now notices this in more cases and takes another way. I have not seen the fault in this game, so I cannot say how fast a race runs after such a change.

**Coming from 0.1.0:** the first start sets the game up once more, so keep the disc image at hand. Your memory card, keys and quick saves stay. I checked this on Linux.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/bomberman-kart/releases/download/v0.1.1/BombermanKart-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/bomberman-kart/releases/download/v0.1.1/BombermanKart-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/bomberman-kart/releases/download/v0.1.1/BombermanKart-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/bomberman-kart/releases/download/v0.1.1/BombermanKart-Linux-x64.tar.gz) and run `BombermanKart/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/bomberman-kart/releases/download/v0.1.1/BombermanKart-macOS-arm64.dmg) and copy BombermanKart to Applications. The [ZIP](https://github.com/PipeKnight/bomberman-kart/releases/download/v0.1.1/BombermanKart-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux and macOS need [build tools](https://github.com/PipeKnight/bomberman-kart/blob/v0.1.1/README.md#download-and-play). Windows downloads its tools on first use, about 320 MB. Setup compiles the game on your computer and prepares the first race. That took 6 to 14 minutes in my tests. Keep the disc image available for play.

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

- **This version against 0.1.0:** the same pictures in a race, with four players on a split screen, in Random Challenge, in a classic match and in a replay, on an NVIDIA card at 1x and 2x.
- **The Linux AppImage:** set up with my disc in an empty folder, then started and driven into a Grand Prix race. Set up over 0.1.0 as well: the memory card, a changed key setting and a quick save stayed exactly as they were, and the quick save loaded.

These were played with 0.1.0 or the versions around it:

- The eight courses that are open at first, raced over three laps with four players: Joy Park, W-West, Jet Port, D-Island, Jurassic, Haunted, S-Castle and Thebes.
- A whole Grand Prix cup, continued from a saved state before each race, with total result and podium, and a whole race in widescreen.
- The first type of each of the five Challenge Games, and one Random Challenge of three games up to the podium, with four players.
- Time Attack, with the record still there after a restart, and a two-player and a four-player Battle Race to their results.
- The classic Bomberman mode: Single, Tag and Tandem Battle with four players to their results, on one stage.

**Speed:** with four players and a fast graphics card, four slow processor cores (Core i5-13500, 3.5 GHz) kept full speed up to 4x. Two were enough at 1x, with single late pictures from 2x on.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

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

[Setup and controls](https://github.com/PipeKnight/bomberman-kart/blob/v0.1.1/README.md) · [Tested routes](https://github.com/PipeKnight/bomberman-kart/blob/v0.1.1/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/bomberman-kart/blob/v0.1.1/docs/ACCEPTANCE.md)
