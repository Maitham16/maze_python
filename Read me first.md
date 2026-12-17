# Station Seven • Make your first 3D maze in Python

Can you find the exit when one dot moves? Build the game in `maze.py`, play it, then edit the hallway and run it again.

## Choose a folder

**Starter** contains an empty `maze.py`, the Station rendering code, its shaders and a short list of packages. Open this folder in VS Code to follow the video. Your game belongs in the empty file. The renderer draws a grid and a camera position you supply. It has no player controls, collision logic, game loop or win condition.

**Finished** has the exact working game, ready to run with the same dependencies. Use this folder to play straight away.

**Checkpoints** contains a separate copy of the code at each test. To resume, copy the contents of the relevant file into your own `maze.py` after saving your work. The graphics examples need to sit alongside `station.py` and the three shader files.

## Start with Python alone

The first five checks need only Python. These commands assume Python 3.13 is installed. In VS Code, choose **File → Open Folder** and open Starter. Choose **Terminal → New Terminal**. In the terminal, the current folder should contain `maze.py`.

| macOS | Windows PowerShell |
|---|---|
| `python3.13 --version` | `py -3.13 --version` |
| `python3.13 maze.py` | `py -3.13 maze.py` |

If `python3 --version` already shows 3.13, you can use `python3` in place of `python3.13`. Save before every run.

## Add the graphics

Pick either Starter or Finished and run the commands inside that folder. Each project can have its own environment. The first installation needs a network connection. The game itself runs locally.

On macOS, use Terminal or the VS Code terminal.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python maze.py
```

On Windows, use PowerShell. These commands call the environment directly, so no change to the PowerShell execution policy is necessary.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe maze.py
```

In a new macOS terminal, use `source .venv/bin/activate` again, or call `.venv/bin/python maze.py`. Use a desktop with an OpenGL 3.3 core graphics driver. The game was tested on a Mac with Apple M3 graphics and Python 3.13. Windows commands are provided for convenience and have not been tested on a Windows machine.

## Check your work

| File | Expected result |
|---|---|
| 01-row | The hallway, then one dot. Change the third dot to a hash to see the second answer change. Restore it. |
| 02-map | Seven rows, then the letter E. |
| 03-tile | A dot, then E. The assertions catch a missing row or character. |
| 04-corners | True, then False. The center at 1.2 leaves too little room for the left edge. |
| 05-walk | 2.5 1.5. Ten steps of 0.1 have moved you one square east. |
| 06-camera | The corridor appears for two seconds and the window closes. |
| 07-loop | The window stays open. Use Escape or close the window. |
| 08-movement | All four arrow keys work. A wall stops forward movement. |
| 09-game | Tab switches to the cutaway view. R returns to the start. The green glow and the title confirm victory. |

## Play and change the route

Move with Up and Down. Turn with Left and Right. Briefly tap Tab to look down on the map. R resets everything. Escape closes the window. The arrow keys operate while the game window has focus.

The direct route is straight ahead until the last square before the orange hatch. Turn right a quarter turn, then walk to the green exit. Remain near the center of the corridor as you turn. If you miss the corner, tap Tab to see your position. You can use the map while moving.

Close the game before editing. Change just the string assigned to `row`, save and start again.

| Layout | Row | Prediction |
|---|---|---|
| Original | `"#.....#...#"` | Exit around the bend |
| Blocked | `"#..#..#...#"` | Stops on the second open square |
| Extra passage | `"#.........#"` | Continues past the turn into a longer passage |

Keep the outside walls closed and leave the starting location open. Keep the E in its original spot for this camera and exit-door design. Our collision test relies on a closed border, and our maximum move per frame is 0.055 squares. Jumping a whole square in one step could skip a wall.

## If something goes wrong

**ModuleNotFoundError** usually means the current Python is missing the packages. Run the install command and the game with the same Python executable. If the missing module is station, confirm that you opened Starter or Finished and left `station.py` beside `maze.py`.

**AssertionError** means the grid has the wrong number of rows or a row has the wrong width. Count 7 rows and 11 characters per row. Check every comma.

**A frozen window** often means the event loop is not running. Compare indentation with checkpoint 07. The call to flip is inside the main loop, outside the event loop and outside the two camera branches.

**A graphics context error** means the requested graphics profile is unavailable in that environment. Check the display attributes before `set_mode`, use a supported local desktop graphics driver, and keep the three shaders next to the renderer.

The appendix explains how the rendering files turn the cells into a lit corridor.
