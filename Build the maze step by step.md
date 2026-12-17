# Build Station Seven one piece at a time

Can you find the exit? The green door is around the first corner. In a moment you will be able to make the door unreachable by changing one character. By the end you will have a game with steering, collision detection, a second camera, a win condition and a restart key.

Start with Python 3.13 and VS Code. Open **Starter** as your folder and open the empty `maze.py`. Use the same file throughout. Save before every run. Compare your work with the numbered checkpoints if your result looks different.

## 1. Make a hallway from text

Type the first line. Each dot stands for open floor. A hash inside the quotes is a solid wall. The quotes make the whole row a single string. The equals sign stores it under the name `row`.

```python
row = "#.....#...#"
```

Add the two print calls underneath. One displays the whole string. The other displays just the character at index 3.

```python
print(row)
print(row[3])
```

Choose **Terminal → New Terminal**. Run `python3.13 maze.py` on macOS or `py -3.13 maze.py` in Windows PowerShell. You should see the following output.

```text
#.....#...#
.
```

The first wall occupies index zero. You're standing on the first dot at index one. One step forward takes you to two, a second step to three.

Try changing the third dot to a hash. Save and run again. The second answer becomes a hash. Restore the dot.

[Compare your file with checkpoint 1](Checkpoints/01-row.py)

## 2. Build the map

Delete the two print calls. Below the original row, create a list. A list keeps these seven strings in order. Use the existing variable as the second item. The line containing `row,` has no quotation marks because we need its value.

```python
maze = [
    "###########",
    row,
    "#####.#.#.#",
    "#...#E..#.#",
    "#.#.#####.#",
    "#.#.......#",
    "###########",
]
```

The first opening on the next line sits below the last dot of the first passage. That gives the player a right turn. The capital E below that opening marks the goal.

Add this temporary test. After a colon, indent four spaces to put the first print inside the loop. The last line begins at the left margin, so it runs once after the loop finishes.

```python
for line in maze:
    print(line)
print(maze[3][5])
```

Run the file. You should see the map and one more E below it. Read `maze[3][5]` from left to right. Find row 3, then find column 5 within that row. Both start at zero.

```text
###########
#.....#...#
#####.#.#.#
#...#E..#.#
#.#.#####.#
#.#.......#
###########
E
```

[Compare your file with checkpoint 2](Checkpoints/02-map.py)

## 3. Put the player in a square

Replace the loop and the final print with these checks. A double equals sign compares two values. An assertion stops a normal Python run if its condition is false.

```python
assert len(maze) == 7
for line in maze:
    assert len(line) == 11
```

Deliberately drop one hash from the last row and run. You should see `AssertionError`. Restore it. If the file runs silently, the row count and widths passed. Every outside edge must stay closed.

Add a starting position and angle below the checks.

```python
start = (1.5, 1.5, 0.0)
x, z, angle = start
```

The tuple holds all three starting values. X grows toward the right. Z grows down the map. Y is reserved for height. Halfway between 1 and 2 is 1.5, so our player stands in the center of the square. Angle zero faces east.

Insert this import at the **top** of the file. The math module comes with Python.

```python
from math import floor, cos, sin, pi
```

Below the starting position, define a function. `floor(1.9)` gives 1. Crossing 2.0 changes the result to 2. That turns a continuous position into an integer grid index. Z chooses the row, X the column.

```python
def tile(x, z):
    return maze[floor(z)][floor(x)]
```

Add these temporary lines at the left margin. Run and check for a dot and E. If you see a wall as the second result, check the order of your two indexes.

```python
print(tile(x, z))
print(tile(5.5, 3.5))
```


[Compare your file with checkpoint 3](Checkpoints/03-tile.py)

## 4. Keep all four corners clear

Remove the two temporary prints. Imagine the player standing inside a small square. We need some distance between the camera and a solid wall. The value 0.37 is the distance from the center to each side of the player's square.

```python
def fits(x, z):
    r = 0.37
    for px in (x - r, x + r):
        for pz in (z - r, z + r):
            if tile(px, pz) == "#":
                return False
    return True
```

The first loop visits the left and right sides. The second visits the front and back edges. Their combinations are the four corners. A single blocked corner makes the entire move unsafe. `return True` belongs outside both loops. If it were inside, a safe first corner could hide an unsafe second one.

