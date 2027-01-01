
import json,pickle,glob,os,sys; sys.path.insert(0,'/home/claude/work/py'); import chars
B=pickle.load(open('/home/claude/work/py/books.pkl','rb')); S='/home/claude/work/data/mishkat-data/books/'
FIX={1396:(" فِي"," فِي كِتَابِ اللَّهِ، فَيَضِلُّوا بِتَرْكِ فَرِيضَةٍ أَنْزَلَهَا اللَّهُ، وَإِنَّ الرَّجْمَ حَقٌّ فِي كِتَابِ اللَّهِ تَعَالَى عَلَى مَنْ زَنَى، إِذَا أُحْصِنَ مِنَ الرِّجَالِ وَالنِّسَاءِ، إِذَا قَامَتِ الْبَيِّنَةُ، أَوْ كَانَ الْحَبَلُ، أَوِ الِاعْتِرَافُ. مُتَّفَقٌ عَلَيْهِ."),
1199:(" أَوْ"," أَوْ أُخْتُهُ» رَوَاهُ أَحْمَدُ، وَالْأَرْبَعَةُ إِلَّا التِّرْمِذِيَّ."),88:(" الْ"," الْبَابِ.")}
for f in glob.glob(S+'*.json'):
    b=os.path.basename(f)[:-5]; d=json.load(open(f))
    if b in B:
        o={h['idInBook']:h for h in d['hadiths']}; x=B[b]; last=None; L=[]
        for n in x['nums']:
            h=dict(o.get(n) or last); h['idInBook']=n; h['arabic']=x['T'][n]; L.append(h); last=h
        d['hadiths']=L
    if b=='bulugh_almaram':
        k=0
        for h in d['hadiths']:
            if h['idInBook'] in FIX:
                a,c=FIX[h['idInBook']]; t=h['arabic'].rstrip(); print(h['idInBook'],repr(t[-12:])); assert t.endswith(a); h['arabic']=t[:-len(a)]+c; k+=1
        assert k==3
    for h in d['hadiths']: h['arabic']=chars.fix(h['arabic'])
    json.dump(d,open(f'/home/claude/work/data2/books/{b}.json','w'),ensure_ascii=False)
