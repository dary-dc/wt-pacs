import sys,struct
CONT={b'moov',b'trak',b'mdia',b'minf',b'stbl',b'mvex',b'edts',b'dinf'}
def walk(b,off,end,d,out):
    while off<end:
        sz,t=struct.unpack('>I4s',b[off:off+8])
        out.append((d,t.decode(),off,sz))
        if t in CONT: walk(b,off+8,off+sz,d+1,out)
        elif t==b'stsd': walk(b,off+16,off+sz,d+1,out)
        elif t==b'av01': walk(b,off+8+78,off+sz,d+1,out)
        off+=sz
    return out
if __name__=='__main__':
    b=open(sys.argv[1],'rb').read()
    for d,t,o,s in walk(b,0,len(b),0,[]):
        if t in('moof','mdat'): continue
        extra=''
        if t=='colr': extra=b[o+8:o+s].hex()
        if t=='av1C': extra=b[o+8:o+s].hex()
        print('  '*d+t,s,extra)