Test it at two locations.

```python
print(fits(1.5, 1.5))
print(fits(1.2, 1.5))
```

The output is True, then False. The center at 1.2 is in the open passage, but subtracting 0.37 puts its left edge at 0.83 inside column zero.

[Compare your file with checkpoint 4](Checkpoints/04-corners.py)

## 5. Turn an angle into movement

Replace the two prints with this function.

```python
def walk(x, z, angle, step):
    nx = x + cos(angle) * step
    nz = z + sin(angle) * step
    if fits(nx, z):
        x = nx
    if fits(x, nz):
        z = nz
    return x, z
```

Cosine tells us the horizontal part of the step and sine gives the vertical part on the map. Facing east, the pair is approximately (1, 0). After a right turn of pi divided by two radians, it is approximately (0, 1).

Try X on its own first. Use the accepted X when trying Z. If a wall blocks one direction the other direction can still work. That's why a diagonal approach lets you slide along a wall.

Add the test below. A loop over `range(10)` performs ten small steps. Each result becomes the next input. We round only for printing.

```python
for i in range(10):
    x, z = walk(x, z, angle, 0.1)
print(round(x, 2), round(z, 2))
```

Run the file. Expect `2.5 1.5`. We moved one square to the right and stayed in the same row. Remove this temporary loop and print before starting the graphics.

[Compare your file with checkpoint 5](Checkpoints/05-walk.py)

## 6. Open a 3D window

In the same folder, make an isolated Python environment. The first command creates the local environment, the second makes it active and the third installs just the packages listed in the starter. Use the [Windows commands](Read%20me%20first.md) if needed.

```sh
python3.13 --version
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Add the three imports beneath the math import. The lowercase station is a file. The capitalized Station is the class defined in that file.

```python
import pygame as pg
import moderngl as gl
from station import Station
```

Pygame supplies the window, keyboard and clock. ModernGL gives Python access to OpenGL. The included Station source uses NumPy to prepare the shapes and the shader files to light them. [Follow one square through the renderer](How%20the%20graphics%20work.md).

Return to the bottom of the file. Initialize the display. Store the function itself in `attr` without calling it. Then use that shorter name to request an OpenGL 3.3 core context that works on the Mac.

```python
pg.display.init()
attr = pg.display.gl_set_attribute
attr(pg.GL_CONTEXT_MAJOR_VERSION, 3)
attr(pg.GL_CONTEXT_MINOR_VERSION, 3)
attr(pg.GL_CONTEXT_PROFILE_MASK,
     pg.GL_CONTEXT_PROFILE_CORE)
attr(pg.GL_CONTEXT_FLAGS,
     pg.GL_CONTEXT_FORWARD_COMPATIBLE_FLAG)
```

Choose a size, combine the two flags with the vertical bar, and create the window. Double buffering lets you finish drawing before showing a frame.

```python
size = (1280, 720)
flags = pg.OPENGL | pg.DOUBLEBUF
pg.display.set_mode(size, flags)
pg.display.set_caption("Station Seven")
```

Connect to the OpenGL context. The screen object represents the window's drawing surface. The star before `screen.size` supplies the two dimensions separately. Pass in the same maze used for collisions.

```python
ctx = gl.create_context(require=330)
screen = ctx.screen
room = Station(ctx, *screen.size, maze)
```

Render at the player's position and angle with an 83-degree horizontal field of view. Flip the display. Wait two seconds and close the window.

```python
room.render(screen, x, z, angle, fov=83)
pg.display.flip()
pg.time.wait(2000)
pg.quit()
```

Save and run `python maze.py` in the active environment. The hallway will appear for two seconds. That short display is intentional.

[Compare your file with checkpoint 6](Checkpoints/06-camera.py)

## 7. Make it run until Escape

Replace the last four lines, beginning with `room.render`, with the following code.

```python
clock = pg.time.Clock()
running = True

while running:
    dt = min(clock.tick(60) / 1000, 0.05)
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_ESCAPE:
                running = False

    room.render(screen, x, z, angle, fov=83)
    pg.display.flip()

