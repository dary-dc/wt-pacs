import sys, importlib.util, numpy as np, json, os
spec=importlib.util.spec_from_file_location('cp',sys.argv[1]); cp=importlib.util.module_from_spec(spec); spec.loader.exec_module(cp)
for s in ('usrgb_crc','usrgb_apollo'):
    m=json.load(open(f'data/colour/{s}/set.json')); st=np.fromfile(f'data/colour/{s}/stored.rgb',np.uint8).reshape(m['frames'],m['height'],m['width'],3)
    kr,kb=cp.KR_KB['709']
    y,cb,cr=[cp.half_up(p).astype(float) for p in cp.ycbcr(st,'709','full')]
    cb-=128; cr-=128
    r=y+2*(1-kr)*cr; b=y+2*(1-kb)*cb; g=(y-kr*r-kb*b)/(1-kr-kb)
    back=np.floor(np.stack([r,g,b],-1)+0.5).clip(0,255)
    d=np.abs(back-st); print(s,'ideal 8-bit YCbCr round trip: max',int(d.max()),'mean %.3f'%d.mean(),'share>0 %.3f'%(d>0).mean())
