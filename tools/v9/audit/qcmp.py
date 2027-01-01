import json,re
A='/home/claude/mishkat/app/src/main/assets/'
q=json.load(open(A+'quran_full.json')); mine={(i+1,v['n']):v['a'] for i,s in enumerate(q) for v in s['verses']}
r=json.load(open('/home/claude/work/ext/qj/package/dist/quran.json'))
ref={(s['id'],v['id']):v['text'] for s in r for v in s['verses']}
def n(t): return re.sub(r'[^\u0621-\u063a\u0641-\u064a]','',re.sub('[ٱأإآ]','ا',t))
d=[k for k in ref if n(ref[k])!=n(mine.get(k,''))]; print('ref',len(ref),'mine',len(mine),'letter differences',len(d))
for k in d[:8]: print(k,mine.get(k),'||',ref[k])
m=json.load(open(A+'quran_mushaf_pages.json')); print(type(m),str(m)[:200])
