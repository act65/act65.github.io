"""Draw the partly explored maze for the discounting post.

    python3 code/discounting-maze/draw_maze.py

Writes assets/discounting-via-uncertainty/maze.svg. The far route is 20 corridors
long; the agent has explored the first 15, so 5 are unexplored.
"""
import os

W, H, C, M = 8, 6, 64, 28          # grid size, cell size, margin
EXPLORED_STEPS = 15                # corridors of the far route already walked

far = [(0,5),(1,5),(2,5),(3,5),(4,5),(5,5),(5,4),(5,3),(4,3),(3,3),(2,3),
       (2,2),(2,1),(3,1),(4,1),(5,1),(6,1),(7,1),(7,2),(7,3),(7,4)]
near = [(0,5),(0,4),(0,3)]
branches = [  # dead ends, to make it a maze
    [(1,5),(1,4),(1,3)], [(3,5),(3,4),(4,4)], [(5,5),(6,5),(7,5)],
    [(0,3),(0,2),(1,2),(1,1),(0,1),(0,0),(1,0),(2,0)],
    [(5,3),(5,2),(6,2),(6,3),(6,4)], [(4,3),(4,2),(3,2)],
    [(3,1),(3,0),(4,0),(5,0)], [(6,1),(6,0),(7,0)],
]
assert len(far) == 21 and len(set(far)) == 21

def edges(path): return {frozenset(e) for e in zip(path, path[1:])}
open_edges = edges(far) | edges(near)
for b in branches: open_edges |= edges(b)

explored = set(far[:EXPLORED_STEPS + 1]) | set(near)
explored |= {(1,4),(1,3),(3,4),(4,4),(6,5),(7,5),(5,2),(4,2),(3,2),(2,4)}

INK, FOG, FOGLINE, ROUTE, PAPER = "#2b2b2b", "#e4e4e4", "#9a9a9a", "#c0392b", "#ffffff"
def xy(c): return (M + c[0]*C + C/2, M + c[1]*C + C/2)

out = []
width, height = 2*M + W*C, 2*M + H*C + 62
out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" font-family="Helvetica, Arial, sans-serif">')
out.append(f'<rect width="{width}" height="{height}" fill="{PAPER}"/>')

# floors
for x in range(W):
    for y in range(H):
        fill = PAPER if (x, y) in explored else FOG
        out.append(f'<rect x="{M+x*C}" y="{M+y*C}" width="{C}" height="{C}" fill="{fill}"/>')

# walls: between every pair of neighbours that is not an open edge, and the border
def wall(x1, y1, x2, y2, known):
    if known:
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
    else:
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{FOGLINE}" stroke-width="2.5" stroke-dasharray="5 6" stroke-linecap="round"/>')

for x in range(W):
    for y in range(H):
        a = (x, y)
        # right wall
        b = (x+1, y)
        if x+1 == W or frozenset((a, b)) not in open_edges:
            known = a in explored or (x+1 < W and b in explored)
            wall(M+(x+1)*C, M+y*C, M+(x+1)*C, M+(y+1)*C, known)
        # bottom wall
        b = (x, y+1)
        if y+1 == H or frozenset((a, b)) not in open_edges:
            known = a in explored or (y+1 < H and b in explored)
            wall(M+x*C, M+(y+1)*C, M+(x+1)*C, M+(y+1)*C, known)
        if x == 0: wall(M, M+y*C, M, M+(y+1)*C, a in explored)
        if y == 0: wall(M+x*C, M, M+(x+1)*C, M, a in explored)

# routes
def poly(path, dashed, colour=ROUTE):
    pts = " ".join(f"{px:.0f},{py:.0f}" for px, py in map(xy, path))
    dash = ' stroke-dasharray="3 9"' if dashed else ''
    out.append(f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"{dash}/>')
poly(near, False, "#2471a3")
poly(far[:EXPLORED_STEPS + 1], False)
poly(far[EXPLORED_STEPS:], True)

# agent and rewards
ax, ay = xy(far[0])
out.append(f'<circle cx="{ax}" cy="{ay}" r="13" fill="{INK}"/>')
out.append(f'<text x="{ax}" y="{ay+C/2+18}" text-anchor="middle" font-size="15" fill="{INK}">agent</text>')
def reward(cell, label, colour):
    rx, ry = xy(cell)
    out.append(f'<circle cx="{rx}" cy="{ry}" r="19" fill="{PAPER}" stroke="{colour}" stroke-width="3.5"/>')
    out.append(f'<text x="{rx}" y="{ry+6}" text-anchor="middle" font-size="18" font-weight="bold" fill="{colour}">{label}</text>')
reward(near[-1], "10", "#2471a3")
reward(far[-1], "36", ROUTE)

# legend
ly = 2*M + H*C + 6
out.append(f'<rect x="{M}" y="{ly}" width="26" height="18" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')
out.append(f'<text x="{M+36}" y="{ly+14}" font-size="15" fill="{INK}">explored</text>')
out.append(f'<rect x="{M+130}" y="{ly}" width="26" height="18" fill="{FOG}" stroke="{FOGLINE}" stroke-width="2" stroke-dasharray="5 5"/>')
out.append(f'<text x="{M+166}" y="{ly+14}" font-size="15" fill="{INK}">unexplored: the agent believes it looks like this</text>')
out.append(f'<line x1="{M}" y1="{ly+38}" x2="{M+26}" y2="{ly+38}" stroke="{ROUTE}" stroke-width="4"/>')
out.append(f'<text x="{M+36}" y="{ly+43}" font-size="15" fill="{INK}">route walked</text>')
out.append(f'<line x1="{M+150}" y1="{ly+38}" x2="{M+180}" y2="{ly+38}" stroke="{ROUTE}" stroke-width="4" stroke-dasharray="3 9" stroke-linecap="round"/>')
out.append(f'<text x="{M+190}" y="{ly+43}" font-size="15" fill="{INK}">route planned, not yet walked ({len(far)-1-EXPLORED_STEPS} corridors)</text>')
out.append('</svg>')

here = os.path.dirname(os.path.abspath(__file__))
dest = os.path.join(here, "..", "..", "assets", "discounting-via-uncertainty", "maze.svg")
open(dest, "w").write("\n".join(out))
print("wrote", os.path.normpath(dest))
