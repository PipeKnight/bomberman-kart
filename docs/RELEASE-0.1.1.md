# Bomberman Kart Recomp 0.1.1

In preparation, not released. Since [0.1.0](RELEASE-0.1.0.md):

- The game starts, without sound, when the computer has no usable sound driver. Before, it did not start.
- Without a sound device, light scenes such as menus no longer run 3 to 6% too fast.
- Linux: full screen fills the display on X11 without a window manager. Before, most of the picture was cut off.
- Linux with an NVIDIA card: some starts copy pictures to the card very slowly. The game now notices this in more cases than 0.1.0 and takes another
  way, for textures too. I have not seen the fault in this game, so the speed after a real change is not measured here.
- The setup now also prepares the graphics card, so the window stays black for less time at the first start: about 2 instead of 17 seconds
  on my busy test computer (Linux, NVIDIA). Other systems and cards are not tested.
