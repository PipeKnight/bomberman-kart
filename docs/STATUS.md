# Bomberman Kart — development status

## 2027-01-02 · Small repairs of setup and window, for the version after 1.0.4

- **A minimized window lets the screen sleep,** and so does the F1 menu after five minutes without input ([patch](../patches/screen-awake.patch), from ps2nr, 221f85b and 7a43df3, which tested it on Windows and Linux with a made-up picture). Until now the game kept the screen awake from start to end.
- **Python 3.9 is enough.** The setup used a word that came with Python 3.10. A Mac's own Python is 3.9, so there the setup would have ended after the whole game was compiled. `tests/player_python.py` reads every script of the package for such words, and the
  macOS package now builds and runs its made-up program with Apple's Python.
- **The folder of another port is refused on Windows,** also a place inside it. Tests: `tests/game_folder.ps1`, `tests/windows_folder.py`.
- **Windows PowerShell loads its two modules by name.** On a computer with many modules the tool installer spent 10 to 40 seconds looking for them (measured for ps2nr).
- **Linux: a compiler that answers slowly is not a missing one.** On a very busy computer the setup fetched 320 MB of build tools although the system had its own.

Seen so far: all patches apply to clean sources, the tests without a disc pass on Linux. **Not tried in the game yet.**

## 2027-01-02 · Strict VSync, for the version after 1.0.4

VSync in F1 now goes off, on, strict ([patch](../patches/strict-vsync.patch), from my engine ps2nr, 731d69c). Strict shows every picture in its turn, for a system that tears with "on" as well. The menu offers it only where the two differ.
`--vsync on`, which the start window and RecompLauncher use, has always worked like strict, so nothing changes there. I corrected one line: with VSync switched off from outside, the log would have said that this was ignored.
All patches apply to clean sources, and the test of the settings passes. **Not tried in the game yet,** and nobody knows yet whether it ends such tearing.

## 2027-01-02 · 1.0.4

The changes are described in the next two sections and the [release text](RELEASE-1.0.4.md), the open checks in [ACCEPTANCE](ACCEPTANCE.md). No real disc was tried with the Windows program of this version: the new server has no Wine.

Checked with the finished, signed files of `35b58df`, on Linux, drawn by the processor:

- **The packages** for all three systems hold the files of that commit and nothing else. The Windows program holds nothing compressed. The AppImage takes the real disc and refuses another file.
- **Over 1.0.3:** the setup took 12 minutes, made 139 vector programs and deleted the former build; asked again, it was done in a second. The memory card, `keys.ini` with a changed key, and a quick save stayed the same byte for
  byte, the game starts, and the quick save of 1.0.2 loads.
- **RecompLauncher's part:** the setup step and a start with every setting of the profile. Three kinds of second start during a game were refused.

## 2027-01-01 · A start window with settings on Windows (for 1.0.4)

Started without options, the Windows program now shows one window instead of the choice of a file: disc image, full screen, picture format, resolution, pictures a second, VSync, controls, players and
graphics interface. It remembers them in `start.txt` in the game's folder. "As set in the F1 menu" gives no option, so the choice in the game's menu counts. The window can be switched off; `--settings` or
Ctrl held at the start brings it back. An image that is not there or is another game is named in the window, which stays open. Starts with options, and so those from RecompLauncher, never show it.

- **From my WRC II Extreme port** (e14a55c): `packaging/StartWindow.cs`, with one change, because this game also takes `.bin` images. 16:9, 50 or 60 and the multitap are this game's own additions.
- **Left out:** the steering wheel and the resolution with fewer threads, which I never tried in this game.
- **Tests:** `tests/windows_folder.py` uses the window as a player would, with a made-up disc, and `tests/test_tools.py` checks that the program knows every option the window can give.
- **Not tried yet:** the window by hand, and with the real disc.
- **Auto in this window waits for the compiler** ([patch](../patches/auto-compiling.patch)). While vector programs were compiled, the game was slow, and Auto took that for a slow graphics card and stayed at 1x. Its test
  without game data, `ps2autoscaletest`, is part of the package check. The limit it uses was measured in TOCA Race Driver 3, not in this game.

## 2027-01-01 · Every vector program before the first drive, and a setup that goes on (for 1.0.4)

After a player's report about another of my ports I looked for the same faults here. Only one edition of the disc is accepted, so no edition was left out.

- **The setup prepared 81 programs,** those of its unseen race. The boot program holds one module of vector code, and `tools/vectors.py` now finds 144 places in it where a program can start. They are 139
  different programs. The setup compiles them all (`PS2_VU_PREPARE`, [patch](../patches/vu1-prepare-programs.patch)).
- **Tried with the real disc on Linux, drawn by the processor:** the setup's step compiled 139, and its race over 7,000 pictures added none. With these the way into the first race, Tag Battle and Tandem Battle
  compiled nothing.
- **A gap in the search, found here:** the first form missed 11 programs of the first race. The code puts a place as a number into a register and jumps there. Now these places are found too.
- **Not covered:** the other modes with the new set. On 28 December they compiled nothing with the 81 either.
- **A failed preparation ended the setup,** so a computer that is too slow got no game. Now the setup says so and goes on, if the game draws a picture. With a real compiler step that always fails the
  setup went on. At first that took 56 minutes, because the race went on without programs; now the race ends as soon as the runner gives up.
- **A slow computer may take as long as it needs** for this step, as long as something moves. Only after 30 minutes without a new picture, program or line in the log does the setup go on without the rest.
  Before, the whole step had an hour and then ended the setup. Tested with a made-up game on a made-up clock. Cut off after one minute with the real game, the setup went on with the 50 programs finished so
  far and left nothing running; the next drive loaded them and compiled the others it needed.
- **The log of a slow second** names what it waited for ([patch](../patches/slow-second-parts.patch)).
- **The disc is read beside the game** ([patch](../patches/disc-beside.patch), from my engine ps2nr, dfd8b2b). Until now the image was read on the game's own thread, so a slow disc stopped picture and sound.
  Now a thread of its own reads it, and stays ahead in films, loading and music. The game sees the same as before and waits only if the bytes are still not there. Its test without game data is part of the
  package check, also as on a busy computer.
