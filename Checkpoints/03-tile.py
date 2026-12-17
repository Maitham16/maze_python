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

print(tile(x, z))
print(tile(5.5, 3.5))
