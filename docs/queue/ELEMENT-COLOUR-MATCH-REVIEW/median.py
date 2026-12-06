import numpy as np, json, sys, os
run, forms_dir, B = sys.argv[1:4]
m=json.load(open(f'{forms_dir}/uscine_crc1/set.json')); h,w,n=m['height'],m['width'],m['frames']
st=np.fromfile(f'{forms_dir}/uscine_crc1/stored.rgb',np.uint8).reshape(n,h,w,3)[5,...,0]
rows={}
for l in open(f'{run}/{B}.jsonl'):
    r=json.loads(l)
    if r['round']==0: rows[r['form']]=r
print('form'.ljust(16),'colorSpace'.ljust(80),[96,160,192,224,235,255])
for f in m['forms']:
    p=f'{run}/raw/{B}/r0/uscine_crc1/{f}.f5.canvas.rgba'
    if not os.path.exists(p): print(f,'missing'); continue
    g=np.fromfile(p,np.uint8).reshape(h,w,4)[...,1]
    med=[int(np.median(g[st==v])) if (st==v).any() else None for v in (96,160,192,224,235,255)]
    print(f.ljust(16), json.dumps(rows[f]['rows'][5].get('colorSpace')).ljust(80), med)
