This version is in development. These notes grow with it.

### Changes since 0.1.2

- **RecompLauncher on Windows:** no empty console window stands beside the game any more. It can still flash up for a moment.
- **Controllers that were ignored:** a pad that the port does not know, such as an 8BitDo pad in D-input mode, joins when you press a button on it, also as player 3 or 4. If its buttons are in the wrong places, F1, Change keys, Gamepad buttons swaps them.
- **A controller that comes back** after an empty battery or a loose cable belongs to the same player as before. A message says whose controller is gone or back.
- **The players can change controllers:** F1, Change keys, Gamepad buttons, last line "Controllers".
- **Folder names on Linux:** the setup also works in a folder with `(`, `)`, `&` or an apostrophe in its path.
- **More controllers with the right buttons:** the community's list SDL_GameControllerDB comes with the game. A pad on it joins at once, also several of the same model.
- **Windows, start without a usable graphics card:** a computer with neither Direct3D 12 nor Vulkan, such as one with Intel graphics of 2013, could crash at the start. The game now says over the picture what is missing. The processor draws then, which is too slow to play.

### Known limits

As in [0.1.2](RELEASE-0.1.2.md), except for the one about the data folder's name.
