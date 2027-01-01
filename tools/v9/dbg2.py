import pickle,sys,collections
from graph import *
d=DB(); res=pickle.load(open('res.pkl','rb'))
def show(sg):
    return ' -> '.join('&'.join((m['rel'] or '')+' '.join(m['toks'])+('{%s}'%';'.join(' '.join(a) for a in m['ap']) if m['ap'] else '')+'[%s|%s%s|%s]'%(m['id'] if m['id'] is not None else '?%d'%len(m['dom'] or {}),m['lt'],m['rt'],(d.P[m['id']]['name'][:22] if m['id'] is not None else '')) for m in lv) for lv in sg)
if __name__=='__main__':
    for want in sys.argv[1:]:
        k=0; print('##',want)
        for b,R in res.items():
            kk=0
            for num,segs in R:
                for sg in segs:
                    if any(((m['rel'] or '')+' '.join(m['toks']))==want and m['id'] is None and not m.get('mub') for lv in sg for m in lv):
                        kk+=1
                        if kk%9==1 and kk<30: print(b,num,show(sg)); 
