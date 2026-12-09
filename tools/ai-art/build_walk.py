#!/usr/bin/env python3
"""Pack Harambe's hand-drawn walk cycle into his atlas.

Reads walk_0.png .. walk_7.png and walk.json from tools/ai-art/walk_src/ and shelf-packs them
below the existing art as frames 24..31. Frames 0..23 are left untouched, so it is idempotent.
ax/ay come from walk.json as given: they keep the planted foot still on the ground.

  python3 tools/ai-art/build_walk.py
"""
import json, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
SRC = os.path.join(HERE, 'walk_src')
META = os.path.join(ROOT, 'assets', 'atlas.json')
N_ORIG = 24
N_WALK = 8


def write():
    with open(META) as f:
        meta = json.load(f)
    with open(os.path.join(SRC, 'walk.json')) as f:
        walk = json.load(f)['frames']
    if len(walk) != N_WALK:
        raise SystemExit('walk.json has %d frames, expected %d' % (len(walk), N_WALK))
    H = meta['harambe']
    path = os.path.join(ROOT, 'assets', H['img'])
    sheet = Image.open(path).convert('RGBA')
    fr = H['frames'][:N_ORIG]

    y_cut = max(f['y'] + f['h'] for f in fr)
    W = sheet.size[0]
    x, y, rowh = 0, y_cut + 4, 0
    placed, new = [], []
    for i, info in enumerate(walk):
        im = Image.open(os.path.join(SRC, 'walk_%d.png' % i)).convert('RGBA')
        w, h = im.size
        if (w, h) != (info['w'], info['h']) or w > W:
            raise SystemExit('walk_%d.png is %dx%d, which does not fit walk.json or the sheet' % (i, w, h))
        if x + w > W:
            x, y, rowh = 0, y + rowh + 2, 0
        placed.append((im, x, y))
        new.append(dict(x=x, y=y, w=w, h=h, ax=info['ax'], ay=info['ay']))
        x += w + 2
        rowh = max(rowh, h)

    big = Image.new('RGBA', (W, y + rowh + 2), (0, 0, 0, 0))
    big.paste(sheet.crop((0, 0, W, y_cut)), (0, 0))
    for im, px, py in placed:
        big.paste(im, (px, py))
    H['frames'] = fr + new
    H['anims']['walk'] = list(range(N_ORIG, N_ORIG + N_WALK))
    big.save(path)
    with open(META, 'w') as f:
        json.dump(meta, f, separators=(',', ':'))
    print('wrote', N_WALK, 'walk frames at', N_ORIG, '..', N_ORIG + N_WALK - 1, 'sheet', big.size)


if __name__ == '__main__':
    write()