pg.quit()
```

The clock targets up to 60 frames per second. It returns elapsed milliseconds. Divide by 1000 to get seconds. Taking the smaller of the elapsed time and 0.05 limits the distance a slow frame can move us.

The event loop handles closing the window and pressing Escape. The draw call and the flip happen once per frame, even when there are no events. Keep both at four spaces. The quit call at the left margin runs after the main loop ends.

Save and run again. The window stays up. Press Escape and the terminal comes back.

[Compare your file with checkpoint 7](Checkpoints/07-loop.py)

## 8. Steer with the arrow keys

Find the render call inside the loop. Insert this block **just above it**. Give the first line four spaces.

```python
    keys = pg.key.get_pressed()
    turn = keys[pg.K_RIGHT] - keys[pg.K_LEFT]
    angle += turn * 1.8 * dt
    drive = keys[pg.K_UP] - keys[pg.K_DOWN]
    step = drive * 1.1 * dt
    x, z = walk(x, z, angle, step)
```

A held key acts like one and a released key like zero. Right minus left gives a positive or negative turn. Both held together give zero. Multiplying by elapsed seconds keeps movement tied to time. At 1.1 squares per second and a maximum time step of 0.05, one frame moves at most 0.055 squares.

Run the game. Hold Up. Turn with Right, and try Down to back away. Press against a wall at a slight angle and watch the motion along it. Exit with Escape.

[Compare your file with checkpoint 8](Checkpoints/08-movement.py)

## 9. Add a map, a restart key and a finish

**Remember two states.** Insert these lines just below `running = True`, above the main loop.

```python
overhead = False
won = False
```

**Handle Tab and R.** Put the next block just after the Escape branch. The first if lines up with the Escape check, twelve spaces in. Tab reverses the selected view once per press. R gets a clean copy of the position and heading and resets both flags.

```python
            if event.key == pg.K_TAB:
                overhead = not overhead
            if event.key == pg.K_r:
                x, z, angle = start
                overhead = False
                won = False
                pg.display.set_caption("Station Seven")
```

**Stop walking when you win.** Leave the three keyboard and turning lines in place. Replace the three lines from `drive` to the call to `walk` with this block. By keeping the turn outside the condition, we can still look around after finishing.

```python
    if not won:
        drive = keys[pg.K_UP] - keys[pg.K_DOWN]
        step = drive * 1.1 * dt
        x, z = walk(x, z, angle, step)
        if tile(x, z) == "E":
            won = True
            overhead = False
            angle = pi / 2
            pg.display.set_caption("Exit reached!")
```

The exit test runs after the move. Entering E switches to the player's camera, faces the green door and changes the title. Keeping the original start tuple lets us play again without reloading the level.

**Draw the selected view.** Replace the final render call and everything below it with these lines.

```python
    t = pg.time.get_ticks() / 1000
    if overhead:
        room.render(screen, 5.5, 7.4, -pi / 2,
                    height=42, pitch=-1.13,
                    fov=79, aim_at=(x, z))
    else:
        room.render(screen, x, z, angle,
                    fov=83, time=t, power=won)
    pg.display.flip()

pg.quit()
```

The overhead camera sits above and slightly beyond the center of the level. Its yaw points back up the map. A downward pitch reveals the interior. `aim_at` puts a gold light at the player's position. In first person, elapsed time animates the light and `power=won` enables the green pulse when you reach the exit. Both branches share one flip.

[Compare your file with checkpoint 9](Checkpoints/09-game.py)

## Test the opening yourself

1. Save and run. Tap Tab and watch the marker move along row one. Press R. The original hallway returns.
2. Quit, replace the third dot in the first passage with a hash and save. Your line should now read `row = "#..#..#...#"`. Run again. Up takes you toward the wall and stops you in column two.
3. Restore `row = "#.....#...#"` and run again. Walk to the last square before the orange hatch and turn right. Enter the green exit square. The window title changes, the light comes on and walking stops.
4. Press R. Try the route again. Escape closes the window.
5. For an extra challenge, use `row = "#.........#"`. Walk past the turn. You can now explore the longer passage. Keep the two outside walls intact.

[Open the finished game source](Finished/maze.py) · [Setup and troubleshooting](Read%20me%20first.md)
