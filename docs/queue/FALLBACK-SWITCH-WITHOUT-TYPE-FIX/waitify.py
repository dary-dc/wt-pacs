import re,sys
s=open(sys.argv[1]).read()
s=s.replace('process.exit(failed ? 1 : 0);','await new Promise((r) => setTimeout(r, 11_000)); console.log(`after wait: ${failed} failed`);\nprocess.exit(failed ? 1 : 0);')
s=re.sub(r'^(if \(\w+\) )?await (\w+)\(\);$', lambda m:'%s{ globalThis.__t="%s"; await %s(); }'%(m.group(1) or '',m.group(2),m.group(2)), s, flags=re.M)
pre='const __st=globalThis.setTimeout; globalThis.setTimeout=(f,ms,...a)=>ms===10000?__st(()=>{console.error("BEGIN",globalThis.__t0); f(...a); console.error("END");},ms,...a):__st(f,ms,...a);'
s=s.replace('globalThis.onmessage ??= null;', pre+'\nglobalThis.onmessage ??= null;',1)
s=s.replace('globalThis.__t="','globalThis.__t0=globalThis.__t="')
open(sys.argv[2],'w').write(s)
