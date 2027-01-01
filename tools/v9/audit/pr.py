import sys,os,re,collections,pickle
sys.path.insert(0,'/home/claude/work/py'); sys.path.insert(0,'/home/claude/work/audit'); os.chdir('/home/claude/work/py')
import importlib.util
sp=importlib.util.spec_from_file_location('acmp','/home/claude/work/audit/cmp.py'); C=importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
import toc
def clean(t):
    t=re.sub(r'<[^>]*>|PageV\d+P\d+|\bms\d+\b|@\w+@|\[ص: ?\d+\]',' ',t)
    return t
def units(b):
    best=None
    for f in toc.F[b]:
        P=toc.parse(b,f)
        if best is None or len(P)>1.1*len(best): best=P
    u=0
    for p in best:
        p['t']=clean(p['t'])
        if b=='muslim':
            m=re.match(r'\s*\(?\s*\((\d{1,4})\)',p['t'])
            if m: u=int(m.group(1))
            p['num']=u
    return best
