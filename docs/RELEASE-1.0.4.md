**New on Windows: a start window** with your disc image and the settings. **On every system:** less stutter when something appears for the first time, because the setup now compiles all vector programs it finds in the game.

### Changes since 1.0.3

- **Windows: one window before the game** asks for the disc image, full screen, picture format, resolution, pictures a second, VSync, controls, players and the graphics interface. It remembers your choices. "As set in the F1 menu" leaves a setting to the game's own menu. If you don't want to see it each time, untick "Show this window at every start"; hold Ctrl while you start the program, or start it with `--settings`, and it comes back. Starts from RecompLauncher and with options stay as they were.
- **All vector programs are ready before you drive.** These small programs work out the shapes of the picture. Until now the setup prepared the 81 that one race uses. A course or mode that needed another one could stutter while it was compiled. Now the setup finds them in the game's own program and prepares 139. That makes the setup a little longer.
- **A setup that cannot prepare them goes on.** On a very slow PC, or when the compiler failed in this step, the setup ended and there was no game. Now a slow PC may take as long as it needs. If nothing moves any more, the setup says so and goes on, and the game compiles the rest while it runs.
- **A slow drive holds the game up less.** The disc image is now read beside the game, and ahead of it in films, loading and music.
- **The resolution Auto no longer mistakes compiling for a slow graphics card.** It could go from 2x to 1x for that reason and stay there until you closed the game.
- **The log says what a slow second waited for:** the disc, the graphics card, the sound or the window. That helps me with your reports.

**After the update the first start sets the game up once more,** which takes as long as the first time. Keep the disc image at hand. Your memory card, keys, settings and quick saves stay.

### Your disc

The port needs your own **European PS2 disc image of Bomberman Kart (ボンバーマンカート, SLES-51302)**, as `.iso` or as `.bin` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included. I tested with programs that press the buttons, on Linux. **Nobody has played it by hand yet.**

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.4/BombermanKart-Windows-x64.exe), run it, choose your disc image and the settings, and then a folder for the game's files. The setup needs 2.5 GB free. The [Easy Setup ZIP](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.4/BombermanKart-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.4/BombermanKart-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.4/BombermanKart-Linux-x64.tar.gz) and run `BombermanKart/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.4/BombermanKart-macOS-arm64.dmg) and copy BombermanKart to Applications. The [ZIP](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.4/BombermanKart-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Windows downloads its build tools on first use, about 320 MB, and so does Linux if the system lacks them. Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/bomberman-kart/blob/v1.0.4/README.md#download-and-play). Setup compiles the game on your computer and prepares its vector programs. That took 6 to 14 minutes in most of my tests, and 26 on a busy server. Keep the disc image available for play.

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

**Three or four players:** the game expects a multitap. Switch it on in the quick menu, quit and start again, or launch with `--multitap on`. On Windows it is also in the start window. The port takes up to four game controllers then. Leave it off for one or two players.

**16:9:** F1, Picture format, or launch with `--widescreen`. On Windows it is also in the start window.

### What I tested

- **New in this version, on Linux:** the whole setup from my disc image, which finds and compiles 139 vector programs. Nine drives through the game's modes, most of them short, then compiled nothing more. With a compiler that always fails, the setup goes on.
- **A slow drive,** made up, on Linux: film, menus and the way into the first race gave the same sound and pictures as on a quick one. Film, menus and loading waited 10 seconds for it instead of 27.
- **The start window,** on GitHub's Windows machine with a made-up disc image, used by a program like a player: every setting reaches the game and is kept, wrong images are named, and it can be switched off. **Nobody has used it by hand yet, and I have not tried this version's Windows program with the real disc.** That is how far I got with 1.0.3, under Wine.
- **The finished files of this version, on Linux:** the update from 1.0.3 with memory card, keys and a quick save kept, a start, and each setting for RecompLauncher. The setup in an empty folder without build tools, and a race from power-on in a window, were last tried with 1.0.3.
- **The finished Windows program of 1.0.3, under Wine:** it accepts the right disc and refuses a wrong one. The whole setup beside the program, the move to another drive, and the update of a 1.0.2 installation, which shrank from 1.4 to 0.5 GB. Card, keys and quick save stayed the same each time.
- **At 50 the game is the same as before:** one recorded Grand Prix race gives the same 254 seconds of sound as with 1.0.3, and the 25 pictures recorded for it. The start of a Battle Race and of a Time Attack gives the same 83 pictures as with 1.0.3.
- **The F1 menu while driving,** with 1.0.3, at 60 on an NVIDIA card with Vulkan: resolution, 16:9 and the display settings.
- **The change to the resolution Auto** passed its own test, which needs no game. I have not seen it in the game on a graphics card yet.
- **16:9:** menus, races with one, two and four players, and the change of format while driving. **Nobody has seen it on a real screen yet.**
- **Closing the game while it compiles,** with 1.0.3, on Linux: closed by its window, ended by force and crashed. No compiler was left; before, there were three each time.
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
- If the disc image lies on a slow or sleeping drive, the first read at a new place can still stop picture and sound for a moment.

If something is wrong, please [open an issue](https://github.com/PipeKnight/bomberman-kart/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners, Hudson Soft and Konami, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/bomberman-kart/blob/v1.0.4/README.md) · [Tested routes](https://github.com/PipeKnight/bomberman-kart/blob/v1.0.4/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/bomberman-kart/blob/v1.0.4/docs/ACCEPTANCE.md)
