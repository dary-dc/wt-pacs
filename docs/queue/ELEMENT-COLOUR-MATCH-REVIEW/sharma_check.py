import sys, importlib.util, numpy as np
spec=importlib.util.spec_from_file_location('cs',sys.argv[1]); cs=importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
d=np.loadtxt(sys.argv[2])
got=cs.ciede2000(d[:,0:3],d[:,3:6]); rev=cs.ciede2000(d[:,3:6],d[:,0:3])
err=np.abs(got-d[:,6]); print('pairs',len(d),'max |err| %.2e'%err.max(),'symmetric max %.2e'%np.abs(got-rev).max(),'worst pair',int(err.argmax())+1)
# sRGB->Lab check: white, black, mid grey, primaries
print(np.round(cs.srgb_to_lab(np.array([[255,255,255],[0,0,0],[128,128,128],[255,0,0],[0,255,0],[0,0,255]],float)),3))
