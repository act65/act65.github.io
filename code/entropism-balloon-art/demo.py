"""Contact sheets for each tool, so they can be judged and reused in isolation.

    python3 demo.py balloons|fire|lumber|camp|castle|sky [out.png] [--seed N]
"""
import sys, math
import numpy as np
from artkit.core import Canvas, Tile, tonemap, save, lin
from artkit import fire, lumber, balloon, sky


def finish(c, bg=None, path='demo.png', exposure=1.3, **kw):
    if bg is None:
        bg = np.zeros((c.h, c.w, 3), np.float32) + lin((10, 14, 30))
    kw.setdefault('light', ((14, 2.5), (60, 3.0)))
    kw.setdefault('bloom', ((4, .25), (20, .25)))
    img = c.finish(bg, **kw)
    save(tonemap(img, exposure), path)
    print('wrote', path)


def balloons(rng, path):
    c = Canvas(1500, 1100)
    pats = balloon.PATTERNS[1:] + ['patch']
    for i, p in enumerate(pats):
        st = balloon.Style.random(rng, glow=[1, .8, 1, .5, 1, .9, 1, .15][i], payload='logs' if i % 3 else 'none')
        st.pattern = p
        if p == 'patch':
            st.palette, st.wear, st.bands = balloon.CANVAS, .7, 5
        c.stamp(balloon.balloon(250, st, rng), 190 + (i % 4) * 370, 170 + (i // 4) * 480)
    fl = balloon.Fleet(rng, n=24)
    for i in range(60):
        D = 4 + 50 * (i / 60) ** 2
        c.stamp(fl.get(i, D), 30 + i * 24.5, 1030 - D * .3)
    finish(c, path=path)


def fires(rng, path):
    c = Canvas(1500, 700)
    x = 90
    for (w, h, kw) in [(90, 160, {}), (160, 260, dict(tongues=5)), (220, 200, dict(tongues=7, turb=.5)),
                       (120, 330, dict(tongues=2, lean=.3)), (60, 60, {}), (30, 40, {})]:
        c.stamp(fire.flame(w, h, rng, **kw), x + w / 2, 420)
        x += w + 40
    for i in range(4):
        c.stamp(fire.jet(40 + 12 * i, 150 + 40 * i, rng), 1020 + i * 90, 420)
    fire.embers(c, 300, 200, 40, 200, 120, rng, size=1.4)
    for i in range(3):
        c.stamp(fire.smoke(300, 420, rng, drift=[-.5, .2, .8][i], density=.6), 250 + i * 480, 690, opacity=1)
        c.stamp(fire.flame(80, 110, rng), 250 + i * 480, 690)
    finish(c, path=path)


def lumbers(rng, path):
    t = Tile(1500, 900, ss=2)
    t.rect(0, 0, 1500, 900, (26, 24, 30))
    for i in range(5):
        lumber.log_end(t, 60 + i * 110, 70, 14 + i * 8, rng)
    lumber.log_side(t, 620, 60, 1050, 90, 30, rng)
    lumber.log_side(t, 1120, 110, 1450, 40, 16, rng)
    lumber.log_pile(t, 40, 330, 7, 24, rng, rows=5)
    lumber.log_stack(t, 460, 330, 420, 18, 5, rng)
    lumber.log_bundle(t, 1200, 250, 380, 20, rng)
    for i, w in enumerate([50, 80, 120, 170, 240]):
        lumber.stump(t, 90 + i * 140 + w * 1.3, 640, w, w * [.7, .9, .6, .8, .55][i], rng,
                     light=[-1, 0, 1, -.5, .5][i], axe=(i == 3))
    for i in range(8):
        lumber.conifer(t, 1150 + i * 40, 640, 90 + 20 * rng.random() * i, rng, col=(30, 50, 40))
    lumber.snag(t, 1100, 640, 170, rng, col=(90, 70, 60))
    lumber.planked_quad(t, (60, 700), (400, 700), (380, 860), (80, 860), lumber.TIMBER, rng, n=18)
    lumber.scaffold(t, 480, 700, 900, 870, rng, 34, width=2.2, fill=.5)
    lumber.scaffold(t, 980, 700, 1400, 870, rng, 22, col=lumber.TIMBER, width=1.5)
    c = Canvas(1500, 900)
    c.stamp(t.sprite(0, 0), 0, 0)
    finish(c, path=path, ambient=(.9, .9, .9), light=(), bloom=())


def skies(rng, path):
    S = 1.0
    bg = sky.night_sky(1200, 1000, rng, 800, S)
    c = Canvas(1200, 1000)
    c.stamp(sky.cloud_wisps(1200, 300, rng, 60), 0, 300)
    c.stamp(fire.flame(200, 200, rng, tongues=5), 600, 640)
    finish(c, bg=bg, path=path, light=((60, 3), (200, 6)))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    seed = int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else 0
    rng = np.random.default_rng(seed)
    what = args[0] if args else 'balloons'
    path = args[1] if len(args) > 1 else f'demo-{what}.png'
    fn = {'balloons': balloons, 'fire': fires, 'lumber': lumbers, 'sky': skies}
    if what in ('camp', 'castle'):
        import demo_big
        getattr(demo_big, what)(rng, path)
    else:
        fn[what](rng, path)
