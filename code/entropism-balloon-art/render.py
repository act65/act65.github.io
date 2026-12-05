"""Render the Entropism 'balloon castle' picture.

    python3 render.py                       # 3200 x 2000 -> assets/entropism/balloon-castle.jpg
    python3 render.py --width 1200 --out preview.png --seed 3 --balloons 5000
"""
import argparse, os
from artkit.scene import build
from artkit.core import save

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument('--width', type=int, default=3200)
    ap.add_argument('--seed', type=int, default=7)
    ap.add_argument('--balloons', type=int, default=3000)
    ap.add_argument('--exposure', type=float, default=1.25)
    ap.add_argument('--style', choices=['handdrawn', 'clean'], default='handdrawn')
    ap.add_argument('--out', default=os.path.join(here, '..', '..', 'assets', 'entropism', 'balloon-castle.jpg'))
    a = ap.parse_args()
    img = build(a.width, a.seed, a.balloons, exposure=a.exposure, style=a.style)
    print('wrote', save(img, a.out))
