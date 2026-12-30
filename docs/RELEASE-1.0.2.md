The game can now run at **60 pictures a second** instead of 50. Everything on the course is a fifth faster then, as the karts were made for, and the picture is smoother. It is off at first: press F1, choose "Pictures a second: 60" and start the game again.

### Changes since 1.0.1

- **60 pictures a second:** the European game shows 50, and everything on the course runs about 17% slow there. That comes from the game, not from this port. With 60 the race clock and the time limits still show real seconds, and the music keeps its speed. Memory cards and quick saves work in both. The setting is in the F1 menu and in RecompLauncher, or launch with `--hz 60`.
- 60 needs a fifth more pictures in the same time. If the game gets slow, choose a lower resolution under F1, or go back to 50.
- Lap times at 60 are shorter, because the karts drive faster. The game keeps one ranking for both.
- **The setup shows that it is alive:** its long steps stood still for minutes, which looked like a hang. Now it counts through the translator, the compiler, the unseen race and, on Windows, the download of the build tools.
- **Windows, letters in the folder's name:** letters such as Ł or И in the path of the data folder, also in your user name, could stop the setup. Now any letter works.
- **Started twice:** a second start while the game runs says "The game is already running" and ends. Before, it waited with nothing on the screen until the first game was closed.
- **Linux, a setup that is closed by force** leaves no compiler running any more.

**After the update the first start sets the game up once more,** which takes as long as the first time. Keep the disc image at hand. Your memory card, keys, settings and quick saves stay.

If you come from 1.0.0 or earlier: 1.0.1 fixed a start error on Windows, "[WinError 50] The request is not supported".

### Your disc

The port needs your own **European PS2 disc image of Bomberman Kart (ボンバーマンカート, SLES-51302)**, as `.iso` or as `.bin` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included. I tested with programs that press the buttons, on Linux. **Nobody has played it by hand yet.**

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.2/BombermanKart-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.2/BombermanKart-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.2/BombermanKart-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.2/BombermanKart-Linux-x64.tar.gz) and run `BombermanKart/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.2/BombermanKart-macOS-arm64.dmg) and copy BombermanKart to Applications. The [ZIP](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.2/BombermanKart-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Windows downloads its build tools on first use, about 320 MB, and so does Linux if the system lacks them. Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/bomberman-kart/blob/v1.0.2/README.md#download-and-play). Setup compiles the game on your computer and prepares the first race. That took 6 to 14 minutes in most of my tests, and 26 on a busy server. Keep the disc image available for play.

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

**Widescreen:** launch with `--widescreen` and also choose Screen: Wide in the game's options.

### What I tested

- **The finished files of this version:** the setup from my disc image on Linux up to a race, each setting for RecompLauncher, and the update from 1.0.1 with memory card, keys, settings and a quick save kept. The Windows program ran under Wine: it accepts the right disc, refuses a wrong one and begins to compile.
- **50 and 60:** at 50 the game is the same as before. At 60 the same short drive takes 30 seconds instead of 36, with the race clock right in both, and a test driver finished a whole Grand Prix race over three laps at either rate. I also tried a round of the classic mode and the time limits of four Challenge Games. **Nobody has seen 60 on a screen at full speed yet.**
- **Another resolution while driving,** twice through the F1 menu, at 60 on an NVIDIA card with Vulkan.
- **A setup closed by force** left nothing running and went on at the next start, and **a second start** during a race was refused three times; both with the finished Linux files.
- **The start on Windows,** on Windows Server, with a made-up program in place of the game: the program hands on an input that Windows accepts. The old start program did not, in the same test of my Kaido Racer port. **Nobody has tried the whole way from RecompLauncher into the game on such a PC yet.**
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
- In widescreen the race display and the menu text are stretched. The game draws them that way.
- A course or mode I have not played can stutter on first use while something new is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/bomberman-kart/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners, Hudson Soft and Konami, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/bomberman-kart/blob/v1.0.2/README.md) · [Tested routes](https://github.com/PipeKnight/bomberman-kart/blob/v1.0.2/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/bomberman-kart/blob/v1.0.2/docs/ACCEPTANCE.md)
