**Happy New Year!** 🎄

This is version 1.0.0 of my independent port of Bomberman Kart, one of the New Year releases of all my racing ports. Thank you to everyone who played, sent logs and told me what was broken. Many of the fixes in these games started with your reports.

1.0.0 doesn't mean finished. It's a new starting point, and I'll keep improving the games in the new year. Have a great 2027, and drive carefully, at least outside the game!

The port needs your own **European PS2 disc image of Bomberman Kart (ボンバーマンカート, SLES-51302)**, as `.iso` or as `.bin` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included. I tested this build with programs that press the buttons, on Linux. **Nobody has played it by hand yet.**

### Changes since 0.1.2

- **Better keys for driving:** the arrow keys or W A S D now drive and move through the menus, Space drifts and E uses the item. The table below has the rest. If you have changed keys yourself, your keys stay as they are. If not, the new ones replace the old ones.
- **Controllers that were ignored:** a pad that the port does not know, such as an 8BitDo pad in D-input mode, joins when you press a button on it, also as player 3 or 4. If its buttons are in the wrong places, F1, Change keys, Gamepad buttons swaps them.
- **More controllers with the right buttons:** the community's list SDL_GameControllerDB comes with the game. A pad on it joins at once, also several of the same model.
- **A controller that comes back** after an empty battery or a loose cable belongs to the same player as before. A message says whose controller is gone or back.
- **The players can change controllers:** F1, Change keys, Gamepad buttons, last line "Controllers".
- **Windows, start without a usable graphics card:** a computer with neither Direct3D 12 nor Vulkan, such as one with Intel graphics of 2013, could crash at the start. The game now says over the picture what is missing. The processor draws then, which is too slow to play.
- **How to leave the game:** a short note at the start says that F1 opens the menu, where you can quit.
- **RecompLauncher on Windows:** no empty console window stands beside the game any more. It can still flash up for a moment.
- **Folder names on Linux:** the setup also works in a folder with `(`, `)`, `&` or an apostrophe in its path.
- **Log:** a second that runs too slowly leaves a line that says what the program was waiting for. If the game slows down for you, please send the log.

**Coming from an older version:** the first start sets the game up once more, so keep the disc image at hand. Your memory card, keys and quick saves lie outside the part that is replaced.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.0/BombermanKart-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.0/BombermanKart-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.0/BombermanKart-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.0/BombermanKart-Linux-x64.tar.gz) and run `BombermanKart/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.0/BombermanKart-macOS-arm64.dmg) and copy BombermanKart to Applications. The [ZIP](https://github.com/PipeKnight/bomberman-kart/releases/download/v1.0.0/BombermanKart-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Windows downloads its build tools on first use, about 320 MB, and so does Linux if the system lacks them. Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/bomberman-kart/blob/v1.0.0/README.md#download-and-play). Setup compiles the game on your computer and prepares the first race. That took 6 to 14 minutes in most of my tests, and 26 on a busy server. Keep the disc image available for play.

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

- **The finished files of this version:** the setup from my disc image on Linux up to a race, each setting for RecompLauncher, and the update from 0.1.2 with memory card, keys and a quick save kept. The Windows program ran under Wine: it accepts the right disc, refuses a wrong one and begins to compile.
- **The new keys** in a race, the pause menu and the main menu, pressed by a program in the game's window.
- **Controllers** as virtual devices: four pads in one race, pads that are lost and come back, and pads that only the community's list knows.
- **The start without a usable graphics card,** on Linux.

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
- Not seen: the courses that are locked at first, the other types of the Challenge Games, Auto Save, a loaded ghost.
- Slow graphics cards are not measured. Try 1x if the game is slow.
- In widescreen the race display and the menu text are stretched. The game draws them that way.
- A course or mode I have not played can stutter on first use while something new is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/bomberman-kart/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners, Hudson Soft and Konami, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/bomberman-kart/blob/v1.0.0/README.md) · [Tested routes](https://github.com/PipeKnight/bomberman-kart/blob/v1.0.0/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/bomberman-kart/blob/v1.0.0/docs/ACCEPTANCE.md)
