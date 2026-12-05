"""Contact sheets for the big pieces (camp, castle)."""
import numpy as np
from artkit.core import Canvas, Tile, lin
from artkit import camp as kcamp, fire, lumber
from artkit.castle import castle as make_castle
from demo import finish


def camp(rng, path):
    t = Tile(1500, 700, ss=2)
    g = 600
    t.rect(0, g, 1500, 700, (40, 32, 28))
    pts = {}
    pts['spar'] = kcamp.spar_tree(t, 130, g, 420, rng, skyline=(520, 380))
    pts['der'] = kcamp.derrick(t, 420, g, 260, rng)
    pts['mill'] = kcamp.sawmill(t, 800, g, 330, rng)
    pts['wig'] = kcamp.wigwam_burner(t, 1080, g, 230, rng)
    pts['donk'] = kcamp.donkey_engine(t, 1280, g, 130, rng)
    pts['tow'] = kcamp.launch_tower(t, 1430, g, 300, rng)
    pts['bon'] = kcamp.bonfire_logs(t, 620, 670, 60, rng)
    for i in range(6):
        kcamp.worker(t, 560 + i * 37, g + 30, 34, rng)
    kcamp.lantern_post(t, 980, g, 70, rng)
    kcamp.tent(t, 250, g + 40, 90, rng)
    kcamp.trestle(t, 880, 470, 1500, 430, lambda x: g, rng, bents=10, width=3)
    c = Canvas(1500, 700)
    c.stamp(t.sprite(0, 0), 0, 0)
    c.stamp(fire.flame(70, 110, rng, tongues=4), *pts['bon']['fire'])
    c.stamp(fire.flame(50, 90, rng, tongues=3), *pts['wig']['fire'])
    fire.embers(c, *pts['wig']['fire'], 15, 160, 60, rng)
    c.stamp(fire.smoke(120, 260, rng, drift=.6), *pts['donk']['smoke'])
    c.stamp(fire.smoke(120, 300, rng, drift=.6), *pts['mill']['smoke'])
    finish(c, path=path, ambient=(.10, .12, .2), light=((20, 2.0), (90, 5.0)))


def castle(rng, path, U=1100):
    spr, info = make_castle(U, rng)
    c = Canvas(spr.w, spr.h)
    c.stamp(spr, spr.ax, spr.ay)
    finish(c, path=path, exposure=1.2, ambient=(.03, .04, .08),
           light=((U * .01, 1.2), (U * .04, 2.5), (U * .15, 4.0)), bloom=((U * .004, .25), (U * .02, .2), (U * .08, .15)))


