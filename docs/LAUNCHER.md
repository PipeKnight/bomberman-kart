# RecompLauncher features

[recomplauncher.json](../recomplauncher.json) claims every feature below but Mods. Since December 2026 the launcher's hub counts four features; the versions up to
0.1.2 have three of them, and "Straight to Game" was the missing one. "Tested" means what
[tools/check_profile.py](../tools/check_profile.py) did with the 0.1.0 AppImage of the trial build (`8957f79`) on Linux: it runs the profile's own commands with a real disc image,
without the launcher and without a screen. The launcher itself has not been tried, and the score on its card is unknown.

| Feature | Where in the profile | Evidence |
| --- | --- | --- |
| Easy Setup | `inputs`, `start` | The profile fits the launcher's schema and lies at the top of the Windows and macOS ZIPs, the AppImage and the tarball; `tools/check_artifacts.py` compares each with the source. The game starts and ends normally with the profile's command. |
| Settings in the Launcher | `settings` | The game started with all twelve choices: display mode, picture format, resolution, controllers, layout. How they look on a screen is untested. |
| Save Backups | `saves` | The memory card and `keys.ini` lie where the profile says. The card keeps options and records after a restart. Quick saves are not included, and restoring a backup is untested. |
| Setup Step | `prepare` | It builds the game without a window, prints rising progress and ends with code 0. The next start uses the finished build. |
| Checks the Player's Copy | `inputs.check` | The profile names the serial `SLES-51302` and the file `CDDATA0.DIG`. The setup refuses a wrong file with the `wrong-input game` line that makes the launcher ask again. |
| Straight to Game | `start.opens` | For 1.0.0. With the profile's start line the finished 0.1.2 AppImage shows no window but the game's. The Windows program now leaves no console window beside the game ([STATUS](STATUS.md)); tried under Wine with a stand-in for the game. |
| Mods | - | Not claimed. The port has no mod support. |
