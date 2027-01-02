# Acceptance

Everything is open until a dated entry in [STATUS](STATUS.md) names its evidence. Items ticked with one version
were not all repeated with later ones.

## First milestone

- [x] Disc identified by contents; layout, boot program and modules recorded
- [x] Boot program translated; coverage, rejected seeds and unsupported instructions recorded
- [x] First visible picture
- [x] Title screen or menu, with hashed deterministic captures
- [x] First drivable event 

## Later

- [x] Finished Grand Prix race, with results (scripted pad input, Linux, headless)
- [x] The same race from one cold boot, without a saved state
- [x] Save, full exit and reload (options and language)
- [x] Whole Grand Prix cup with total result and podium; items used
- [x] Save and reload a Time Attack record
- [x] The eight courses open at first, raced with four players (software, headless)
- [ ] The courses that are locked at first
- [x] The five Challenge Games played to a result with four controllers, TYPE 1 (scripted, software renderer)
- [x] Random Challenge played from the menu to the podium with four controllers (scripted, software renderer)
- [ ] Auto Save; load a saved ghost
- [x] Two-player battle race; each pad moves its own kart
- [x] Wide mode in menus and at the race start (software, viewed at 16:9)
- [x] A whole race in Wide mode at 4x (graphics card, no window)
- [x] 16:9 from the F1 menu while driving, kept for the next start, with quick saves of the other format and of older versions (window, software renderer)
- [x] 16:9 with two players, one view above the other and side by side (software, headless)
- [x] 16:9 on a graphics card (NVIDIA with Vulkan, window, 1x and 2x)
- [x] 16:9 at 3x in a race (NVIDIA with Vulkan, window)
- [ ] 16:9 at 4x, and on a real screen
- [x] Display settings in the F1 menu: window size, VSync, less input lag, show speed, kept for the next start (window, SDL and WebGPU drawn by the processor)
- [x] VSync, less input lag and show speed in the F1 menu on a graphics card (NVIDIA with Vulkan, window)
- [ ] Display settings on a real Windows PC and a Mac
- [x] No compiler left after the game is closed, ended by force or crashes while it compiles (Linux, window)
- [ ] The same on Windows and a Mac
- [x] Time Attack race with name entry
- [x] Classic Bomberman match to its result; each of two pads moves its own bomber (software, headless)
- [x] Classic Single Battle with four pads through a multitap (software, headless)
- [x] Classic Tag Battle with four pads to its result (software, headless)
- [x] Classic Tandem Battle with four pads to its result (software, headless)
- [ ] Classic mode: other stages; a match with three pads
- [x] Battle Race with four pads through a multitap, to its result (software, headless)
- [x] Multitap chosen in the F1 menu, in `keys.ini` or with an option (virtual controllers)
- [ ] Multitap with real controllers
- [x] 60 pictures a second: race clock, four of the Challenge Games, a classic round, music, saves (software, without a window)
- [x] A whole race at 60 over three laps by the test driver, and the start of one in a window on a graphics card
- [ ] 60 pictures a second played on a screen; lap records and ghosts at 60
- [x] Four pads without a known button layout, each driving its own kart (virtual controllers, software)
- [x] Four pads whose layout only the list of controllers gives, each with its own accelerator; the list missing or broken (virtual controllers, software)
- [x] Controllers pulled out in a race come back to their own players; the players change controllers in the F1 menu (four virtual controllers, software)
- [x] Player setup from package files on Linux: raw image, build, vector programs, two starts (no screen)
- [x] Setup and start in a folder with brackets, an ampersand and an apostrophe in its name (Linux, software, no screen)
- [x] Start without a usable graphics card: the software renderer draws and a note says why (Linux)
- [ ] The same on Windows
- [ ] Sound, music and movies checked by ear and against a console
- [ ] Finished race on Windows in a window, driven by hand
- [x] Windows, Linux and macOS packages built from one commit and checked without a disc (`6c2e44b`)
- [x] The cover art as icon in all finished packages
- [x] Icon (the earlier drawing), version and launcher profile in all finished packages ([trial build of 0.1.0](https://github.com/PipeKnight/bomberman-kart/actions/runs/51643625973), `8957f79`)
- [x] Setup from a real disc with the 0.1.0 AppImage, and a start with every launcher setting (no screen)
- [x] Setup from a real disc with the 0.1.1 AppImage, and from power-on into a race (virtual screen, a program pressed the keys)
- [x] Update from 0.1.0 to 0.1.1 on Linux: memory card, keys and a quick save stay and work
- [x] Setup from a real disc with the Windows package's scripts, Python and compiler under Wine, `.iso` and raw `.bin`
- [x] The Windows EXE itself with a real disc under Wine: right disc accepted, others refused, setup begins (0.1.1 and 0.1.2)
- [x] Setup on Linux with only SteamOS's programs in reach, and from power-on into a race (the 0.1.2 AppImage, virtual screen)
- [x] Update from 0.1.1 to 0.1.2 on Linux: memory card, keys and a quick save stay and work
- [x] The game's own save with the card writer of 1.0.0: same pictures and same card as 0.1.2, but for the time of the save (software, no screen)
- [x] Update from 1.0.2 to 1.0.3 on Linux and with the Windows EXE under Wine: memory card, keys and a quick save stay
- [x] Whole setup from a real disc with the Windows EXE of 1.0.3 under Wine, and the move to another drive
- [x] All vector programs of the boot program prepared by the setup; the first race, Tag and Tandem Battle compile none (Linux, software renderer, sources after 1.0.3)
- [x] The setup goes on with a compiler that fails while it prepares vector programs (Linux, sources after 1.0.3)
- [ ] A real SteamOS, a Radeon card
- [ ] The game set up and started on a real Windows PC and a Mac
- [ ] RecompLauncher: 4 of 4 features on the published card (the hub's scale of 26 December 2026; up to 0.1.2 it is 3 of 4). [What is claimed](LAUNCHER.md) is tested without the launcher

## Before 1.0.4, with the finished files and the real disc

What changed since 1.0.3 and is not proven yet. None of it needs a graphics card.

- [x] **The disc read beside the game** ([patch](../patches/disc-beside.patch)): film and way into the first race the same with and without it, also on a made-up slow disk, and a recording that repeats
- [x] The setup of the Linux package: 139 vector programs made, none added by the unseen race, and nothing compiled in a Grand Prix race
- [x] Nothing compiled in Speed Race, Battle Race, Time Attack, Random Challenge, Football (a Challenge Game) and a four-player race; short looks. Tag and Tandem Battle did this with the sources
- [x] Battle Race and Time Attack give the same pictures as with 1.0.3 (both differ from their recordings of 23 December)
- [x] **At 50 as before:** the recorded Grand Prix race gives the sound and the cycles of 1.0.3 and the recorded pictures
- [ ] **The Windows EXE under Wine:** it takes the real `.iso` and `.bin` in the start window and refuses another game; a whole setup; each setting of the window reaches the game.
- [x] **The update from 1.0.3** on Linux: memory card, `keys.ini` and a quick save stay, and the quick save loads
- [ ] The update from 1.0.3 with the Windows EXE: the same, and the start window shows the remembered disc image
- [x] The files against the commit, their checksums, every setting of the RecompLauncher profile, and the three refused second starts.

On a graphics card, as soon as there is one: a race at 60 in a window, and the F1 menu while driving. The graphics code got only timers for the log and the new rule for Auto since 1.0.3. Auto needs a card too. `tests/pc_check.py` does this on Windows, together with the setup from the real disc.
