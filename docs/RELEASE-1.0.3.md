**16:9 without anything stretched:** press F1 and choose "Picture format: 16:9". You see more of the course at both sides, and the race display, the map and the menus keep their shape.

### Changes since 1.0.2

- **16:9:** one line in the F1 menu does it all, also while you drive, and the game remembers it. The game's own option Screen: Wide is not needed any more. It only decides how two players share the screen: one above the other, or side by side. Memory cards and quick saves work in both formats, older ones too.
- **New in the F1 menu: Display settings,** with full screen, window size, VSync, less input lag and the speed in a corner. A change counts at once and is kept. With VSync off the picture may tear. *Less input lag* lets no picture wait to be drawn, so a press shows sooner; it can cost speed on slow PCs. Until you choose, the game runs as before.
- **A chosen window size follows the picture format:** the window changes its shape when you switch between 4:3 and 16:9.
- **What stays 4:3:** the company's film at the start and the classic Bomberman mode, with black at the sides. The title, Kart World and the choice of the language are drawings made for 4:3. Their edges go on mirrored and dark.
- **Windows: the first start asks where the files go.** Until now the build tools and the compiled game went to drive C without asking. I'm sorry about that. A small window now shows how much space is free and suggests a folder beside the program. Everything of the game is in that one folder, so deleting it removes the game. Only a small text file in `%LOCALAPPDATA%` notes where the folder is.
- **Windows: an existing installation can move,** to another drive for example. Hold Shift while you start the program, or start it with `--move`. Memory card, keys, quick saves and logs are copied and compared first, and only then the old folder is deleted. Without that everything stays where it is. `--where` lists where everything is.
- **The game takes less space.** After the setup, whatever only the setup needed is deleted. On Windows about 0.5 GB remain instead of 1.3 GB. On Linux and macOS the compiled game shrinks, and the build tools stay.
- **What that costs on Windows:** if the game has to be compiled again, after an update or because its files were damaged, the program says so first and downloads about 115 MB of build tools again. That needs the internet.
- **Closing the game ends everything.** On Linux and macOS up to three compilers could go on working for a while after the game was closed. On every system a closed game could stay in memory, unseen, until a compiler was done. Both are repaired.
- **A disc image that was cut short,** by a full drive or a broken copy, is refused at once and says how much of it is there. Before, the setup or the game stopped somewhere in the middle.

**After the update the first start sets the game up once more,** which takes as long as the first time. Keep the disc image at hand. Your memory card, keys, settings and quick saves stay.

### Your disc

The port needs your own **European PS2 disc image of Bomberman Kart (ボンバーマンカート, SLES-51302)**, as `.iso` or as `.bin` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included. I tested with programs that press the buttons, on Linux. **Nobody has played it by hand yet.**

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.3/BombermanKart-Windows-x64.exe), run it, select the disc image and choose a folder for the game's files. The setup needs 2.5 GB free. The [Easy Setup ZIP](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.3/BombermanKart-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.3/BombermanKart-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.3/BombermanKart-Linux-x64.tar.gz) and run `BombermanKart/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.3/BombermanKart-macOS-arm64.dmg) and copy BombermanKart to Applications. The [ZIP](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.3/BombermanKart-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Windows downloads its build tools on first use, about 320 MB, and so does Linux if the system lacks them. Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/bomberman-kart/blob/v1.0.3/README.md#download-and-play). Setup compiles the game on your computer and prepares the first race. That took 6 to 14 minutes in most of my tests, and 26 on a busy server. Keep the disc image available for play.

### Controls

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
| Quick menu | F1 | Select and Start together |

The notes of older versions said that R1 and Circle reverse. That was my mistake: they drift, and Triangle reverses.

The quick menu holds quick saves, picture, resolution, keys and the multitap. For analog triggers, launch with `--controls racing-triggers`.

**Three or four players:** the game expects a multitap. Switch it on in the quick menu, quit and start again, or launch with `--multitap on`. The port takes up to four game controllers then. Leave it off for one or two players.

