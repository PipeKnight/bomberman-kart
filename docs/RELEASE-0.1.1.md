# Bomberman Kart Recomp 0.1.1

In preparation, not released. Since [0.1.0](RELEASE-0.1.0.md):

- The game starts, without sound, when the computer has no usable sound driver. Before, it did not start.
- Without a sound device, light scenes such as menus no longer run 3 to 6% too fast.
- Linux: full screen fills the display on X11 without a window manager. Before, most of the picture was cut off.
- Linux with an NVIDIA card: the game notices slow copies to the card more reliably and goes on at normal speed. The rule in 0.1.0 could
  miss them.
- The setup now also prepares the graphics card, so the window stays black for less time at the first start: about 2 instead of 17 seconds
  on my busy test computer (Linux, NVIDIA). Other systems and cards are not tested.
