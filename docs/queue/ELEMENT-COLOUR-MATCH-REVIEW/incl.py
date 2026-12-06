import sys, importlib.util, numpy as np, json
spec=importlib.util.spec_from_file_location('cs',sys.argv[1]); cs=importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
h,w,n=421,552,21
painted=np.fromfile('run/raw/uscine_crc1/painted.rgba',np.uint8).reshape(n,h,w,4)[...,:3]
for f in ('g-full-unsig','g-400'):
    got=np.stack([np.fromfile(f'run/raw/chromium/r0/uscine_crc1/{f}.f{k}.canvas.rgba',np.uint8).reshape(h,w,4)[...,:3] for k in range(n)])
    for name,keep in (('frames 3-20',list(range(3,21))),('frames 0-2',[0,1,2]),('all 21',list(range(21)))):
        m=cs.measures(got[keep],painted[keep]); print(f,name,'max',max(m['max']),'mean',m['mean_abs'],'biasG',m['bias'][1],'dE',m['de_mean'],m['de_p99'],m['de_max'])
