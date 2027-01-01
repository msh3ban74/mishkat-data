import pickle,re,collections
B=pickle.load(open('/home/claude/work/py/books.pkl','rb')); S=lambda t:re.sub('[\u064b-\u0652\u0670ـ]','',t)
T={b:{n:S(x['T'][n]) for n in x['nums']} for b,x in B.items()}
C=collections.Counter(w for d in T.values() for t in d.values() for w in re.findall('[ء-ي]+',t)[:-1])
for b,d in T.items():
    L=[]
    for n,t in d.items():
        w=re.findall('[ء-ي]+',t)
        if not w: L.append((n,'EMPTY')); continue
        x=w[-1]
        if (len(x)<=2 and x not in('قط','حق','ذر','بر','نم','حر','قل','رد','شر','ظن','بك','إلي','غد','كل','رب','مر','فم','أم','يس','حي','حد','خل','سم','طه','رب','له','لا','هو','هي','ما','بي','لي','لك','يد','دم','نعم','بن','اه','ذا','مد','في','من','عن')) or (C[x]<=2 and (C[x+'باب']>2 or C[x+'كتاب']>2 or C[x+'بابا'] or C[x+'كتابا'])) or x in('ال','وال','بال','لل','كال','في','من','عن','بن','أن','إلى','على'): L.append((n,t[-45:].replace('\n','|')))
    print('==',b,len(L)); [print('  ',*z) for z in L[:45]]

import json,gzip
for b in ('darimi','aladab_almufrad','shamail_muhammadiyah','mishkat_almasabih','bulugh_almaram','riyad'):
    f='/home/claude/work/out/v9/%s.json.gz'%b
    try: d=json.load(gzip.open(f))['hadiths']
    except Exception as e: print(b,e); continue
    for h in d:
        t=S(h['arabic']); w=re.findall('[ء-ي]+',t); x=w[-1]
        if (len(x)<=2 and x not in('قط','حق','ذر','بر','نم','حر','قل','رد','شر','بك','غد','كل','رب','به','له','لا','هو','هي','ما','بي','لي','لك','بن')) or (C[x]<=2 and (C[x+'باب']>2 or C[x+'كتاب']>2)) or x in('ال','وال','بال','عن','بن','إلى','على'): print('  ',b,h['idInBook'],t[-50:].replace('\n','|'))
