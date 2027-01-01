import json,gzip,sys
D={}
def g(b):
    if b not in D: D[b]={h['idInBook']:h for h in json.load(gzip.open(f'/home/claude/work/out/v9/{b}.json.gz'))['hadiths']}
    return D[b]
for a in sys.argv[1:]:
    b,ns,*m=a.split(':'); m=m[0] if m else 'e'
    for n in ns.split(','):
        t=g(b)[int(n)]['arabic']; print(b,n,len(t),'|', repr(t[:160]) if m=='s' else repr(t) if m=='f' else '…'+repr(t[-130:]))
