# Station Seven · Build a 3D maze in Python

Can you find the exit? Turn one dot into a wall and try the same route again. This is the project from Kilizu’s step-by-step Python maze tutorial.

[Download the starter ZIP](https://github.com/Maitham16/python-3d-maze/releases/download/v1.0.0/station-seven-starter.zip) · [Download the complete project](https://github.com/Maitham16/python-3d-maze/releases/download/v1.0.0/station-seven-complete.zip)

## Follow the video

1. Download the starter ZIP above and extract it. On Windows, right-click the ZIP and choose **Extract All**. On a Mac, double-click it.
2. In VS Code, choose **File → Open Folder** and select **Starter**. Open the empty `maze.py`. Keep the other files beside it. They draw the walls, lighting and reflections.
3. Follow the [written walkthrough](Build%20the%20maze%20step%20by%20step.md) as you watch. You’ll write the map, movement, collision checks, game loop and camera controls, then make the exit glow when you win.

The first five checkpoints use Python alone. To see the maze in 3D, use Python 3.13 on a desktop with OpenGL 3.3 support. The [setup guide](Read%20me%20first.md) includes Mac and Windows commands, controls and solutions to common errors.

## Play the finished game

Download the complete project, extract it, and open the **Finished** folder in VS Code. Choose **Terminal → New Terminal** and run the commands for your computer.

### macOS

~~~
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python maze.py
~~~

### Windows PowerShell

~~~
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe maze.py
~~~

Use **Up** and **Down** to move, **Left** and **Right** to turn, **Tab** for the map, **R** to restart and **Escape** to quit. The project was tested on macOS with Apple M3 graphics. The Windows commands have not been tested on Windows.

## Explore the project

- [Starter](Starter/) contains an empty game file and the graphics module.
- [Finished](Finished/) contains the playable game.
- [Checkpoints](Checkpoints/) contains nine stages. Copy any stage into the game file in your working Starter folder to resume there. Save your own changes first.
- [How the graphics work](How%20the%20graphics%20work.md) explains the lighting, reflections and overhead view.

You can also download the whole repository from the green **Code** menu by choosing **Download ZIP**. An account is optional.
