# -*- coding: utf-8 -*-
import re
from tkparse import norm
STOPW=set('ويقال يقال مولاهم مولي والد اخو اخوه وهو وقيل قيل ثم من صاحب نزيل ويعرف المعروف يعرف وكان كان ابنه عم خال وابن زوج حليف يكني يكنى واسمه اسمه'.split())
def elems(s, normed=False):
    """-> list of (type,val): I ism/bare, B father, K kunya"""
    t=(s if normed else norm(s)).split()
    out=[];i=0;prev_bin=False
    n=len(t)
    while i<n:
        w=t[i]
        if w in('بن','بنت','ابنه') :
            prev_bin=True; i+=1; continue
        # compounds
        if w in('ابو','ابي','ابا') and i+1<n and t[i+1] not in('بن','بنت'):
            v,j=_cmp(t,i+1); val='ابو '+v; ty='B' if prev_bin else 'K'
        elif w=='ام' and i+1<n:
            v,j=_cmp(t,i+1); val='ام '+v; ty='B' if prev_bin else 'K'
        else:
            val,j=_cmp(t,i); ty='B' if prev_bin else 'I'
        if ty=='I' and val.startswith('ال') and len(val)>4: ty='L'
        val=dal(val)
        out.append((ty,val)); i=j; prev_bin=False
    return out
def _cmp(t,i):
    w=t[i]
    if w in('عبد','عبيد','هبه','ذو','ذي','امه','امراه') and i+1<len(t):
        nx=t[i+1]
        if w=='عبيد' and nx!='الله': return w,i+1
        if nx not in('بن',): return w+' '+nx,i+2
    return w,i+1

def dal(v):
    """definite-article / hamza insensitive atom"""
    p=v.split(' ')
    w=p[-1]
    if w.startswith('ال') and len(w)>4 and not(len(p)>1 and p[0] in('عبد','عبيد','هبه','امه')): w=w[2:]
    w=FIX.get(w,w)
    if len(w)>4 and w.endswith('اء'): w=w[:-1]
    if w.endswith('ءا'): w=w[:-1]
    p[-1]=w
    return ' '.join(p)
FIX={'زكرياء':'زكريا','مينا':'ميناء','هداب':'هدبه','اسراييل':'اسراييل','معاذ':'معاذ','عطا':'عطاء','علا':'علاء','برا':'براء','سراء':'سراء','ابراهم':'ابراهيم','اسحق':'اسحاق','سفين':'سفيان','معويه':'معاويه','عثمن':'عثمان','سليمن':'سليمان','حرث':'حارث','قاسم':'قاسم','ملك':'مالك','قهزاذ':'قهزاد','معديكرب':'معدي'}
