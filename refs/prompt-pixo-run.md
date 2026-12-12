Create a Space with a game for my Muse Charm: "Pixo Run", an original 8-bit style platformer auto-runner with an endless world. The character runs right on its own and I only control the jump with taps.

SCREEN (follow it to the pixel)
The screen is 480x480 px, with rounded corners of radius 144 and a teardrop-shaped notch at the top center for the camera. Coordinates in px with the origin at the top left:
- SAFE x 48 to 432, y 48 to 432: everything that is read or touched goes here.
- NOTCH x 176 to 304, y 0 to 64: the camera zone, nothing important goes there.
- BAND y 144 to 336: the only strip that is fully visible from edge to edge.
- At the top (y 0 to 64) the system shows the page name and status. At the bottom (y 432 to 480) are the page buttons and dots.

SCALE AND LAYOUT
- Draw on an internal 160x160 canvas and scale it exactly 3x to 480x480, with crisp pixel art and no smoothing (imageSmoothingEnabled = false, image-rendering: pixelated). 16x16 internal tiles = 48x48 on screen.
- The background fills the full 480x480. Whatever the corners or the notch cover is decoration only.
- The ground surface is at y = 336. Below it, the dirt continues to the bottom, darker so it does not compete with the system buttons.
- Pixo runs fixed at x = 96 and sees about 7 tiles ahead.
- Everything playable (platforms, spikes, enemies, gems, lava) goes between y 144 and 336. With a double jump, the top of Pixo reaches exactly y = 144.
- If the view is not 480x480 (for example, in the phone app), center the square and scale it as large as it fits without distorting it.

CONTROLS (2-inch touch screen)
- Tap anywhere = jump, at the instant of the touch (pointerdown or touchstart, never click), without waiting for release.
- A second tap in the air = double jump.
- Nothing is dragged or held: swipe belongs to the system and changes the screen.
- Coyote time of about 80 ms and a jump buffer of about 100 ms so it feels tight.

CHARACTER AND STYLE (all original, no existing characters or games)
- Pixo is a small explorer, 16x16 internal px, with a red cap, a yellow scarf that waves while running and brown boots.
- Animations: run (3 frames), jump, fall and die, plus a squash on landing and a small dust puff on jumping.
- Limited NES-style palette, at most 4 colors per sprite and per tile. All art is drawn from code, no external images.
- 2-layer parallax (distant mountains and clouds) that moves slower than the ground.

ENDLESS WORLD
- Procedural generation in chunks 10 tiles wide, with 2 chunks of buffer ahead. Chunks that leave on the left are destroyed.
- Patterns: flat ground, gaps, steps, floating platforms, spikes and enemies.
- Every chunk must be passable: compute the maximum gap width and maximum height from the current speed and the jump physics, and never generate anything bigger. In worlds 1 and 2 everything can be cleared with a single jump; from world 3 on, some stretches need a double jump.
- Speed rises slowly from 2.5 to 5 screen px per frame (0.85 to 1.7 internal px), with subpixel position and always drawn on whole pixels. The density of gaps and enemies also rises with distance.
- Random seed per run. 1 tile = 1 meter.

WORLDS
Every 250 meters the world changes and, for 2 seconds, the meter counter is replaced by "WORLD 2", "WORLD 3", etc. The screen is OLED: pure black looks better and uses less battery. Each world has its own palette and its own tile set:
1. Meadow at sunset (oranges and greens)
2. Crystal cave (pure black background, purples and turquoise)
3. Forest at night (pure black background, blues and yellow fireflies)
4. Tundra (light blues and light grays, no large white areas; the slippery ground lengthens the landing)
5. Volcano (reds and blacks, lava columns that rise and fall without leaving y 144 to 336)
After world 5 the cycle repeats with more speed and more obstacles.

ENEMIES AND GEMS (original)
- A moss ball that walks slowly toward Pixo. Can be stomped.
- A bat that swings back and forth in the air. Can be stomped.
- A rock hedgehog with spikes. Cannot be stomped, only dodged.
- Landing on a stompable enemy defeats it and gives an extra bounce. Touching it from the side is death.
- Gems in arcs over the gaps, to reward the risky jump. Every 25 gems, Pixo gets a shield that absorbs one hit and shows as a glow around him, without adding anything to the HUD.

HUD AND FLOW
- During play only the meters traveled are shown, centered in y 72 to 114, with 42 px tall pixel digits and a dark outline.
- Minimum text height 21 px (5x7 pixel font at 3x); important text at 42 px. Always inside SAFE and below y = 72.
- Start: "PIXO RUN" large, Pixo running in place on the ground (blinking now and then) and "TAP" blinking.
- Death: falling into a gap, touching a spike or lava, or hitting an enemy from the side. Short screen shake and a game over screen inside SAFE with meters, gems and best score. The retry tap is accepted 500 ms after dying, so a late jump does not restart by accident.
- The best score is saved between visits.
- Pause when the Space stops being visible (round button or screen change) and, on return, a countdown from 3 to 1.

SOUND
Synthesized chiptune (square, triangle and noise waves), no audio files: an original looping melody, different per world, and effects for jump, double jump, gem, enemy stomp, death and a short jingle when the world changes. Audio starts on the first tap. Do not add a volume control: the Charm has physical buttons for that.

TECHNICAL
- Loop with a fixed 60 Hz timestep, decoupled from drawing. AABB collisions against tiles.
- All screen measurements in a config block at the top of the code.
- A constant DEBUG = false that, when true, draws the outlines of SAFE (green), BAND (blue) and NOTCH (red) to check that nothing spills out.
