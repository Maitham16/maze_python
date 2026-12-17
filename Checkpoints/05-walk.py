from math import floor, cos, sin, pi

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

for i in range(10):
    x, z = walk(x, z, angle, 0.1)
print(round(x, 2), round(z, 2))
