import json, os, shutil, subprocess, sys, zlib, struct
S, T = sys.argv[1], sys.argv[2]
def run(d, sysname, verdict='lab/rust-app/verdict.mjs'):
    p = subprocess.run(['node', verdict, d, sysname], cwd=T, capture_output=True, text=True)
    return {json.loads(l)['visit']: json.loads(l) for l in p.stdout.splitlines()}, p.returncode
def fresh(sysname):
    d = f'{S}/mut/{sysname}'
    shutil.rmtree(d, ignore_errors=True); shutil.copytree(f'{S}/art/{sysname}', d); return d
def flip(f, at):
    b = bytearray(open(f, 'rb').read()); b[at] ^= 1; open(f, 'wb').write(b)
def rows_edit(f, fn):
    r = json.load(open(f)); fn(r); json.dump(r, open(f, 'w'))
def png_flip(f, x, y):
    b = open(f, 'rb').read(); at = 8; chunks = []
    while at < len(b):
        n = struct.unpack('>I', b[at:at+4])[0]; chunks.append((b[at+4:at+8], b[at+8:at+8+n])); at += 12 + n
    ih = dict(chunks)[b'IHDR']; w, h = struct.unpack('>II', ih[:8]); bpp = 4 if ih[9] == 6 else 3
    raw = bytearray(zlib.decompress(b''.join(d for k, d in chunks if k == b'IDAT'))); stride = w*bpp
    rows = bytearray(h*stride)
    for yy in range(h):
        f_ = raw[yy*(stride+1)]
        for xx in range(stride):
            v = raw[yy*(stride+1)+1+xx]; a = rows[yy*stride+xx-bpp] if xx >= bpp else 0
            u = rows[(yy-1)*stride+xx] if yy else 0; c = rows[(yy-1)*stride+xx-bpp] if xx >= bpp and yy else 0
            pr = [0, a, u, (a+u)//2, None][f_] if f_ < 4 else None
            if f_ == 4:
                p_ = a+u-c; pa, pb, pc = abs(p_-a), abs(p_-u), abs(p_-c); pr = a if pa <= pb and pa <= pc else (u if pb <= pc else c)
            rows[yy*stride+xx] = (v + pr) & 255
    rows[y*stride + x*bpp] ^= 1
    out = b''.join(b'\0' + bytes(rows[i*stride:(i+1)*stride]) for i in range(h))
    def ch(k, d): return struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k+d))
    open(f, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', ih) + ch(b'IDAT', zlib.compress(out)) + ch(b'IEND', b''))
cases = []
d = fresh('ios'); flip(f'{d}/plain/return/last.rgba', 4*(1179*600+600)); v,_ = run(d, 'ios'); cases.append(('ios plain return paint byte flipped', v['plain']['checks']['return'] is not True))
d = fresh('ios'); lay = json.load(open(f'{d}/plain/return/rows.json'))['layout']; png_flip(f'{d}/plain/return/screen.png', 500, lay['top']+500); v,_ = run(d, 'ios'); cases.append(('ios plain return screenshot pixel flipped', v['plain']['checks']['return'] is not True))
d = fresh('android'); rows_edit(f'{d}/plain/network/rows.json', lambda r: r.__setitem__('rows', [x for x in r['rows'] if x.get('cause') != 'network'])); v,_ = run(d, 'android'); cases.append(('android plain network re-dials removed', v['plain']['checks']['network'] is not True))
d = fresh('android'); rows_edit(f'{d}/plain/fill/rows.json', lambda r: next(x for x in r['rows'] if 'frame' in x).__setitem__('exact', False)); v,_ = run(d, 'android'); cases.append(('android plain fill one frame not exact', v['plain']['checks']['fill'] is not True))
d = fresh('android'); flip(f'{d}/plain/rotate/last.rgba', 4*(586*300+300)); v,_ = run(d, 'android'); cases.append(('android plain rotate paint byte flipped', v['plain']['checks']['rotate'] is not True))
d = fresh('ios'); rows_edit(f'{d}/plain/drag/rows.json', lambda r: r.__setitem__('rows', [x for x in r['rows'] if 'moved' not in x])); v,_ = run(d, 'ios'); cases.append(('ios plain drag moved rows removed', v['plain']['checks']['drag'] is not True))
d = fresh('ios'); flip(f'{d}/alter/first/last.samples', 0); flip(f'{d}/alter/first/last.samples', 0)
for k in ['first','drag','fill','return']:
    if os.path.exists(f'{d}/alter/{k}/last.samples'):
        shutil.copy(f'{d}/plain/{k}/last.samples', f'{d}/alter/{k}/last.samples') if os.path.exists(f'{d}/plain/{k}/last.samples') else None
        shutil.copy(f'{d}/plain/{k}/last.rgba', f'{d}/alter/{k}/last.rgba') if os.path.exists(f'{d}/plain/{k}/last.rgba') else None
v, code = run(d, 'ios'); cases.append(('ios alter visit given unaltered samples: exit 1 (not caught)', code == 1 and v['alter']['caught'] is False))
for name, ok in cases: print('caught' if ok else 'MISSED', '-', name)
