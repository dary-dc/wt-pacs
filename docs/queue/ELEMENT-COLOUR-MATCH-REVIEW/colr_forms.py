"""Variants of colour.py's grey forms with the MP4 colr box removed, added or flipped, the AV1 bytes untouched."""
import json, os, shutil, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
from box import walk
PATH = ['moov', 'trak', 'mdia', 'minf', 'stbl', 'stsd', 'av01']

def edit(b, colr):
    boxes = walk(b, 0, len(b), 0, [])
    anc = {}
    for d, t, o, s in boxes:
        if t in PATH and d == PATH.index(t): anc[t] = (o, s)
    old = next(((o, s) for d, t, o, s in boxes if t == 'colr'), None)
    if old:
        b = b[:old[0]] + b[old[0] + old[1]:]; delta = -old[1]; at = old[0]
    else:
        at = anc['av01'][0] + anc['av01'][1]; delta = 0
    if colr is not None:
        new = struct.pack('>I4s', 8 + len(colr), b'colr') + colr
        b = b[:at] + new + b[at:]; delta += len(new)
    for t in PATH:
        o, s = anc[t]
        b = b[:o] + struct.pack('>I', s + delta) + b[o + 4:]
    return b

NCLX = lambda full: b'nclx' + struct.pack('>HHHB', 1, 1, 1, 0x80 if full else 0)
src, dst = sys.argv[1:3]
os.makedirs(dst, exist_ok=True)
variants = {
    'g-full': ('g-full', 'keep'), 'g-full-unsig': ('g-full-unsig', 'keep'), 'g-400': ('g-400', 'keep'),
    'g-full-nocolr': ('g-full', None),          # description in the sequence header, no colr
    'g-unsig-colr': ('g-full-unsig', NCLX(True)),  # no description in the sequence header, colr full
    'g-400-colr': ('g-400', NCLX(True)),        # the product's 4:0:0 form plus colr full
    'g-full-colrtv': ('g-full', NCLX(False)),   # sequence header full with description, colr says limited
}
for name, (base, colr) in variants.items():
    b = open(os.path.join(src, base + '.mp4'), 'rb').read()
    if colr != 'keep': b = edit(b, colr)
    open(os.path.join(dst, name + '.mp4'), 'wb').write(b)
shutil.copy(os.path.join(src, 'stored.rgb'), dst)
meta = json.load(open(os.path.join(src, 'set.json'))); meta['forms'] = list(variants)
json.dump(meta, open(os.path.join(dst, 'set.json'), 'w'))
