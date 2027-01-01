import pickle,json,gzip,re,os,zlib,struct,collections
from tkparse import norm,DIA
OUT,IDS,X=pickle.load(open('pack2.pkl','rb')); books=pickle.load(open('books.pkl','rb')); R=pickle.load(open('rijal.pkl','rb'))
assert IDS=={i:k for k,i in enumerate(sorted(R))}
TJ=pickle.load(open('/home/claude/work/audit/tj.pkl','rb')); D='/home/claude/work/out/'; os.makedirs(D+'books',exist_ok=True); os.makedirs(D+'assets',exist_ok=True)
TI={'bukhari':'صحيح البخاري','muslim':'صحيح مسلم','abudawud':'سنن أبي داود','tirmidhi':'سنن الترمذي','nasai':'سنن النسائي','ibnmajah':'سنن ابن ماجه','malik':'موطأ مالك','darimi':'سنن الدارمي','bulugh_almaram':'بلوغ المرام','riyad':'رياض الصالحين','nawawi40':'الأربعون النووية','aladab_almufrad':'الأدب المفرد للبخاري','shamail_muhammadiyah':'الشمائل المحمدية','mishkat_almasabih':'مشكاة المصابيح'}
def tt(s):
    s=re.sub(r'\(¬?\d+\)|\[\s*\]|PageV\d+P\d+|\bms\d+\b|¬','',s); s=re.sub(r'^[\s\d٠-٩()\[\]./:-]+(?=[^\d])','',s); s=re.sub(r'\s+',' ',s).strip(' -–.:،'); 
    if s.startswith('[') and s.endswith(']'): s=s[1:-1]
    return s
dump=lambda o: json.dumps(o,ensure_ascii=False,separators=(',',':'))
rep={}
for b in TI:
    x=books.get(b) or X[b]; E={e['num']:e for e in OUT[b]['entries']}
    KB={n:(tt(k),tt(c)) for n,(k,c) in x['kb'].items()}; ns=x['nums']
    # a short run thrown between two halves of one kitab belongs to that kitab; its bab is then unknown
    if b=='malik':
        for n in ns:
            if 1552<=n<=1595 and KB[n][0]!='كتاب العقول': print('   malik',n,KB[n]); KB[n]=('كتاب العقول','')
    i=0
    while i<len(ns):
        j=i
        while j+1<len(ns) and KB[ns[j+1]][0]==KB[ns[i]][0]: j+=1
        if i>0 and j+1<len(ns) and j-i<8 and KB[ns[i-1]][0]==KB[ns[j+1]][0]:
            for q in range(i,j+1): KB[ns[q]]=(KB[ns[i-1]][0],''); print('   moved',b,ns[q])
            i=0; continue
        i=j+1
    for n in ns:
        if re.search(r'^(باب )?و?(حدثنا|حدثني|اخبرنا) ',norm(KB[n][1])): KB[n]=(KB[n][0],'')
    ch=[];babs=[];H=[];lk=lb=None
    for n in x['nums']:
        k,c=KB[n]
        if not k and ch: k=ch[-1]['arabic']
        if k!=lk: ch.append({'id':len(ch)+1,'arabic':k}); lk=k; lb=None
        if c!=lb: 
            babs.append(c); lb=c
        e=E[n]; t=x['T'][n]; assert t==t.strip() and len(t)==e['len']
        h={'idInBook':n,'chapterId':len(ch),'b':len(babs)-1,'arabic':t}
        if e.get('n'): h['n']=e['n']
        if TJ.get(b,{}).get(n): h['p']=TJ[b][n]
        H.append(h)
    # offsets are UTF-16: everything here must be in the BMP
    assert all(ord(c)<65536 for h in H for c in h['arabic'])
    bk={'book':TI[b],'v':9,'chapters':ch,'babs':babs,'hadiths':H}
    sh={'source':OUT[b]['source'],'v':9,'entries':[]}
    for n in x['nums']:
        e=E[n]
        if not(e.get('sharh') or e.get('ref') or e.get('g')): continue
        o={'num':n}
        if e.get('sharh'): o['sharh']=e['sharh']
        if e.get('ref'): o['ref']=e['ref']
        if e.get('g'): o['g']=e['g']
        sh['entries'].append(o)
    if b in('riyad','nawawi40'):
        open(D+f'assets/book_{b}.json','w',encoding='utf8').write(dump(bk)); open(D+f'assets/sharh_{b}.json','w',encoding='utf8').write(dump(sh))
    else:
        open(D+f'books/{b}.json','w',encoding='utf8').write(dump(bk))
        with open(D+f'sharh_{b}.json.gz','wb') as f:
            with gzip.GzipFile(filename='',mode='wb',fileobj=f,compresslevel=9,mtime=0) as g: g.write(dump(sh).encode())
    print(b,'kitabs',len(ch),[c['arabic'] for c in ch][:5],'dupkit',len(ch)-len({c['arabic'] for c in ch}),'babs',len(babs),'empty',sum(not z for z in babs),[z[:50] for z in babs[3:6]])
# ---- rijal ----
keys=sorted(R); B=16; blocks=[]
def rec(r):
    o={'n':r['name']}
    for k,v in (('k',r['kunya']),('i',r['nisba']),('f',r['fame']),('c',r['cited']),('r',r['rank']),('h',r['resid']),('b',r['birth']),('d',r['deathp']),('y',r['death']),('e',r['cen']),('q',r['taqrib']),('w',r['books']),('o',r['op']),('t',[[n,IDS.get(j,-1)] for n,j in r['T']]),('s',[[n,IDS.get(j,-1)] for n,j in r['S']]),('z',r['src'])):
        if v: o[k]=v
    if r['sahabi']: o['a']=1
    return o
for i in range(0,len(keys),B):
    c=zlib.compressobj(9,zlib.DEFLATED,-15); blocks.append(c.compress(dump([rec(R[k]) for k in keys[i:i+B]]).encode())+c.flush())
off=[0]
for x in blocks: off.append(off[-1]+len(x))
open(D+'assets/rijal.bin','wb').write(b'RJL1'+struct.pack('>III',len(keys),B,len(blocks))+struct.pack('>%dI'%len(off),*off)+b''.join(blocks))
os.system('ls -la '+D+' '+D+'books '+D+'assets')
