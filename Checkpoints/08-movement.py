from math import floor, cos, sin, pi
import pygame as pg
import moderngl as gl
from station import Station

row = "#.....#...#"
maze = [
    "###########",
    row,
    "#####.#.#.#",
    "#...#E..#.#",
    "#.#.#####.#",
    "#.#.......#",
    "###########",
]

assert len(maze) == 7
for line in maze:
    assert len(line) == 11

start = (1.5, 1.5, 0.0)
x, z, angle = start

def tile(x, z):
    return maze[floor(z)][floor(x)]

def fits(x, z):
    r = 0.37
    for px in (x - r, x + r):
        for pz in (z - r, z + r):
            if tile(px, pz) == "#":
                return False
    return True

def walk(x, z, angle, step):
    nx = x + cos(angle) * step
    nz = z + sin(angle) * step
    if fits(nx, z):
        x = nx
    if fits(x, nz):
        z = nz
    return x, z

pg.display.init()
attr = pg.display.gl_set_attribute
attr(pg.GL_CONTEXT_MAJOR_VERSION, 3)
attr(pg.GL_CONTEXT_MINOR_VERSION, 3)
attr(pg.GL_CONTEXT_PROFILE_MASK,
     pg.GL_CONTEXT_PROFILE_CORE)
attr(pg.GL_CONTEXT_FLAGS,
     pg.GL_CONTEXT_FORWARD_COMPATIBLE_FLAG)
size = (1280, 720)
flags = pg.OPENGL | pg.DOUBLEBUF
pg.display.set_mode(size, flags)
pg.display.set_caption("Station Seven")
ctx = gl.create_context(require=330)
screen = ctx.screen
room = Station(ctx, *screen.size, maze)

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

    keys = pg.key.get_pressed()
    turn = keys[pg.K_RIGHT] - keys[pg.K_LEFT]
    angle += turn * 1.8 * dt
    drive = keys[pg.K_UP] - keys[pg.K_DOWN]
    step = drive * 1.1 * dt
    x, z = walk(x, z, angle, step)

    room.render(screen, x, z, angle, fov=83)
    pg.display.flip()

pg.quit()