- **Tried on 2 January 2027 with the real disc, drawn by the processor,** with the Linux package of `0dbb541`. An earlier form had hung the film at the start, so this was looked at first:
  - Film to its end and the way into the first race, without the reader, with it, and with it on a slow disk (every fifth read 700 ms longer): the same sound, the same number of cycles and the same pictures
    (49 of the film's part, 9 of the longer way).
  - In a window on a slow disk, film, menus and loading up to just before the race: the same as without the reader, and the recording of that drive repeats. In the slow seconds the game waited 9.9 seconds for
    the disk instead of 27.1. The first read at a new place still waits, up to 0.7 seconds here.
- **The setup of that package** took 12 minutes with four busy threads and made 139 vector programs; its unseen race added none.
- **At 50 as in 1.0.3:** the recorded Grand Prix race gives the same 254 seconds of sound and the same number of cycles as 1.0.3, and the 25 pictures of `tests/grand-prix-cold-boot-software.sha256`. It compiled nothing.
- **The other modes with these programs,** recorded inputs, short looks and no whole races: Speed Race, Battle Race and Football (Challenge Games) with four players, Random Challenge, Time Attack and a second race with
  four players. All 139 programs were loaded and none was compiled. I looked at the pictures. In Speed Race, Football, Random Challenge and the second race all pictures that had been recorded before are the same. Battle Race
  and Time Attack go another way than in their recordings of 23 December, but with the public 1.0.3 they give the same 34 and 49 pictures as with this version. (The last picture of Time Attack is missing: the run with 1.0.3 met its time limit.)
- **A check for a real PC** is ready: `tests/pc_check.py`, from my port of Racing Battle. Without questions it tries another game's disc, the whole setup, a race at 60 with the F1 menu used while driving and a second start, in at most
  15 minutes, and then deletes everything. It has not run with the game yet. GitHub's Windows machine tries it with made-up programs in every package build.

## 2026-12-31 · 1.0.3: the finished files

[Version 1.0.3](https://github.com/PipeKnight/bomberman-kart/releases/tag/v1.0.3) was published on 31 December 2026 from `218e5d4`. I downloaded the public files once more: they are the ones
checked here, and the public checksums are right.

The signed packages of `218e5d4` ([build](https://github.com/PipeKnight/bomberman-kart/actions/runs/52976289223)). Tried here on Linux with my disc image:

- **The packages** for all three systems hold the files of that commit and nothing else. The Windows program holds nothing compressed.
- **At 50 as before:** one whole recorded Grand Prix race with the programs that the finished files of 1.0.2 and 1.0.3 built. 254 seconds of sound are the same byte for byte, so are 25 pictures. The number of cycles
  differs by one in 105,578 million. At 60 the sound and the number of cycles are those of 1.0.2 as well.
- **Setup in an empty home folder without build tools,** then a race at 60 from power-on, in a window on an NVIDIA card with Vulkan. Changed in the F1 menu while driving: resolution to 2x and 3x, 16:9, VSync, less input lag and
  show speed; `keys.ini` kept them all. Three kinds of second start were refused. The computer was too busy for full speed, about 11 pictures a second.
- **Over 1.0.2:** no tools fetched, the former build deleted. The memory card, `keys.ini` with a changed key and changed settings, and a quick save stayed the same byte for byte. The record is still in the ranking, and the quick
  save of 1.0.2 loads. This start was drawn by the processor.
- **RecompLauncher's part:** the setup step and a start with every setting of the profile, VSync and 16:9 included, with the software renderer.
- **The Windows EXE under Wine:** takes the `.iso` and a `.bin` with raw sectors and refuses another game. The whole setup beside the program, a second start that only looked, and the move to another drive with card and quick save.
- **The same EXE over an installation of 1.0.2** in `%LOCALAPPDATA%`: it stays there and shrinks from 1,387 to 504 MB. Card, keys and quick save stay the same, and the game starts with them.
- **Seen once:** `--where` hung under Wine before the program printed anything. 16 more starts were fine, and one of them showed an error of Wine's own connection. Probably Wine's fault, not proven.

Not tried: a real Windows PC or a Mac with the disc, a Steam Deck, AMD and Intel cards, 60 at full speed on a screen.

## 2026-12-31 · Three more repairs for 1.0.3

- **No compiler goes on after the game is closed.** Until now up to three kept working on Linux and macOS until their work was done, however the game ended. Tried on Linux with the real game while it compiled: closed by its
  window, ended by force and crashed. Before, three were left each time; now none, with WebGPU and with SDL. A closed window also ends the game at once on every system, without waiting for a translation. From my engine
  ps2nr (ad607f9, 1c886f8), as in my WRC II Extreme port ([stop-compilers.patch](../patches/stop-compilers.patch)).
- **A chosen window size follows the picture format,** also at the next start. A window pulled to another size by hand stays. From my Kaido Battle 2 port ([window-size-format.patch](../patches/window-size-format.patch)).
- **The clean-up after the setup** also deletes temporary folders that a compiler left when it was closed by force.
- **The places of smaller texture levels** that the graphics chip works out itself, from my Tokyo Xtreme Racer ports ([mip-addresses.patch](../patches/mip-addresses.patch)). It changes nothing in this game, which never uses smaller
  levels and never asks for this: none of about 89 million textured shapes in the start, the menus, seven courses, a race with four players and the classic mode. 52 pictures with and without it are the same bit for bit.

Not tried: these on a real Windows PC or a Mac with the disc.

## 2026-12-31 · Display settings in the F1 menu, for 1.0.3

- **A page "Display settings"** in the place of the line "Full screen": full screen, window size, VSync, less input lag, show speed. `keys.ini` keeps the choices. `PS2_WINDOW_SIZE`, `PS2_PRESENT_MODE` and `PS2_PICTURE_QUEUE` win over them, and the page then says so. RecompLauncher has a VSync setting. From my Battle Gear 3 port (4221b12), fitted to this game's longer menu.
- **Less input lag** lets no finished list of drawing work wait for the drawing thread; before, up to two could. It is off at first. How much sooner a press shows was not measured with this game.
- **Seen with real keys** in a window, in a race: through SDL with the software renderer, and through WebGPU with Vulkan drawn by the processor. Every line changed and was there again at the next start, the window took the new size at once, and settings from outside won and stayed locked. With less input lag on, quick save, quick load, full screen on and off and the menu went on without a hang.
- **A fault of the page is repaired here:** `PS2_PICTURE_QUEUE` lost against a saved "less input lag".
- **The check of `recomplauncher.json`** goes on while recomplauncher.com is down, and the tools for the AppImage come from releases that stay as they are. The finished AppImage is unpacked and compared with the files it was made from. From my Rumble Racing port (83eadb8, 6940504, 1fc59b5).

Not tried: the page on a graphics card with this game, on a real Windows PC or on a Mac.

## 2026-12-30 · 16:9 for 1.0.3

The game's own Wide squeezes the race for a 16:9 television and stretches everything else. Now one number in unused memory makes every 3D view wider ([wide.py](../tools/wide.py)), and the
runner draws what the main processor draws flat a quarter narrower ([flat-shapes.patch](../patches/flat-shapes.patch)). Tried on Linux with the software renderer:

- **4:3 is as before:** 58 pictures of the menus, a race and a race with four players are the same bit for bit as with 1.0.2.
- **16:9:** menus from the choice of the language to the start of a race, a race, and a race with four players. The marks of the rivals stand where they stand at 4:3. The classic mode draws the
  same at both and is shown at 4:3.
- **In a window:** the format was changed three times while driving; the window took the shape. The next start remembered it. Loaded: quick saves of older versions, one of them with the game's
  Wide, and one made at 16:9 while 4:3 was chosen.
- **Two players:** a Battle Race and Burst Football, one view above the other, and the same race side by side. For that I
  set the value of the game's option Screen: Wide in memory; I did not choose it in the menu. Both players drove the same way in all four runs of the race. The mark above the other player's kart shows for a few seconds after the kart comes into view, at 4:3 too. At 16:9 a kart can come into view earlier, and then its mark goes earlier.
- **On an NVIDIA card** with Vulkan, at 1x, in a window: the change of the format while driving, four players, a menu, the quick saves from above, and the classic mode, which stays 4:3 with black sides.
- **At 2x** on the same card: a race, a menu and the title keep their shape. Small writing in the menus is sharper than at 1x, but just as uneven.

Not seen yet: 16:9 at 4x, and with Direct3D 12 or Metal.

## 2026-12-30 · Choice of the folder and less space, for 1.0.3

From my The Fast and the Furious port ([GameFolder.cs](../packaging/GameFolder.cs), [tidy.py](../tools/tidy.py)), with additions of Rumble Racing and Racing Battle.

- **Less space:** a whole setup on Linux with the real disc left 39 MB of the build. A second start cleaned nothing more. With no vector program prepared, a drive compiled its programs again and gave
  10 of 10 pictures as before. An installation of 1.0.2 made by the Windows program shrank from 1,323 to 439 MB; measured on Linux, on its files.
- **An update deletes former builds,** also one whose setup broke off. A deleted plain copy of a raw disc image is made again without a new build.
- **A build that was broken off goes on** where it stopped, also when CMake runs from another place by now. On Windows that is so in every folder with square brackets in its path. From my Rumble
  Racing port (559d0dd), which proved it on Linux, under Wine and on GitHub's Windows; not yet tried with this game.
- **On GitHub's Windows,** without game data: the choice of the folder, the move, the clean-up of the real build tools, and their new download ([windows_folder.py](../tests/windows_folder.py),
  [windows_first_setup.py](../tests/windows_first_setup.py)).
- **The finished Windows program with the real disc,** under Wine, in a folder `New place [2] Ł И`: the setup beside the program and the clean-up left 439 MB, and the second start only looked. Moved to another
  drive and back, with a memory card, keys and a quick save, every file was the same. The game started in both places without a new setup and found the card. The program accepts this disc and refuses another game's.

Not tried: a real Windows PC with the disc, the window for the choice with the finished program, and an update from 1.0.2 with it.

## 2026-12-30 · Letters in the folder's name stopped the setup on Windows

Python reads and prints in the old code page of Windows, and the translator names its files in UTF-8. So some letters in the path of the data folder, such as a user's name,
stopped the setup: every letter that the code page lacks, and also some that it has. Now every part of the setup uses UTF-8, after `0f781df` of my Rumble Racing port, where the
fault and the fix were seen on GitHub's Windows. The package check works in a folder with such letters.

## 2026-12-30 · 1.0.2: the finished files

[Version 1.0.2](https://github.com/PipeKnight/bomberman-kart/releases/tag/v1.0.2) was published on 31 December 2026 from `1b3081b`. I downloaded the six public packages once more: they are the
ones checked here, and the public checksums are right.

**The published packages, of `1b3081b`:** the game's sources are the same byte for byte as in the first ones of `c49976a`. Only the start in UTF-8, the release date and the signature of the Mac app differ. So these were
done again:

- **The Windows EXE under Wine, the whole setup** in a folder `José Ł Ж`, and a start: passed. The EXE of `c49976a` fails there. It takes the disc image as `.iso` and `.bin` and refuses another one.
- **On Linux** a new setup and the update from 1.0.1, both started in a window on an NVIDIA card. Memory card, keys and quick save stayed the same byte for byte, and the old quick save loads.
- **Known, not new:** under Wine, a start from the command line fails if its output goes to a file. The EXE before does the same.

**The first packages,** of `c49976a`; drives, sound, resolution and the settings of the launcher were checked with these only. Built on GitHub's machines, tried here on Linux with my disc image:

- **Against the published 1.0.1:** in the packages for all three systems only the files changed for this version differ, with what follows from them (version, start programs,
  signature of the app).
- **At 50 as before:** one whole recorded Grand Prix race with the programs that the finished files of 1.0.1 and 1.0.2 built. 254 seconds of sound are the same byte for byte,
  so are 25 pictures. The number of cycles differs by one in 105,578 million.
- **At 60:** the test driver finished a whole race over three laps with twelve karts, and the game went on to its menu; the same at 50. The *recorded* race leaves the road at 60.
  That is the recording, not the game: its button presses are tied to pictures, and 47 of 6,000 reach the game one picture earlier or later than at 50, after which it steers from
  another place. The game skips no step, and a moved stick takes as many pictures to arrive at 60 as at 50.
- **Setup in an empty home folder without build tools:** 528 seconds. Before that it was closed by force twice, while it built the translator and while it compiled the game: nothing
  was left running, and the next start went on.
- **A race at 60 in a window** on an NVIDIA card, from power-on. The resolution was changed in the F1 menu from 1x to 2x and to 3x while driving. Three kinds of second start during
  the race were refused. The computer was too busy for full speed.
- **Over 1.0.1:** 152 seconds, no tools fetched. The memory card, `keys.ini` with a changed key and changed settings, and a quick save stayed the same byte for byte. The record is
  still in the ranking, and the quick save of 1.0.1 loads.
- **RecompLauncher's part:** the setup step and a start with every setting of the profile, the new one for 60 included, with the software renderer.
- **The Windows EXE under Wine:** takes the `.iso` and a `.bin` with raw sectors, refuses two other games and a file that is no disc, builds the translator, translates the game and
  compiles; stopped at 47 of 173.

Not tried: the shown progress of the download on a Windows PC, the start from RecompLauncher there, a Mac with a disc, a Steam Deck, AMD and Intel cards, 60 at full speed on a screen.

## 2026-12-29 · The setup in 1.0.2: progress, closing by force, a second start

- **Progress** in every long step, after my Initial D port (`ebf8d96`, `7733ea5`) and R: Racing Evolution port: the translator, each compile step once five seconds passed without
  news, the unseen race with its picture number and the finished vector programs, the seconds of the graphics card step, and on Windows the megabytes of the build tools. In a
  setup with two compile jobs on a busy server the longest pause was 15 seconds. The Windows part is only read, not run.
- **Closed by force** ([together.py](../tools/together.py) from my WRC port, `e7a758f`): the packaged setup was ended while it compiled (11 processes) and during the unseen race
  (5 processes). Three seconds later none was left, and the next start went on and finished. That was still with the version before (`be6dc9b`); what `e7a758f` adds, a
  build that ends by a broken pipe, has a test.
- **A second start** while the game runs is refused with a message. Until now it waited for the end of the first game with nothing on the screen, because the start program keeps the
  setup's lock while the game is played. If only the start program was ended and the game goes on, the lock beside the memory card tells (after my TOCA ports, `8f30352`): a
  second game would have had no card. A start during another setup waits and says so. Tried with the real game: three kinds of second start and one after the start
  program was ended, all refused within 1.3 seconds; a start after the end of the game has its card.
- **An unknown boot program** is translated as it is, without the choice of 60; before, the setup stopped. The package check with its tiny made-up program found that. The program of
  the European disc is known by its SHA-256 and has to fit.

## 2026-12-29 · Arithmetic to the last bit: right, but left out for now

The two demonstrations behind the title are recorded button presses. With this port they leave the road, because the console's multiplier, divider and root are off by one in
the last place in their own way, and small differences add up. Patches from my R: Racing Evolution and Tourist Trophy ports do these like the console. With them both
demonstrations stay on the road to their end, and a faster form of the patches gives the same position bit for bit in 2,471 and 2,479 pictures.

They cost too much for a race, though. Million instructions a picture, whole program without drawing, 1,000 pictures each, no compiler running:

| | 1.0.0 | first form | faster form |
| --- | --- | --- | --- |
| Race | 122.2 | 136.5 | 129.9 (+6.3 %) |
| Race with four players | 120.6 | 131.6 | 126.5 (+4.9 %) |

About 0.7 of the faster form's numbers is a table that is filled once at the start. My limit is about 2 %, so the next version keeps the old arithmetic. In a race that somebody
drives, nothing is known to go wrong because of it.

## 2026-12-29 · 60 pictures a second, for the next version

The European game shows 50 pictures a second and takes one step for each. A kart moves by a sixtieth of a second in every step, as it was made for 60, but the clocks add
a fiftieth. So the clocks are right, and everything on the course is 17 % slow. The setting shows 60 and lets the clocks follow. It is off at first.

[rates.py](../tools/rates.py) changes 32 places in the program before the translation: they read their number from memory instead of holding it. `rate-choice.patch` lets the
runner write the numbers of the chosen rate there. The picture keeps the European game's lines. The build for these tests also held arithmetic patches that are not finished.

Tested on Linux with scripted controllers, without the sound of a real card and mostly without a window:

- **At 50 nothing changes:** the same kart positions in 1,800 of 1,800 pictures of a race and in 140 of 140 of a classic round, and the same 36 captured pictures, as with a
  build without the setting.
- **At 60 the drive is the same,** picture for picture, in 30.0 seconds instead of 36.0. The race clock runs at 0.9999 of real time in both.
- **Music** keeps its speed: no shift between the two.
- **Time limits:** a classic round takes 180 real seconds in both. In Touch Bomb, Survival Kart, Bomber Sumo and Jump Bomb the limit is 3:40 at 50 and 3:00 at 60, as the makers
  planned it for the two kinds of television.
- **Saves:** a quick save from either rate goes on at the other, with the clock at the new rate. A memory card written at one rate reads at the other. In the classic mode the
  remaining time is kept in pictures, so it shows other seconds after such a change.
- **The F1 menu** has the line "Pictures a second". 60 chosen there is written into `keys.ini` and used from the next start.

Not tested: 60 on a screen at full speed, lap records and ghosts at 60.

## 2026-12-29 · 1.0.1: the finished files

[Version 1.0.1](https://github.com/PipeKnight/bomberman-kart/releases/tag/v1.0.1) was published from `8ee312e` ([build](https://github.com/PipeKnight/bomberman-kart/actions/runs/52483725385)).
I downloaded the eight public files once more: they are the ones checked here.

The packages of `8ee312e`, built on GitHub's machines. Tried here on Linux with my disc image:

- **Against the published 1.0.0:** inside the Windows, Linux and macOS packages only the version, the three tools with the input fix and one line of `gpu.cpp` differ, with what
  follows from them (start programs, signature of the app).
- **Sound and pictures:** one whole recorded Grand Prix race with the programs that the finished files of 1.0.0 and 1.0.1 built. 254 seconds of sound are the same byte for byte,
  so are 25 pictures and the number of cycles. 1.0.0 against itself gave the same result.
- **Setup in an empty home folder without build tools:** 500 seconds. From power-on into the first Grand Prix race on an NVIDIA card. While driving, the resolution was changed
  in the F1 menu from 1x to 2x and to 3x; the race went on each time.
- **Over 1.0.0:** 680 seconds, no tools fetched. The memory card, `keys.ini` with a changed key and changed settings, and a quick save stayed the same byte for byte. The record is
  still in the ranking, and the quick save of 1.0.0 loads.
- **RecompLauncher's part:** the setup step and a start with every setting of the profile, with the software renderer.
- **The Windows EXE under Wine:** takes the `.iso` and a `.bin` with raw sectors, refuses two other games and a file that is no disc, and begins to compile.

`gpu.cpp`: with Direct3D 12 and Microsoft's older compiler FXC, the start no longer prepares the shaders of resolutions that are not in use. None of these runs used Direct3D, so this
line is not tried. Also not tried: the start from RecompLauncher on a Windows PC, a Mac with a disc, a Steam Deck, AMD and Intel cards.

## 2026-12-29 · 1.0.1: the game did not start on some Windows PCs

"[WinError 50] The request is not supported": RecompLauncher starts the finished game with `--direct`. My program then closes its own empty console, but the
number of that console's input stayed behind and went on to Python. Python copies the input for every program whose output it redirects, and Windows refuses a
number that no longer belongs to an input. Players reported it for two of my other ports; the setup had finished there. This game has the same start program.

Now the program hands on an empty input, and every start in the tools names one as well. Taken from my Kaido Racer port (`4139e38` and `1a6b027`), where the
cause was found on GitHub's Windows Server 2022 and 2025. With each build of the packages, without game data:

- [windows_launcher.py](../tests/windows_launcher.py) compiles the real start program and starts it in four ways, with and without a console of its own.
- Another test gives the four kinds of start in the tools an input that cannot be copied. On other systems a test reads the source of all packaged tools for
  starts that forget to name one.

The whole way from RecompLauncher into the game was not run on such a PC. The game itself has not changed, but the setup runs once more after the update.

## 2026-12-28 · After the setup no vector program is left to compile

The setup of 1.0.0 prepares 81 vector programs. I counted the ones the game still had to compile in the first drive of every kind, each from
power-on or from a saved state, with the finished 1.0.0 build and a fresh copy of its programs: **none**.

- **Seen in the pictures of these runs:** a Grand Prix race; Speed Race, Battle Race, Time Attack and Random Challenge with one and with two
  players; the five Challenge Games with two players (Burst Football, Touch Bomb, Survival Kart, Bomber Sumo, Jump Bomb); a four-player race on a
  split screen; a classic match; the demonstrations behind the title.
- **Control:** with one of the 81 taken away the same count reported six new ones, so it does notice a missing program.
- **Not covered:** every course and every character in each of these, Tag Battle and Tandem Battle in this count.

## 2026-12-28 · 1.0.0: the finished files

The packages of `33b159f`, built on GitHub's machines. Their own checks passed on Windows, Linux and macOS. Tried here on Linux with my disc image:

- **Setup in an empty home folder without build tools:** 7 minutes. From power-on into the first Grand Prix race with the new keys, on an NVIDIA card: Up drives, Left steers,
  Escape pauses and goes on.
- **Over the published 0.1.2:** 10 minutes, no tools fetched. The memory card, `keys.ini` with a changed key and a quick save stayed the same byte for byte. The ranking
  shows the same picture, and the quick save of 0.1.2 loads. With the old default keys the new ones are written into `keys.ini`.
- **RecompLauncher's part:** the setup step and a start with every setting of the profile, with the software renderer.
- **A raw CD dump** (`.bin`, Mode 2/2352, one track), with and without its `.cue` beside it: accepted, the converted image is the same as my `.iso`, and the game starts from it.
  A `.cue` chosen instead of the `.bin` is refused with a message. I made the dump from my own image. That image is a rebuilt one, not a copy of the original CD, so an original
  is not tried. The setup looks only at the disc's serial.
- **The Windows EXE under Wine:** takes the `.iso` and the `.bin`, refuses two other games and a file that is no disc, and begins to compile.

Not tried: a Windows PC, a Mac with a disc, a Steam Deck, AMD and Intel cards, real controllers.

## 2026-12-27 · Driving keys, a note at the start, a log line for slow seconds

The next version is 1.0.0. The number 0.1.3 was never published.

**Keys.** Until now the arrow keys only steered and moved in the menus, and Space or Enter accelerated. The arrow keys or W A S D now drive and move
through the menus, as in my WRC: Rally Evolved port, where [driving-keys.patch](../patches/driving-keys.patch) comes from (`19a9c44`). The keys
for the other buttons are this game's own; the README has the table. Three findings made the choice:

- Right stick up accelerates and right stick down brakes, and only the race reads it (`plPadInterrupt`). In the menus and the classic mode it does nothing.
  So Up can be D-pad up and right stick up together: the same pictures as with Cross in a race, and one step in a menu.
- The game's own page (Option, Controller, Config Buttons) says that Circle and R1 drift and that Triangle reverses. The notes of the published versions
  said that R1 and Circle reverse. That was wrong.
- Escape is Start and Triangle together. It pauses and resumes a race and goes back in the menus. In the first list after the title it opens Kart World,
  as Start does. "Press Start Button" needs Escape too, Enter is Cross.

A `keys.ini` with the old default keys is renewed once. One with a changed key stays as it is.

**Note.** [start-hint.patch](../patches/start-hint.patch), from the same port, says "F1: menu and quit" for five seconds. This game shows nothing
at first, and the note was over before there was a picture. It now waits for the first one.

**Log.** [slow-seconds.patch](../patches/slow-seconds.patch), from my Enthusia port (`72d2637`) in the form of Kaido Battle 2, writes a line for each second
that runs too slowly: how busy the processor was, and how long the program waited for the graphics card.

Tried on Linux with real key presses in the game's window. The server was busy, so the game ran at about ten pictures a second:

- **Race:** Up drives, Left and Right steer, Space drifts, E fires the item, B looks back, C changes the view, S brakes. Escape pauses and resumes. W and S move in the
  pause menu, Enter chooses. F1 opens the quick menu.
- **Menus:** Escape leaves the title, S goes down the list, Enter opens the options.
- **The three files:** old default keys become the new ones, a file with one changed key stays the same byte for byte, and a new file has the new keys.
- **The note:** from power-on at two window sizes, a picture every 0.7 seconds. It came with the first picture, about 10 seconds of game time in, stayed for
  five seconds and was gone when the language menu stood still.
- **Pictures:** eleven of a race are the same with and without the three patches, on the graphics card. This and the key presses were done just before the
  note learned to wait; nothing else has changed since.
- `ps2padtest`: 199 and 201 checks for the two layouts, 22 for wheels, 154 with the community's list, none failed.

**A sound fault of my Tourist Trophy port is not in this game.** There engine sounds started again and again on new voices. Here 40 seconds of a race had 1,150 starts, none
again on the same voice within 50 ms. One sound comes in close pairs, on an even beat of 0.195 seconds, and is switched off each time: that is the music.

## 2026-12-27 · A computer without a usable graphics card

On Windows computers whose graphics chip has neither Direct3D 12 nor Vulkan, only Microsoft's Basic Render Driver is left, a graphics card that a
program only plays. A player of my Enthusia port with an Intel HD Graphics of 2013 saw the game crash at the start with it. This port chose
its card in the same way. [no-software-card.patch](../patches/no-software-card.patch) from there (`1cda224`, with `e49ca32`) passes over such a card.
The runner's own software renderer draws, and a note over the picture names the cause for 12 seconds. The setup says it too. In the
first form the note never went away. The one used now is my Wangan Midnight port's correction (`8f391f6`). The crash itself was
not reproduced, there or here.

Tried on Linux, in a window, from the start of a race:

- **No driver, a software driver (lavapipe), the same asked for by name, and with a controller plugged in at the same time:** each start ran to its
  end with the note, and drew the same picture as the software renderer chosen by hand.
- **`PS2_GPU_SOFTWARE_ADAPTER=1`:** the runner takes the software driver as before.
- **How long the note stays:** without a driver, a picture every 2 seconds for 44 seconds. In the first form it was there to the end, now it is gone at
  second 12.
- **Before the correction of the note, a real card (NVIDIA):** used as before, nine pictures the same as without the patch, no note.
- `tools/check_package.py` now also starts the runner without choosing an API, as a player does. Passed on Linux without a driver. For Windows and macOS
  the next build of the packages has to show it.

The setup prepares the graphics card in a window without a screen. SDL has no Metal there, so on a Mac this step could not work. It now does without
such a window. Not seen on a Mac yet.

**It is too slow to play like that.** The software renderer needs about 720 million processor cycles for a picture in a race with twelve karts, and 410 million
with four players (E-cores of an i5-13500, 300 pictures each). Two cores at 1.7 GHz have 3,400 million a second: at best 5 pictures a second instead
of 50. This is counted, not measured on such a computer.

## 2026-12-27 · Button layouts from the community's list

A controller that SDL does not know is now looked up in [SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) (`70f82c2`, zlib
licence), which comes with the port unchanged. With an entry it joins at once with the right buttons; without one it gets the usual layout as
before. The way comes from my Initial D port (`0d75bd1`).

With several pads of one model that only the list knows, connected together, only the first one joined. Four virtual pads in a race showed it.
[pad-list.patch](../patches/pad-list.patch) has the correction, and its test now plugs in two such pads at once.

- `ps2padtest` with the list: 154 checks, all 8BitDo entries for Windows among them, none failed. Without the correction one fails. The other
  layouts as before: 180, 182 and 22 checks.
- Four pads in a race whose layout only a made-up list gives: players 1 to 4, each with its own accelerator.
- Without the file or with a broken one the race runs, the log says so when the file is missing, and the pads join with their first button.
- The package check runs the list test with the files of the package: passed on Linux.

These were virtual controllers. No real one was tried.

## 2026-12-27 · Set up in any folder

A bracket, an ampersand or an apostrophe in the path stopped the build, because CMake passed the paths of its own small build steps to the shell
without protecting them. [any-folder.patch](../patches/any-folder.patch) from my Initial D port (`09b598f`) lets CMake quote them.

Tried on Linux with the programs a SteamOS has and the real disc, everything in a folder named `Kart (SD) & it's, [2]`: the 0.1.2 package stopped
after 45 seconds with "Syntax error". The package of the new version set the game up in 8 minutes on a busy server, and 1100 frames ran after
that without a screen (software renderer). Windows and macOS were not tried with such a folder.

## 2026-12-26 · Controllers that get lost and come back

A controller that is pulled out, or whose battery is empty, now comes back to its own player, in any order. The players can change controllers in the
quick menu. Both come from my Rumble Racing port, in the form for the four ports of a multitap.

Tried in a race with four players and four virtual controllers:

- **2 and 3 pulled out and back in the other order:** each one drove its own player again. The same with two pads that have no known button layout.
- **Controller 1 pulled out:** the game sees an empty port for 30 frames. It does not pause by itself. The race goes on, the keyboard has player 1, and the
  controller drives that player again after it comes back.
- **F1, Change keys, Gamepad buttons, Controllers:** one press gave the controllers of players 1 to 4 to the players 2, 3, 4 and 1. A
  controller pulled out after that came back to its new player. The picture says whose controller is gone or back.

The virtual controllers all have one name and one model. Two real ones of the same model without a serial number are not told apart on Linux. No real controller was tried.

## 2026-12-26 · Controllers without a known button layout

SDL knows the buttons of many controllers, but not of all: an 8BitDo pad in its D-input mode was ignored on Windows. Such a pad now gets the
usual layout for its number of buttons and axes, and joins when somebody presses a button on it. The correction comes from my Initial D port. It
looked at two ports only. `pad-layout-multitap.patch` adds the ports 3 and 4: the picture asks for a button as long as a port is free and says which
player the pad became, and the button that joins does not reach the game.

- `ps2padtest`: 180 checks in the classic layout, 182 with the racing triggers, 22 with a wheel, none failed. Controllers with a known layout did the same as before.
- Four such pads, all of one model, in a race with four players through the multitap: they became players 1 to 4 in the order of their first buttons,
  and each one drove its own kart.
- Without the multitap the first two played, and the log said that every port has a controller.

These were virtual controllers. No real one was tried.

## 2026-12-26 · Memory card: less copying while the game saves

The writer of the memory card file keeps its working copy between two writes and gives it back after a while without any. The form comes from my
WRC: Rally Evolved port. Its own test passes: broken-off writes, a writer that hangs, a second try, quitting, the release of the memory.

In the game, with the card that holds my Time Attack record: Options, Memory Card, Save, overwrite. The 0.1.2 runner and the new one drew the same
98 pictures. The two card files differ only in the time of the save and the check bytes over it. A new start with the new card shows the record.

## 2026-12-26 · Straight to the game from RecompLauncher

RecompLauncher starts a game without hiding its console. The Windows program is a console program, so an empty terminal window stood beside the game. The
correction comes from my Wangan Midnight port: started with `--direct` and with a console that nobody else uses, the program lets go of the
console and passes on what the game says. The setup, a double-click and a start from a terminal keep theirs.

Tried under Wine with a small windowed starter in place of RecompLauncher and a stand-in for Python and the game, looking for windows several
times a second:

- **0.1.2:** the console stood there before the game and beside it, to the end.
- **New:** it was there in two looks at the start and never beside the game. Output and exit code still arrive.

On Linux the profile's start line shows the game's window and no other (finished 0.1.2 AppImage). So the profile now says `"opens": "game"`. Not
tried: RecompLauncher itself, a real Windows PC.

## 2026-12-26 · Release 0.1.2

[Version 0.1.2](https://github.com/PipeKnight/bomberman-kart/releases/tag/v0.1.2) was built from `0854351` ([build](https://github.com/PipeKnight/bomberman-kart/actions/runs/51955810778)) and published
on 26 December 2026. Before that I tried the finished files on Linux. A program pressed the keys on a virtual screen with an NVIDIA card, and I looked
at the pictures.

- **AppImage, empty folder, only SteamOS's programs in reach:** set up from a real disc in 9 minutes, then from the language selection through the menus
  into the first Grand Prix race. The build tools came from a copy on the server, not from the internet.
- **AppImage over the published 0.1.1:** the setup made a new build in 7 minutes and fetched no tools. The memory card, `keys.ini` with a changed key and
  a quick save made by 0.1.1 were byte for byte the same after the setup and after playing. The changed key worked, the ranking showed the
  Time Attack record on the card, and the quick save loaded.
- **Windows EXE under Wine:** it accepted the disc as `.iso` and as raw `.bin`, refused two other games by name and a file that is no disc, and its
  setup got as far as compiling the game.

In the first of these runs the game changed over to uploads through ordinary memory by itself, for the first time outside a forced test: four uploads
in a row had taken 255 ms on the overloaded server. The menus and the race after that looked right. This says nothing about speed.

The macOS packages were built and checked on GitHub's machines without a disc.

## 2026-12-26 · Linux without build tools

On a Linux system without Clang, CMake, Ninja and the SDL2 development files the setup stopped at once. SteamOS seems to be one: these programs are
not in its published package list. The setup now downloads a fixed list of build tools, compares each file's checksum and keeps them in the data
folder. The way comes from my WRC: Rally Evolved and [Initial D](https://github.com/PipeKnight/initial-d-special-stage) (`c631619`) ports. Tried on
a Linux server with a finished package and a real disc:

- **Only SteamOS's programs in reach:** the whole setup ran, with the 81 vector programs, no header of the server and the system's own SDL2. The
  tools take 1.5 GB, the build 277 MB. Such a setup took 6 minutes, and 26 on a busy server.
- **A data folder named `kart [2], SD: a`:** the same setup worked. Its tools lie in `~/.local/share/game-build-tools`, because CMake and `PATH` do not
  take such names.
- **A system with its own tools:** nothing was downloaded. Both builds drew the same 21 pictures over 2,600 frames.
- **In a window**, on a virtual screen with an NVIDIA card, a package with an earlier form of the tool file went from power-on into a Grand Prix
  race. I looked at the pictures, and they were right.

The archives came from a copy on the server. The real download was tried by itself for the Initial D port. Not tested: a real SteamOS, its Gaming
Mode, a Radeon card, a read-only system. A data folder with `(`, `)` or an apostrophe in its path still stops the build, as my other ports with the same
engine showed.

The setup also compiles fewer files at a time when little memory is free, and writes a log for every run.

## 2026-12-26 · The Windows EXE itself with a real disc, under Wine

The released EXE of my Battle Gear 3 port refused every right disc, and no test had shown it, because the packages were only checked with
made-up images. So I ran the EXE of this game with the real disc, on Linux under Wine 9.0 with Wine Mono 8.1.0.

- **The published 0.1.1** accepts the disc as `.iso` and as raw `.bin`, refuses two other games and a file that is no disc, and its setup got as
  far as compiling the game. It looked for the start file only in the first 1,024 sectors, which is enough for this disc.
- **The source of 0.1.2** has the corrected check of Battle Gear 3 (`df2c7df`): it finds the file through the disc's directory and names a wrong
  disc in the message. Its EXE, compiled under Wine, gave the same results.

Every Windows package now has to pass a test with made-up discs whose start file lies far back. Not covered: the download of the build tools by
PowerShell, the file dialog, and a real Windows PC.

## 2026-12-26 · The parts of the setup end with it

Up to 0.1.1 the unseen game of the preparation went on when another program ended the setup by force. [together.py](../tools/together.py) from my
[WRC 3](https://github.com/PipeKnight/wrc-3) port (`be301a4`, MIT, unchanged) ties the parts to the setup: a small watcher on Linux and macOS, a job
object on Windows. Tried with finished Linux packages and a real disc. I ended the setup by force and looked at what still ran:

- **While the game prepares itself:** with 0.1.1 the game was still running after 5 seconds, with the new package nothing was.
- **While compiling:** Ninja gives each compiler a process group of its own, which the watcher does not reach. In both versions compilers were still
  running after 5 seconds. In a second run of the new package they finished their three files, started no others and were gone after 14 seconds. The
  slowest single file took 57 seconds in an earlier setup.

A full setup in the same folder worked afterwards, and so did a start without a screen. Windows and macOS were not tried with a disc.

## 2026-12-26 · Release 0.1.1

[Version 0.1.1](https://github.com/PipeKnight/bomberman-kart/releases/tag/v0.1.1) was built from `80600a7` ([build](https://github.com/PipeKnight/bomberman-kart/actions/runs/51892858440)) and published
on 26 December 2026. Before that I tried the finished AppImage on Linux, on a virtual screen with an NVIDIA card. A program pressed the keys, and
I looked at the pictures.

- **Empty folder:** set up from a real disc, in 11 minutes on a busy server, then from the language selection through the menus into the first Grand Prix race.
- **Over the published 0.1.0:** the new version made its own build. The memory card, `keys.ini` with a changed key and a quick save made by 0.1.0
  were byte for byte the same after the setup and after playing. The changed key worked, the ranking showed the Time Attack record on the card,
  and the quick save loaded.

The Windows and macOS packages were built and checked on GitHub's machines without a disc.

## 2026-12-26 · Slow uploads: the textures change over too

[host-uploads.patch](../patches/host-uploads.patch) is now the extended form from my Battle Gear 3 port. After a changeover the form before still copied
the textures of the game's image uploads the slow way, which held races of Battle Gear 3 at 8 to 12 pictures a second. Now they go through ordinary
memory as well, and the drawing thread notices slow uploads by itself.

Tested with 700 frames of a Grand Prix race on an NVIDIA card under Linux. Each comparison covers 29 pictures and the final state, and all are the same:

- the new build against the one before, at 1x and at 2x
- at 1x, a normal run against one with the texture uploads slowed on purpose from the first on; it changed over after four of them
- at 2x, a normal run against one with all uploads through ordinary memory from the start

The race has few texture uploads, 12 at 2x. The runtime's own test and the check of the finished Linux package pass. The fault itself has still not happened in
this game, so I cannot say how fast a race runs here after a real changeover.

## 2026-12-25 · The setup prepares the graphics card

At the first start the window stayed black while the graphics driver compiled the game's shaders. The setup now does this at its end, as in my Kaido Racer
port: it runs two pictures without a window, and the driver keeps the shaders. Finished AppImage, real disc, NVIDIA card under Linux, busy server,
two runs each, every run with an empty shader cache:

| First start | Until the second picture was done |
| --- | --- |
| Without the step | 15.4 and 18.3 s |
| After the step, which took 16.6 and 13.1 s | 2.3 and 1.8 s |

A whole setup from the finished AppImage without a usable card also ended well and said that the card was not prepared. The two cases were tested
apart: I have not run the whole setup with a card in one go. Whether other cards, Windows and macOS keep the shaders is not tested. The wait comes back once
when the driver is updated or its cache is emptied.

## 2026-12-25 · Sound driver, silent clock, full screen and slow uploads

Four fixes from my other PS2 ports came into 0.1.1:

- [sound-driver.patch](../patches/sound-driver.patch) (Battle Gear 3): without a usable sound driver the game starts without sound.
- [silent-clock.patch](../patches/silent-clock.patch) (Battle Gear 3): without a sound device, light scenes ran 3 to 6% too fast.
- [fullscreen-guard.patch](../patches/fullscreen-guard.patch) (Enthusia): full screen on X11 without a window manager.
- [host-uploads.patch](../patches/host-uploads.patch) (Racing Battle), new form: it adds up the time lost to slow uploads and changes over
  after 250 ms in a row. The form in 0.1.0 looked at large copies only and missed real slow starts of Battle Gear 3.

The runtime's own tests for all four pass, the full-screen one on a bare X server and under openbox. I have not tried the first three by hand
in this game. The slow start has still not happened here either.

The 0.1.0 runner and the new one drew the same 122 pictures in six scenes at 1x and again at 2x, and ended in the same states: a race, four
players, two Random Challenge races, a classic match, and a replay with the podium. At 4x, a race with uploads slowed on purpose from the 100th on
changed over, and its 8 pictures and final state match a normal run, which did not change over. All of this ran on an NVIDIA card under Linux.

The package now takes the runtime's sources and licences by one rule, shared with the check, and leaves its scripts out. The check of the finished
package also builds and runs four of the runtime's tests. The Linux AppImage and archive pass both. Windows and macOS packages with these
changes have not been built yet.

## 2026-12-25 · Speed at 1x to 4x on slow cores

Four players on a split screen in Joy Park, measured on a quiet machine with [tools/perf.py](../tools/perf.py) and the AVX2 runner that the 0.1.0
AppImage built there. **The machine has slow processor cores but a fast graphics card:** the slow cores of a Core i5-13500 at up to 3.5 GHz, and an
RTX 4000 SFF Ada. One run per line, 949 frames each, not held to the speed of the game. The card showed the pictures in a window of 64x48. The
game needs 50 frames a second, so 20 ms for each.

| Scale | Cores | Average | Slowest 5% | Slowest 1% | Worst frame | Over 20 ms |
| --- | --- | --- | --- | --- | --- | --- |
| 1x | 2 | 119.9 fps | 75.7 fps | 69.6 fps | 18.48 ms | 0 |
| 1x | 4 | 152.5 fps | 101.8 fps | 98.4 fps | 10.30 ms | 0 |
| 1x | 8 | 149.3 fps | 93.9 fps | 91.1 fps | 11.06 ms | 0 |
| 2x | 2 | 112.1 fps | 63.9 fps | 53.2 fps | 21.40 ms | 1 |
| 2x | 4 | 151.4 fps | 100.1 fps | 96.5 fps | 10.57 ms | 0 |
| 2x | 8 | 154.2 fps | 102.8 fps | 99.4 fps | 10.26 ms | 0 |
| 3x | 2 | 108.1 fps | 60.8 fps | 53.5 fps | 20.53 ms | 2 |
| 3x | 4 | 149.9 fps | 99.3 fps | 96.2 fps | 10.47 ms | 0 |
| 3x | 8 | 153.3 fps | 102.3 fps | 98.9 fps | 10.28 ms | 0 |
| 4x | 2 | 99.4 fps | 55.4 fps | 49.3 fps | 21.84 ms | 4 |
| 4x | 4 | 148.7 fps | 99.6 fps | 96.0 fps | 10.57 ms | 0 |
| 4x | 8 | 152.1 fps | 101.9 fps | 98.6 fps | 10.26 ms | 0 |

Four such cores keep every frame well below 20 ms, even at 4x, and eight add almost nothing. Two cores are enough at 1x. At 2x and 3x one and two
frames took up to 1.4 ms too long, at 4x four, and the slowest 1% fall just below 50.

**Earlier figures.** The race with 12 karts was measured only without a real window, where the program copies every picture back from the card:
142.7 fps on two and 159.2 fps on four cores at 1x, 123.9 and 149.6 fps at 2x, no frame over 20 ms. I had expected such figures to be clearly too
low. For four players, measured both ways, the averages differ by 5% at most. The figures of 24 December were too slow for another reason and no longer count.

**Not covered:** a slow graphics card, a real screen, other courses, and the short stops while a vector program is compiled for the first time. The
script also asks the card for its own time per picture. That did not give usable figures: with so little to do the card lowered its clock,
to 270 MHz at 1x and 1185 MHz at 4x, and at 4x it reported 8.2 ms on average.

## 2026-12-25 · Timing script for weak processors

[tools/perf.py](../tools/perf.py) now times two scenes on two and on four cores, at 1x and 2x, 1,000 frames each: the start of a Grand Prix
race with all 12 karts, and a new one, four players on a split screen. That one takes its input from
[four-player-race.inputs](../tests/four-player-race.inputs) through four virtual controllers. On an Intel processor with fast and slow cores
the script uses only the slow ones. It stops when it may not run there or is moved during a measurement: in a first dry run
the test server had moved it to the fast cores. `--any-core` turns that off for dry runs.

The dry runs on the busy server finished, showed the right races and compiled no vector program while measuring. Their figures say nothing.

## 2026-12-25 · Random Challenge

One whole round with four controllers, from the menu through three games to the podium and back to the title, in several runs
that each went on from the last saved state. Runner of release 0.1.0, software renderer, no missing code. The game chose Jump Bomb, a timed
battle at the airport and a one-lap Battle Race at night. After each came the table with the total; player 2 won.

The last race took 23 minutes of game time, because my first script cannot drive a lap; the driver for races then finished it. X
does not leave the replay after a race, Start does. Other choices of games were not seen.

## 2026-12-25 · The five Challenge Games

A script played TYPE 1 of each challenge game with four controllers through the multitap, from the menu to the result, with the runner of
release 0.1.0 and the software renderer. No missing code in any of them. I looked at a picture every 750 frames.

| Game | How it ended | Result |
|---|---|---|
| Burst Football | time up | four players with 0 points |
| Touch Bomb | time up, the bomb goes off at player 1 | three players with 10 points, player 1 last with 0 |
| Survival Kart | time up | four players with 5 points: nobody hit anybody |
| Bomber Sumo | before the time was up, when player 4 had no points left | 1, 1, 1 and 0 points |
| Jump Bomb | all four took their turn | 257.8, 248.9, 135.6 and 73.2 m |

The football run hit my time limit on the busy test machine at about frame 18,750, some 1,300 frames after the result appeared.

Not covered: a goal in football, a hit in Survival Kart, and the other types.

Behind the result of Survival Kart the camera goes past the wall of the arena and shows a plain dark green area where the ground ends. The
whole run on the graphics card shows the same area in the same place, so it is most likely the game's own picture. That is no proof: both
renderers draw what the same emulated processors send them. I have not compared it with a console.

## 2026-12-24 · Slow uploads on some starts

With an NVIDIA card under Linux, copying a frame's data to the card can become hundreds of times slower during some starts. The game then
shows a picture every few seconds until it is restarted. I saw this in three of my other PS2 ports, not in this one, but it uses the same renderer.
[host-uploads.patch](../patches/host-uploads.patch) from the Racing Battle port times these copies. When a large one is slow, the
game changes over to buffers in ordinary memory and goes on. Until then everything works as before. Windows and macOS do not use it.

Tested with the published 0.1.0 AppImage: it set the game up from a real disc and started it with every launcher setting. The runner it built then
drove 2,000 frames of a Grand Prix race on an NVIDIA card under Linux at 4x three times: normally, with a changeover forced after 200 large
uploads, and with all uploads through ordinary memory. All 21 captures and the final state are the same in the three runs, and the
same as without the patch. The slow start itself did not happen in these runs, so for this game only the forced changeover is tested.

**The first comparison was invalid.** Its build had failed, but my script hid the error and used the runner from before, so the old
version was compared with itself and passed. The release went out on that result. The valid comparison above ended about a quarter of an hour
later. The script now stops at the first error and refuses a runner without the patch.

## 2026-12-24 · Cover art as the icon

All packages carry the game's official cover as their icon instead of my drawing; [ICON.md](../packaging/ICON.md) names the owners and the
source. `tools/check_artifacts.py` compares the icon inside every package with the files in `packaging/`, and `tools/icons.py` checks
that these are whole and show the same picture.

The Windows icon is now 222 KB. Python looks for the end of an archive only in the last 64 KB of a file, so it no longer found the support
files inside the EXE. `tools/launcher_zip.py`, from my Tourist Trophy port, does. Players are not affected: the EXE reads its own files.

Tested on Linux: the AppImage and the tarball built with the new icon start, and the complete check passes with them, with a trial
EXE and macOS ZIP into which I had put the new icon by hand, and fails with the old files. GitHub has since built all packages
from `5c332b8`, and the check passes with them.

## 2026-12-24 · The packages with a real disc

**Linux.** The 0.1.0 AppImage of the trial build set the game up the way RecompLauncher does it: a wrong file is
refused, 81 vector programs are ready, and the game starts and ends normally with the defaults and with each of the twelve setting
choices. All of it took ten and a half minutes. SDL's dummy screen, software renderer.

**Windows, under Wine 9.0 on Linux.** The files came from the package of `6467ed6`; since then only the version, the packaging and its checks and the
launcher profile have changed.

- The packaged Python and compiler recognised the disc as `.iso` and as raw `.bin`, refused another game, and refused a start before
  the setup.
- The setup took nine and a half minutes. In it the Windows build played unseen from power-on into a Grand Prix race and prepared 81
  vector programs.
- The setup with the `.bin` converted the image and found the finished build. Both forms then opened the game's window for 3,000 frames;
  screenshots show the language selection. No button was pressed.

Not covered there: the EXE's own code, because this Wine has no .NET; the step that installs the build tools; and the download of three
libraries, which needs the `curl.exe` of Windows and was done beforehand. GitHub's Windows machine runs these three without a disc.
A real Windows PC and a Mac have not been tried with the game.

## 2026-12-24 · A whole race in Wide mode

Grand Prix race in Joy Park from its start to the result, graphics card at 4x, no window, scripted driving. The pictures I looked at,
one every 300 frames, show no missing or cut-off parts in turns and tunnels. No missing code. The driver came eighth, and the game went back to the title
instead of the next race.

## 2026-12-24 · Release build

A manual start of the workflow with a version number builds the files of a release: the version without "-dev", one list of
checksums and a signed statement of where the files come from. It publishes nothing. The version stands only in
`tools/package.py`. The build comes from the Racing Battle port. A [trial](https://github.com/PipeKnight/bomberman-kart/actions/runs/51643625973) of `8957f79`
passed on all three systems, with the check of icon, version and launcher profile in every download.

The Linux packages lacked `recomplauncher.json`, so RecompLauncher could not have used them. It lies at the top of the
AppImage and the tarball now, and `tools/check_artifacts.py` looks for it in every download.

## 2026-12-24 · Eight courses with four players

Speed Race with four driven karts and two of the game's own, three laps each, software GS with the skip-draw switch, no window:

| Course | First kart at the goal, frame |
| --- | --- |
| Joy Park | 16173 |
| W-West | 16098 |
| Jet Port | 10302 |
| D-Island | 18317 |
| Jurassic | 10474 |
| Haunted | 17550 |
| S-Castle | 16165 |
| Thebes | 16595 |

The races start near frame 5420. I looked at pictures from the start, the middle and the finish of each race: the split screen is complete
and players see GOAL on every course. No missing code. In W-West I stopped the run before all players were in. The menu of a fresh memory
card offers these eight; the others are locked.

Speed Race, Challenge Games and Random Challenge all start with four players. I have not played the last two to a result.

## 2026-12-24 · Icon in the macOS app

The macOS app had no icon. It gets one now, in six sizes, drawn from the same `packaging/icon.svg` as the icons for Windows and
Linux. `tools/icons.py` writes both icon files, and `tools/check_artifacts.py` looks for the icon in every finished
package. Both come from the Racing Battle port, where they passed on all three systems. The packages of this game have not been
built with them yet.

[Run 51638097851](https://github.com/PipeKnight/bomberman-kart/actions/runs/51638097851) of `e0a08e6` failed on Linux
before the packages were built. `tools/icons.py --help` started to draw instead of printing help, and that machine has no ImageMagick. The
tool reads its options first now and says when ImageMagick is missing. The unit test starts every tool without other
programs and checks that the icon files stay untouched; it fails with the old tool.

## 2026-12-24 · Setup with the portable Python for Windows

Windows packages up to `d8134b5` could not set the game up. The portable Python that a player gets does not look for modules beside
a script, and `tools/build.py` did not add its folder, so it stopped at "Translating the game". The package check did not
notice, because it ran with the build machine's full Python. The Battle Gear 3 port found it.

`tools/build.py` adds its folder now. A unit test starts every tool with `python -I`, which behaves the same way; it
fails with the old file. The setup itself uses `-I` on every system, and the Windows check runs with the portable
Python that the package installs. [Run 51622099815](https://github.com/PipeKnight/bomberman-kart/actions/runs/51622099815)
of `6c2e44b` passed on Windows, Linux and macOS, including that check and the comparison of the packages. It builds and
starts a small made-up program without a disc. Nobody has set the game up on Windows or macOS.

## 2026-12-24 · Speed patches and exact lines

Thirteen more patches joined the stack. Seven are speed patches from the upstream runtime (`upstream-*`; each file names
its author and commit). The others: a table that finds shared texture decodes, vector data read in place, arguments
for IOP threads, one more way to choose the processor level, vector kicks one instruction later
([vu-xgkick-delay.patch](../patches/vu-xgkick-delay.patch), which replaces `vu-kick-store.patch`), and
[exact-lines.patch](../patches/exact-lines.patch) from the Racing Battle port, which makes lines the same in software
and on the graphics card.

`upstream-decode-rows` and `decode-index` change the same loop.
[The version here](../patches/upstream-decode-rows.patch) works with both.

Before (`ca0b1375`) and after (`0baefd69`), two recorded races:

| Race | Software GS | Graphics card |
| --- | --- | --- |
| Grand Prix, from frame 5190 | 44 pictures to frame 9500 | 26 pictures to frame 5700 |
| Four-player Battle Race, from frame 4990 | 21 pictures to frame 7000 | 21 pictures to frame 5400 |

All pictures and final states are identical, in software also the sound and the cycle counts. The tests for lines,
texture decodes, drawing set-ups, tile lists and pads pass.

Speed, measured with `tools/perf.py` while nothing else used the graphics card and with SDL's extra drawing switched off:
1,200 frames from the start of the Grand Prix race, one pass each.

| Cores, scale | Before: average / 1% low / over 20 ms | After: average / 1% low / over 20 ms |
| --- | --- | --- |
| 8, 1x | 109.1 / 94.6 fps / not noted | 109.4 / 93.3 fps / not noted |
| 8, 2x | 105.3 / 90.2 fps / not noted | 111.7 / 98.2 fps / not noted |
| 2, 1x | 98.5 / 52.2 fps / 2 | 98.5 / 52.7 fps / 1 |
| 2, 2x | 79.9 / 47.2 fps / 11 | 81.5 / 46.7 fps / 17 |

At 2x on eight cores the patches gave about 6% in this one pass. The other differences are too small to tell from noise.
The game needs 50 fps and had enough speed before.

The package check now also refuses a Windows program that holds compressed files or lacks its version details.
That part has not run on a finished package yet.

## 2026-12-24 · Pedals on the triggers

The game does react to pressure, but not evenly. `plPadInterrupt` makes steps of 8 out of the pressures 8 to 135. The
accelerator uses all sixteen steps and moves the kart from the eighth on, at 72; from 128 it is full. For the brake
only the lowest two bits of the step are kept, so its strength starts again from zero at 40, 72 and 104. That is
the original program's own arithmetic. It explains every value measured: 16 brakes half, 32 fully, 47 not at all, 64 fully.

With `--controls racing-triggers` or a wheel, the pedals' travel is therefore spread over 72-128 for the accelerator and
16-39 for the brake. Speed of the kart after the same time in the recorded race, by trigger travel (software GS, virtual controller):

| Travel | 6% | 15% | 27% | 39% | 51% | 64% | 76% | 88% | 100% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Accelerator, speed reached | 192 | 198 | 198 | 205 | 211 | 217 | 223 | 229 | 235 |
| Brake, speed left | 150 | 150 | 150 | 108 | 108 | 108 | 107 | 107 | 107 |

Buttons and keys send full pressure and are not affected. The classic layout does not change. Not tried with a real trigger or wheel.

## 2026-12-24 · RecompLauncher profile

[tools/check_profile.py](../tools/check_profile.py) plays the launcher's part with a package. On Linux, with SDL's dummy screen and
the software renderer:

- The setup step refuses a wrong file with the line the launcher needs to ask for it again, then finishes with 75
  progress lines in under six minutes.
- The game starts and ends normally with the defaults and each of the twelve setting choices.
- The memory card and `keys.ini` lie where the profile says, so backups find them.

| Launcher feature | Covered by the profile |
| --- | --- |
| Easy Setup | yes |
| Settings in the Launcher | yes: display, picture format, resolution, controllers, layout |
| Save Backups | yes: memory card and key settings, not quick saves |
| Setup Step | yes |
| Checks the Player's Copy | yes: serial SLES-51302 |
| Mods | no |

Five of six are declared. RecompLauncher itself has not run the profile, and the score on its card is unknown.

The first version of the setup prepared 75 vector programs, but a four-player race needed six more and compiled them while
playing. The setup's race now runs to frame 7,000: it reaches all 81 programs by 6,500 and no others by 10,600. The
classic mode needs none beyond these. Courses and modes that were not played may still need others; the game then
compiles them while playing.

## 2026-12-24 · A player's setup, and packages

[tools/desktop.py](../tools/desktop.py) is what players start: it checks the disc, converts a raw image,
translates and builds the game for the processor it finds, plays the start of a race unseen to compile the
vector programs, and opens the window with card, keys and logs in the player's data folder.

Tried on Linux with the files a package holds and a raw `.bin` image, in a folder with spaces and square brackets:

- A start before the setup is refused with a reason. The converted image equals the original.
- The setup took 14 minutes on a busy machine; 75 vector programs were compiled and loaded again by the next start.
- Two starts of the prepared game, on SDL's dummy screen with the software renderer, ended normally. `keys.ini` switched
  the multitap on and `--multitap off` overruled it.
- [tools/check_package.py](../tools/check_package.py) builds and runs a made-up program with the package's own
  files, so the workflows can test a package without game data. It passed, with the controller tests for all three layouts.

The F1 menu's multitap line was switched on by a virtual controller; the next start had four players.

The [packaging workflow](https://github.com/PipeKnight/bomberman-kart/actions/runs/51575922679) passed completely on 24 December (9883b2d).
On Windows, Linux and macOS it built the packages, started their entry points, saw a wrong disc refused, and built and ran the
packaged runtime with the made-up program. The macOS app needs macOS 15.0, and all three systems hold the same sources.
[WINDOWS-PACKAGE.md](WINDOWS-PACKAGE.md) describes a build without the workflow.

Not done: the game itself has not been set up or started on Windows or macOS. No real window, controller or
ear has judged the player's path.

## 2026-12-24 · Fixes shared with my other PS2 ports

Thirteen patches from the other ports joined the stack: IOP loader stack and thread start, Path 3 transfers,
palette history and prefix, dynamic delay slots, held textures, SSE4.1 for vector programs, stored vector kicks,
exit without a window, achievements, the timing switch and the pedal range.

Compared on the recorded Grand Prix race, frames 5190-9500, software GS, before (`ef05b6d2`) and after
(`ca0b1375`): 44 of 44 pictures, the whole final state, the chip's sound and the cycle count
(56,033,281,041) are identical. This race does not show what the fixes repair in other games; it
shows that they cost nothing here.

The same comparison on the graphics card (Vulkan, frames 5190-5700): 26 of 26 pictures and the final state are identical.

Left out on purpose:

- `focus-input`: [riding-input.patch](../patches/riding-input.patch) already holds the same fix.
- `gs-native32`, `z-parallel-draw`, `z-intel-dx12-draw`: a faster path for Intel graphics at 1x. They are
  written against older drawing code, change speed only, and need an Intel card to check.

New here, for every port:

- [achievements-bracket-path.patch](../patches/achievements-bracket-path.patch): with square brackets in the
  setup folder's name the achievements library was not found and the build stopped. A player setup in
  such a folder showed it.
- [state-version-message.patch](../patches/state-version-message.patch) no longer needs the multitap patch. Its notice for
  quick loads is now [quick-load-version-notice.patch](../patches/quick-load-version-notice.patch).
- [multitap-menu.patch](../patches/multitap-menu.patch): the F1 menu and `keys.ini` choose the multitap for the next start.

## 2026-12-24 · Tandem Battle with four controllers

Classic mode's third game, where one player of a pair moves and the other places bombs, played from
the title to its result with four controllers through the multitap: 3·4P win three rounds to one
(result screen at 9,420). Software GS, no window, scripted, no missing code.

Pads 1 and 3 move the bombers, pads 2 and 4 place the bombs. In a second run with these jobs swapped, both
bombers stay in their corners and no bomb falls. The pair that was meant to survive each round lost it: the partner
walks one cell behind and stood in the blast, as the capture at 5,640 shows. That is my script's
mistake, not the port's.

Evidence: [classic-tandem.inputs](../tests/classic-tandem.inputs) and its
[hashes](../tests/classic-tandem-software.sha256).

## 2026-12-24 · Four players in a kart race

A Battle Race over three laps of Joy Park with four controllers through the multitap, from the title
through the menus to its result: 2P 1st 3'45"77, a computer driver 2nd 3'47"77, 3P 3rd 3'55"93, 1P 4th
3'59"95. 4P finished fifth by the game's own finish flags; the captures at 18,000 to 18,080 show the
upper four rows. Software GS, no window, scripted driving, no missing code. Every pad used items.

With only one pad pressed at the start, the other three players' karts stand still. Pads 1 and 2 also
push the kart in front of them on the grid, which is why 3P's and 4P's karts move in those two runs.

Evidence: [battle-race-four-pads.inputs](../tests/battle-race-four-pads.inputs) and its
[hashes](../tests/battle-race-four-pads-software.sha256). `tools/pilot.py --players 4 --only N` repeats
the check of one pad. Not tried: three players, Speed Race, Challenge Game, real controllers.

## 2026-12-24 · Saved states of other versions

Two patches in the stack raise the version of a saved state: the shared
[spu2-reverb-state.patch](../patches/spu2-reverb-state.patch) from 11 to 12, and this project's
[multitap.patch](../patches/multitap.patch) from 12 to 13. A build loads every version from 4 up to
its own.

[tools/check_states.py](../tools/check_states.py) feeds a runner one good state and nine altered ones.
Builds of version 12 and 13, and the AVX2 one, load versions 12 and 11 and refuse a newer
version, version 3, cut-off, empty and foreign files with exit code 1 and a reason; none crashes. The
version 11 file is made from a version 12 one, not saved by an old build.
[state-version-message.patch](../patches/state-version-message.patch) replaces "state file from
another version" by a line that says whether the state is newer or too old and which versions the build
reads.

A quick load during play checks the version before it touches the running game. The patch names a
newer version in that notice too; I read that path in the code but did not run it.

## 2026-12-24 · An AVX2 runner beside the SSE2 one

`tools/build.py --cpu avx2` builds a second runner in `local/build-avx2` with
`-mavx2 -ffp-contract=off`, from the code translated for the default one. SSE2 stays the
default, because an AVX2 program crashes on processors without it. The runner compiles vector
programs with its own instruction set; `tools/probe.py` and `tools/perf.py` take
`--build build-avx2` and keep separate folders for them. The method is the Enthusia project's
(its commit f924e7e).

Proof on the recorded Grand Prix race, frames 5190-17500, software GS with the skip-draw switch:

| Compared | Result |
| --- | --- |
| Pictures, every 50 frames | 247 of 247 identical |
| Final state, 42 MB: memory, processors, GS, sound | identical |
| Guest cycles | 103,219,201,041 in both |

The runner holds 15,183 instructions on 256-bit registers (40 in the SSE2 one) and the vector
programs contain no fused multiply-add. Eight fused instructions in both runners belong to a Rust maths
library of the graphics layer.

**Speed** (too slow, see the note at the first measurement below), measured on 24 December, 08:48-08:51, under the conditions of the
first measurement below (builds `ef05b6d2` and `1e922e76`, 1,194 frames each, target 20 ms):

| Cores, scale | SSE2 average / 1% low / over 20 ms | AVX2 average / 1% low / over 20 ms |
| --- | --- | --- |
| 8, 1x | 110.6 / 95.5 / 0 | 114.1 / 98.3 / 0 |
| 8, 2x | 85.5 / 69.3 / 0 | 84.6 / 68.3 / 0 |
| 2, 1x | 81.5 / 46.7 / 8 | 82.7 / 46.8 / 10 |
| 2, 2x | 67.9 / 47.8 / 14 | 69.5 / 46.6 / 17 |

AVX2 gains 3% at most and loses 1% in one row, no more than two SSE2 measurements differ. In this
scene players lose nothing with the SSE2 default, so one runner is enough for now. The two runners' pictures
were compared in software only, not on the graphics card. The slow frames
on two cores remain; the likely reason is threads sharing the cores.

## 2026-12-24 · Tag Battle with four controllers

From a title-screen state with the multitap: Bomberman → Tag Battle, four human players, 3 match
points. 1P and 2P form one team, 3P and 4P the other. The first team won 3-1, and the screen
"1·2P WIN!" shows at frame 11820 ([inputs](../tests/classic-tag.inputs),
[captures](../tests/classic-tag-software.sha256), one run, software GS with the skip-draw
switch). The rounds are staged as in the Single Battle. No missing code.

## 2026-12-24 · Four controllers with a multitap

The runtime had no multitap. [multitap.patch](../patches/multitap.patch) adds one in port 1,
switched on with `PS2_MULTITAP=1`: 1P to 4P are its slots A to D, as this game expects. The
game's own MTAPMAN driver finds it and sets up all four controllers. The window takes up to four
game controllers then. It is off by default, and a player has to set the variable.

**Single Battle with four pads**, from a cold boot without a card, software GS with the
skip-draw switch: 1P to 4P human, 3 match points. 4P won 3-1 after four rounds (3P won the
second); the winner screen shows at frame 13140 ([inputs](../tests/classic-four-pads.inputs),
[captures](../tests/classic-four-pads-software.sha256)). Three pads each walk and bomb in turn
while the fourth hides, and only the bomber of the pad in use moves. The rounds are staged. No
missing code. With three pads the player menu shows 1P to 3P human and slot 4 as a CPU player;
I did not play that match.

**Window code**, SDL's dummy screen and virtual controllers: four of them became 1P to 4P. Two
of them plugged in after loading the player-menu state kept 2P on; the runner before the fix below
switched it off. No real controller or real screen was used.

**Without the multitap** the two-pad match replays as before; its pictures differ only by the
dots fixed below (99.79% equal at least), and its captures are renewed.

**Limits.** Saved states now have version 13: older states load, but older builds cannot load
new ones. Quick-key recordings hold the first two pads only. Memory cards in slots B to D are
absent. Four players in the kart modes are untested.

## 2026-12-24 · Stray pixels on the classic screens: our rounding, fixed

The coloured dots on the score table and the winner screen were a fault of the shared
renderers, not of the game's data. The dot at 84,229 on the winner screen comes from primitive
46 of its frame, a 104x40 textured piece whose first row reads texel row 112. That row is empty
in the game's texture; row 111 holds the bottom of another letter. Both renderers add three
weighted corner values whose weights sum to 1 only nearly, so 112 became 111.99999 and read
row 111. [texel-rounding.patch](../patches/texel-rounding.patch) rounds texel coordinates of
triangles to 1/4096 texel, in the software renderer and in both shaders for the graphics card.

| Winner screen, one state | Pixels more than 16 apart |
| --- | --- |
| Software against graphics card, before | 182 |
| Software before against after | 127 |
| Graphics card before against after | 103 |
| Software against graphics card, after | 0 |

A driven race (810 frames, software) keeps identical pictures and guest memory. Pieces with
perspective coordinates (STQ) are not rounded; I have not seen dots on them. Checked at 1x only.

## 2026-12-24 · A timing script for the race start

[tools/perf.py](../tools/perf.py) times 1,200 frames from the start of the Grand Prix race on
Joy Park A, with all 12 karts and the recorded drive: at 1x and 2x, on every core it is
allowed and on two of them. It prints average, 1% low, median, 95%, 99% and worst frame and
the frames over 20 ms (50 Hz), and leaves each frame's figures in `local/perf/*/frames.txt`.
Unmeasured runs first fill the vector-program folder; the script stops if a measured run
compiles or interprets one, and repeats a run that the queue paused. It needs the state
`local/runs/race1/state.bin` (frame 5190).

Checked: guest memory at frame 6380 is byte-identical to the recorded race played headless, at
1x and 2x. One trial took five and a half minutes, 165 seconds of it a pause by the queue. It
ran beside other jobs, so its figures say nothing.

**Both measurements of 24 December are too slow.** Without a screen, SDL drew every picture a second time on the processor,
which does not happen on a player's PC. The timing script now leaves that out, and the measurement of 25 December replaces both.

**First measurement**, 24 December 2026, 06:48-06:50: eight E-cores at
3.5 GHz, our other jobs paused, the graphics card (RTX 4000 SFF Ada) free, another project's
jobs running on the separate P-cores. SSE2 build `63056565`, 1,194 frames each, drawing
uncapped. A PAL frame has 20 ms.

| Cores, scale | Average | 1% low | Worst frame | Over 20 ms |
| --- | --- | --- | --- | --- |
| 8, 1x | 111.8 fps | 98.0 fps | 10.35 ms | 0 |
| 8, 2x | 88.9 fps | 73.0 fps | 18.62 ms | 0 |
| 2, 1x | 81.5 fps | 47.9 fps | 22.67 ms | 13 |
| 2, 2x | 68.8 fps | 45.6 fps | 24.06 ms | 16 |

Eight E-cores hold full speed in this scene. Two miss it in about 1% of the frames; the cause
is not examined. The card is far faster than a weak player's, presenting to a screen is left
out, and other courses, later laps and split screen are not measured.

## 2026-12-24 · Second pad after loading a state at the start

A program that starts from a saved state runs its first frame before the window has reported
its controllers, so port 2 was empty for that frame. In the classic player menu that switched 2P
off. A state loaded during play was never affected. [load-pads.patch](../patches/load-pads.patch)
now keeps the state's second pad, with nothing pressed, until the host reports one; without a
report in 120 frames it is unplugged. Only a load before the first frame does this.

Proof, state inside the player menu (frame 4460), software GS:

| Case | 2P in the game's menu | Pictures equal to the unbroken run |
| --- | --- | --- |
| Before, two pads | off at frame 4462 | 6 of 9 |
| After, two pads | stays 2P, into the match | 31 of 31 |
| After, no second pad | off at frame 4582 | not compared |

A one-pad race from a state is unchanged (pictures, inputs, final state). Headless only; not
tried with real controllers in a window.

## 2026-12-24 · Classic Bomberman match with two controllers

From a state on the title screen (no card, software GS with the skip-draw switch): Bomberman →
Single Battle, 1P and 2P human, both CPU slots off, standard stage, 3 match points, 3:00. Five
rounds ended 3-2 for 1P, with the score table after each round and the winner screen
(Retry, Battle Menu, Quit) at frame 13440. No missing code in 12,700 frames.
[tools/classic.py](../tools/classic.py) presses the pads
([inputs](../tests/classic-match.inputs), [captures](../tests/classic-match-software.sha256)).

**Each pad moves its own bomber.** In every round one pad bombs a wall and hides, the other
walks and stays on its own bomb; the roles alternate. In round 1 the white bomber changed cell
only on pad 1 presses, and the black one stayed for 760 frames until pad 2 pressed. The game's
player table holds controller 0 for 1P and 1 for 2P in all five rounds. Circle drops a bomb.

**Control.** The recorded inputs replayed with every frame drawn, through round 1 to frame
7500: all 77 pictures identical. Rounds 2-5 were not drawn in full.

**Seen.** The rounds are staged: nobody fights the other player. A separate run entered a round
with two CPU bombers that moved and bombed. Loading a state inside the player menu
switched 2P off; the entry above fixes that.

**Open.** Tandem Battle, other stages, sound in this mode.

## 2026-12-24 · Shorter software runs for tests

The [skip-draw switch](../patches/test-skip-draw.patch) comes from the Racing Battle project
(its commit 2b99856). `PS2_TEST_DRAW_EVERY=60` lets the software renderer draw only around
every 60th frame. Checked on 810 frames of a driven race from one state, once drawn in full
and once with the switch: all 14 pictures and the driver's inputs are identical. The final
states differ only inside the 4 MB of picture memory, which holds skipped frames; the rest is
byte-identical. The drive took 37 s instead of 217 s on the shared server. A game that reads
its own picture back could behave differently, so results that matter get a drawn control.

## 2026-12-24 · A whole race from one cold boot

One process from power-on, no saved state and no card: language, title, menus, three laps of
Joy Park A and the Result screen (17,500 frames, software GS, compiled VU). The menu presses
come from [the route](../tests/grand-prix-pal.route), the race from the
[recorded inputs](../tests/grand-prix-race.inputs). It ends as the recorded race did: White
Bomber 3rd in 3'44"41, same times for the other places shown. All 50 pictures from frame
5250 on match the earlier Vulkan run, which started from a saved state: 99.26–100% of colour
values equal, mean difference at most 0.06 of 255. No missing code
([captures](../tests/grand-prix-cold-boot-software.sha256), one run). An earlier attempt with
the wrong first input line did not match, see the next entry.

## 2026-12-23 · Held buttons after loading a state

[load-pads.patch](../patches/load-pads.patch) fixes a shared runtime defect. A saved state
includes the pads as the game sees them. After loading, only changes reached the game, so a
button held at the save and no longer pressed stayed down until the next change. Runs that
record input were not affected; `--no-record` runs were. The patch passes on the host's pads
at the first frame after a load.

Proof, software GS, state at frame 5190 saved while Cross was held, then nothing pressed,
compared with an unbroken run that releases Cross at 5191 (pictures every 10 frames from
5200 to 5400, state at 5390):

| Runner | Equal pictures | Final state |
| --- | --- | --- |
| Before | 0 of 21 | differs |
| With the patch | 21 of 21 | identical |

With the buttons right, resuming a state and running through are the same to the last byte
of the final state. The first line of `grand-prix-race.inputs` was wrong for this reason (it
said nothing was pressed for frames 5191–5199, while the game still saw Cross) and is corrected.

## 2026-12-23 · Time Attack record kept after a restart

Time Attack, Joy Park A, three laps with pad input only, software GS
([inputs](../tests/time-attack.inputs)). The game entered the best lap, 1'12"18, as 1st
after the name entry. Quit, then Option → Memory Card → Save, confirming the overwrite. A
new process with that card shows name and time under Ranking
([captures](../tests/ranking-restart-software.sha256)).

Control: the game's own offer after the race saves only the ghost. A new process with the
card from that moment shows an empty ranking, so players must also use Save or Auto Save.
Open: Auto Save, loading the ghost, records of the other modes.

## 2026-12-23 · White Bomber cup finished

Four races with pad input only, White in the Light Kart. The cup total is 21 points, 3rd
behind 32 and 24; the Total Result screen and the podium ceremony show, then the title.

| Race | Course sections | Place | Points |
| --- | --- | --- | --- |
| 1 Joy Park A | 228 | 3rd | 5 |
| 2 | 331 | 4th | 3 |
| 3 | 258 | 4th | 3 |
| 4 | 253 | 1st, 4'01"21 | 10 |

`tools/cup.py` runs each race from a saved state with several driver settings, like a
retry, and continues from a finish with points. Races 1 and 2 needed several tries; without
points the cup ends at the title, which I also saw. The inputs of the used races are in
`tests/white-bomber-cup-r*.inputs`. Races ran on Vulkan, the results in the software GS
([captures](../tests/white-bomber-cup-result-software.sha256)). One run of each.

**Items.** L1 uses the item. In a separate drive of race 1 the kart picked up and used five
(types 2, 1, 2, 1, 5): the game's item slot empties after each press. The cup races above
used none. Square only brakes. (R1 and Circle drift and Triangle reverses, by the game's own page; this entry said otherwise until 2026-12-27.)

## 2026-12-23 · Wide mode

Cold boot with a card that has Screen: Wide saved, software GS, no saved state, through the
menus to the race start (frames 0–5700,
[captures](../tests/wide-race-start-software.sha256)). The raw picture stays 640×512 and
is squeezed for a 16:9 display. Shown at 16:9, karts, scenery and the 3D kart in the menu
keep the proportions of Normal at 4:3, and the race shows more at both sides. HUD, menu
text and course maps are drawn as in Normal, so 16:9 stretches them by a third. I saw no
missing or cut-off parts. Open: turns, tunnel and split screen in Wide; telling the
player's window to use 16:9 when the game's own option is on.

## 2026-12-23 · Two-player battle race

A second pad unlocks 2 Players in the menu. Pad 1 chose White, pad 2 Red; both confirmed
their own kart. Battle race, Joy Park A, six karts, split screen: Red finished 2nd, White
3rd, and the Result screen shows ([inputs](../tests/battle-race.inputs),
[captures](../tests/battle-race-vulkan.sha256), one run). L1 uses an item; both players did.

Assignment check from the same grid, software GS, frames 4990–5810: with pad 2 idle its kart
stays at 2653, −1761 while player 1 covers 24 sections; with pad 1 idle its kart stays at
2702, −1771 while player 2 covers 27. `tools/pilot.py --players=2 --idle=N` repeats this.

## 2026-12-23 · A finished Grand Prix race, sound, saves, GPU pictures

Headless Linux runs on the project server. Still not playable: no one has driven it by
hand, and no window, real controller or Windows build has been tried.

**Race.** White, Light Kart, White Bomber cup, Joy Park A, no qualifying. From 12th on the
grid the kart finished three laps in 3rd at 3'44"41, and the Result screen lists all karts
(winner 3'38"19). After it the game began loading the next race; I stopped there. GO to the
finish took 11,179 refreshes, 223.6 s at 50 Hz, consistent with the displayed time.

`tools/pilot.py` drove, through [test-driver.patch](../patches/test-driver.patch) from my
Enthusia port. It reads the kart and the course's 228 section centres from guest memory,
writes nothing there and answers with pad input only
([recorded](../tests/grand-prix-race.inputs)). It started from a saved state at frame 5190,
just after GO. It used no items.

Two complete Vulkan runs (frames 5190–17500) agree in all
[50 captures](../tests/grand-prix-race-vulkan.sha256), the inputs and the whole sound file.

**Sound.** The sound chip's output for that run, 246 s at 48 kHz stereo (SHA-256
`e3e6d6a6540eebbd7a332a90386122fb0256dc484ea95721837f02afa5a2fbcb`): never silent for a measurable
stretch in the race, level steady, at most 231 clipped samples in any 10 s. Engine pitch and
music show in the spectrogram. I have not listened to it, and no real console was compared.

Loud blocks of up to 8 s at 2–5 kHz looked like a stuck voice. They are the game's own
slipstream sound (`SsSeSet`, sound 17): the block at 12.6–19.8 s starts and ends with the
game's slipstream value `ArSS`, and the game keys it off. The same sound also restarts every
40 ms for 1–2 s at the edge of the slipstream, where `ArSS` alternates each frame. The older
key-on timing (`PS2_SPU2_KON_LATE=1`) gives the same key-ons. Whether a console alternates
there too is unknown.

**Memory card.** On a blank card the game reports no data, offers to format, formats and
saves from Option → Memory Card. A new process with that card reports a successful load,
skips the language selection and keeps Screen: Wide, which I had changed before saving; the
card saved without that change still shows Normal. Race records and Auto Save are untested.

**GPU against software.** Six frames of lap 3 (14050–14300), same state and inputs, Vulkan
on an RTX 4000 SFF Ada against the software GS at 1×: 99.33–99.38% of colour values equal,
mean difference 0.05 of 255, largest 8 in five frames and 48 in one (0.002% of values over
8). `tools/compare.py` repeats this.

**Open.** Other GPUs; real-time speed. (Items, the cup, time attack, battle, the second
controller, classic mode and Wide have later entries above.) The interpreted software path is slow in races, so use
`--gs vulkan` or `--vu compile`.

**Next.** Build for Windows and drive a race in a window, then a battle race with a second
controller.

## 2026-12-23 · First milestone: the race starts

Headless Linux runner on the project server: software GS, interpreted VU1, no memory
card, scripted controller input. Not playable: nobody has driven it by hand.

### Disc

| Item | Value |
| --- | --- |
| Edition | Europe `SLES-51302`, `VER = 1.01`, `VMODE = PAL`, as planned |
| Image | 498,237,440 bytes, plain 2048-byte sectors, 243,280 sectors, 19 files |
| Image SHA-256 | `dbbe8e35e462ee5bc05dbc59b9b154e37ba5944a846a05d848a50e1de76c4ad7` |
| Boot program | `SLES_513.02`, 5,033,444 bytes, the only EE program file on the disc |
| Program SHA-256 | `39a5a12bde2be9f31588d10345495e6b2c409f9ec944b39aad95f8712986b09f` |
| Modules | `IOPRP250.IMG` and 10 IRX: SIO2MAN, PADMAN, MTAPMAN, MCMAN, MCSERV, LIBSD, MODHSYN, MODMIDI, MODMSIN, MUS |
| Data | `CDDATA0–2.DIG`, `LOGO.DSI`, two `XA/*.VSD` |

The image size is that of a CD, but its sectors are plain, so no conversion was needed.
`tools/disc.py` also converts raw 2352-byte images; that path is untested on a real one.
I did not compare the image with an independent dump database.

The program keeps a DWARF 1 debug section. `tools/symbols.py` lists 3,578 named functions
from 234 source files.

### Translation

| Pass | Instructions | Functions | Entries | Units |
| --- | --- | --- | --- | --- |
| Program only | 257,682 | 2,285 | 28,811 | 66 |
| With the named functions as entries | 339,056 | 4,063 | 32,438 | 85 |

No rejected seeds and no unsupported-instruction stops in either pass. The first pass
stopped at frame 598 on `0x002025F0`, `cardCheck` in `langselect.c`, a task reached only
through a function pointer. The second pass has had no dispatch misses up to frame 5200.

### Observed

[Route](../tests/grand-prix-pal.route), 50 Hz, 640×512 captures:

| Frames | Picture | Hashes |
| --- | --- | --- |
| 660–1020 | Language selection | `language-pal.sha256` |
| 1080–1320 | Hudson logo movie | — |
| 1380–2025 | No-card prompt | `title-pal.sha256` (from 2025) |
| 2250–2520 | 3D attract sequence | `title-pal.sha256` |
| 2655–2880 | Title | `title-pal.sha256` |
| 2920–3680 | Kart World, 1 Player, Grand Prix, character | `menu-pal.sha256` |
| 3700–5200 | Kart, White Bomber cup, Joy Park A, countdown, start | `race-start-pal.sha256` |

After GO the kart accelerates while Cross is held and crosses the start line. Lap 1/3,
position 12. The race segment drew a new picture on each of its 1,520 refreshes.

A second run of the race segment from the same state matched all 31 captures. The other
segments were run once.

### Not observed

- Steering, items, a completed lap or race, results
- Sound: no audio was captured or heard
- Memory card, second controller, other modes, classic Bomberman mode
- A GPU backend, Windows, a real window or controller
- Speed: the server is shared, so no timing was taken

The four segments were run from saved states, not as one cold boot.

### Other project

[Nanalunar/bomberman-kart-recomp](https://github.com/Nanalunar/bomberman-kart-recomp) has no
README or licence and holds generated code. I reused nothing from it.
