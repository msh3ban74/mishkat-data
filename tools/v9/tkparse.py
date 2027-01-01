# -*- coding: utf-8 -*-
import re,json,sys
SRC='/home/claude/work/src/'
DIA=re.compile('[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]')
def norm(s):
    s=DIA.sub('',s)
    s=re.sub('[أإآٱ]','ا',s).replace('ى','ي').replace('ة','ه').replace('ؤ','و').replace('ئ','ي')
    s=re.sub(r'[^\u0621-\u064a ]',' ',s)
    s=re.sub(r'(?<!\S)(عمر|عثمان|علي|محمد|احمد|سعيد|سعد|خالد|يزيد|زيد|مناف|الله|الرحمن|العزيز|الحارث|الوليد|هشام|عمرو)بن(?= )',r'\1 بن',s).replace(' بن بن ',' بن ')
    s=re.sub(r'(?<![\u0621-\u064a])(ابو|ابي|بن)(?=(?:ال[\u0621-\u064a]{3,}|يحيي|عبد)(?![\u0621-\u064a]))',r'\1 ',s)
    w=[('بن' if x=='ابن' else x) for x in s.split()]
    return ' '.join(w)
SIG={'ع','خ','خت','بخ','ر','عخ','م','مق','د','مد','قد','خد','ت','تم','س','سي','عس','ص','كن','ق','فق','صد','ل','كد','ي','ف','4'}
def body(path):
    t=open(path,encoding='utf8').read(); t=t.split('#META#Header#End#',1)[1]
    t=re.sub(r'\bms\d+\b','',t)
    return t
def clean_lines(t):
    """join ~~ continuation; page markers -> \x01 """
    t=re.sub(r'\s*PageV\d+P\d+\s*','\x01',t)
    t=t.replace('\n~~',' ')
    t=re.sub(r'\x01(?:#\s|~~)?(?!##)',' \x01',t)   # page break inside: glue following paragraph
    return t
def parse_sig(s):
    toks=s.split()
    return toks if toks and all(x in SIG for x in toks) else None
def parse_tk():
    t=body(SRC+'tk.txt')
    parts=re.split(r'\n### ',t)
    out=[];xref=[];cur=None;last=0
    for p in parts:
        if not p.startswith('$'):
            if p.startswith('|'): continue
            if cur is not None: cur['raw']+='\n'+p
            continue
        q=re.sub(r'^\$+','',p).strip()
        m=re.match(r'[^\u0621-\u064a\d]{0,6}(\d{1,4})?[^\u0621-\u064a\d]{0,8}(.*)',q,re.S)
        num=int(m.group(1)) if m.group(1) else None
        raw=m.group(2)
        head=raw.split('\n#')[0]
        isx = (num is None) and re.search(r'(تقدم|ياتي|يأتي|سياتي|هو:|هو )',raw[:400]) and 'روى عن' not in raw[:3000]
        e=dict(num=num,raw=raw)
        if isx or p.startswith('$$$'): 
            e['x']=1; xref.append(e); e['after']=len(out); 
            if 'روى عنه' in raw: cur=e; 
            continue
        e['i']=len(out); out.append(e); cur=e
    return out,xref
if __name__=='__main__':
    o,x=parse_tk(); print(len(o),len(x))
    print('nonum',sum(e['num'] is None for e in o)); n={e['num'] for e in o}; print('missing',[i for i in range(1,8046) if i not in n])
    import collections; c=collections.Counter(e['num'] for e in o); print('dup',[(k,v) for k,v in c.items() if v>1][:80])
    for e in [e for e in o if e['num'] is None][:400:12]: print('NN',e['i'],repr(e['raw'][:160]))
    for e in x[::150]: print('X',repr(e['raw'][:150]))
    for e in [e for e in x if 'روى عنه' in e['raw']][:10]: print('XBAD',repr(e['raw'][:150]))