**16:9:** F1, Picture format, or launch with `--widescreen`.

### What I tested

- **The finished files of this version, on Linux:** the setup from my disc image, a race from power-on in a window, each setting for RecompLauncher, and the update from 1.0.2 with memory card, keys and a quick save kept.
- **The finished Windows program, under Wine:** it accepts the right disc and refuses a wrong one. The whole setup beside the program, the move to another drive, and the update of a 1.0.2 installation, which shrank from 1.4 to 0.5 GB. Card, keys and quick save stayed the same each time.
- **At 50 the game is the same as before:** one recorded Grand Prix race gives the same 254 seconds of sound and the same 25 pictures as with 1.0.2.
- **The F1 menu while driving,** at 60 on an NVIDIA card with Vulkan: resolution, 16:9 and the display settings.
- **16:9:** menus, races with one, two and four players, and the change of format while driving. **Nobody has seen it on a real screen yet.**
- **Closing the game while it compiles,** on Linux: closed by its window, ended by force and crashed. No compiler was left; before, there were three each time.
- **60,** with 1.0.2: a test driver finished a whole Grand Prix race over three laps, a round of the classic mode and four Challenge Games. **Nobody has seen 60 on a screen at full speed yet.**
- **A setup closed by force,** with 1.0.2, left nothing running and went on at the next start. **A second start** during a race was refused three times, with this version too.
- **The start on Windows,** with 1.0.2, on Windows Server, with a made-up program in place of the game: the program hands on an input that Windows accepts. The old start program did not, in the same test of my Kaido Racer port. **Nobody has tried the whole way from RecompLauncher into the game on such a PC yet.**
- **The keys,** with 1.0.0, in a race, the pause menu and the main menu, pressed by a program in the game's window.
- **Controllers,** with 1.0.0, as virtual devices: four pads in one race, pads that are lost and come back, and pads that only the community's list knows.
- **The start without a usable graphics card,** with 1.0.0, on Linux.

These were played with 0.1.0 or the versions around it:

- The eight courses that are open at first, raced over three laps with four players: Joy Park, W-West, Jet Port, D-Island, Jurassic, Haunted, S-Castle and Thebes.
- A whole Grand Prix cup, continued from a saved state before each race, with total result and podium, and a whole race in widescreen.
- The first type of each of the five Challenge Games, and one Random Challenge of three games up to the podium, with four players.
- Time Attack, with the record still there after a restart, and a two-player and a four-player Battle Race to their results.
- The classic Bomberman mode: Single, Tag and Tandem Battle with four players to their results, on one stage.

**Speed:** with four players and a fast graphics card, four slow processor cores (Core i5-13500, 3.5 GHz) kept full speed up to 4x. Two were enough at 1x, with single late pictures from 2x on.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- **Not tried at all:** a real Windows PC, a Mac with a disc, a real Steam Deck or SteamOS, and AMD or Intel graphics cards. If it does not work for you there, please send me the newest file from the `logs` folder.
- Not tested by hand: the picture on a real screen, sound and films, real controllers, the multitap with four real controllers.
- I have not started the game through RecompLauncher.
- The game does not pause by itself when the first player's controller is lost. The keyboard works then.
- Not tried at 60: lap records and ghosts.
- Not seen: the courses that are locked at first, the other types of the Challenge Games, Auto Save, a loaded ghost.
- Slow graphics cards are not measured. Try 1x if the game is slow.
- At 16:9, small writing in the menus gets a little ragged, at the resolution 2x as well.
- A course or mode I have not played can stutter on first use while something new is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/bomberman-kart/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners, Hudson Soft and Konami, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/bomberman-kart/blob/v1.0.3/README.md) · [Tested routes](https://github.com/PipeKnight/bomberman-kart/blob/v1.0.3/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/bomberman-kart/blob/v1.0.3/docs/ACCEPTANCE.md)
