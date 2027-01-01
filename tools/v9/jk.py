import re
from tkparse import norm,SRC
def load():
    t=open(SRC+'tk_JK000144.txt',encoding='utf8').read().split('#META#Header#End#',1)[1]
    t=re.sub(r'\bms\d+\b','',t)
    t=t.replace('# |','# ').replace(' :',':').replace(' ،','،')
    pat=re.compile(r'\n# \(?(\d{1,4})\)? ?(?:\(مكرر\))? ?[-–—] ?')
    ms=list(pat.finditer(t)); out=[]
    for a,b in zip(ms,ms[1:]+[None]):
        raw=t[a.end():b.start() if b else a.end()+20000]
        out.append(dict(num=int(a.group(1)),raw=raw))
    return out
