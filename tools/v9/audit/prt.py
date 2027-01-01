"""Printed editions → every hadith unit complete, with its chapter."""
import re,sys,os,collections,pickle
exec(open('/home/claude/work/audit/pr.py').read())
SRC='/home/claude/work/src/'
FILES={'bukhari':'bukhari.txt','muslim':'muslim.txt','abudawud':'b_abudawud2.txt','tirmidhi':'b_tirmidhi2.txt','tirmidhi_b':'b_tirmidhi.txt','nasai':'b_nasai.txt','ibnmajah':'b_ibnmajah.txt','malik':'b_malik.txt'}
AD=str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')
START=re.compile(r'^\W*(?:\(\d+\)|\d+)?\W*(?:و|ف)?(?:حدثن|أخبرن|حدثه|أنبأن|قال عبيد الله|قرئ|قرأت|سمعت|روى|قال أبو)')
def raw(b):
    t=open(SRC+FILES[b],encoding='utf8').read().split('#META#Header#End#',1)[1]
    t=re.sub(r'\bms\d+\b|[\u200e\u200f\u200c\u200d\ufeff]','',t); t=re.sub(r'<[^>]*>|@\w+@','',t)
    t=re.sub(r'\n#+ ?[|$ ]*\[ص: ?\d+\]','',t); t=re.sub(r'\[ص: ?\d+\]','',t)
    t=re.sub(r'PageV(?!00)\d+P\d+','',t); t=t.replace('PageV00P000','§')
    t=re.sub(r'\n~~',' ',t); t=re.sub(r'\n#* ?[|$ ]*(?=\n)','',t)
    return t
def parse(b):
    U=[];kit=bab='';tj='';cur=None
    for l in raw(b).split('\n'):
        l=l.rstrip(); lt=l.translate(AD)
        if not l.strip(): continue
        if l.startswith('###') or (b=='malik' and re.match(r'^# \d{1,4} - *$',lt)):
            m=re.match(r'^#+ [|$ ]*\(?(\d{1,4})\)?(?: ?[-/] ?\d+)*(?: ?م)? ?[-–]?\s*$',lt)
            body=re.sub(r'^### [|$ ]*','',l)
            if m: cur=dict(num=int(m[1]),kit=kit,bab=bab,tj=tj,t=''); U.append(cur); tj=''; continue
            m=re.match(r'^(\d{1,4})(?: ?[-/] ?\d+)* ?[-–]\s*(?=\W*و?(?:حدثن|أخبرن|عن |قال))',body.translate(AD))
            if m: cur=dict(num=int(m[1]),kit=kit,bab=bab,tj=tj,t=body[m.end():]); U.append(cur); tj=''; continue
            if START.match(body): cur=dict(num=None,kit=kit,bab=bab,tj=tj,t=body); U.append(cur); tj=''; continue
            h=toc.ttl(body); n=C.norm(h)
            if len(h)<3: continue
            if re.match(r'^(كتاب|ابواب|المقدمه|مقدمه|بدء الوحي|افتتاح الكتاب)',n): kit=h; bab=''
            else: bab=h
            tj=''; cur=None; continue
        x=re.sub(r'^# ?','',l)
        if cur is None:
            if START.match(x): cur=dict(num=None,kit=kit,bab=bab,tj=tj,t=''); U.append(cur); tj=''
            else: tj+='\n'+x; continue
        cur['t']+=('\n' if cur['t'] else '')+x
    for u in U: u['t']=re.sub(r'[ \t]+',' ',u['t']).strip(); u['tj']=re.sub(r'[ \t]+',' ',u['tj'].replace('§','')).strip()
    O=[]
    for u in U:
        x=u['t'].replace('§','').strip()
        if re.match(r'^\W*(باب|كتاب)(?![\u0621-\u064a])[^\n]*$',x) or len(x)<12: continue
        if b=='bukhari' and u['num'] is None and re.match(r'^\W*و?(قال|يذكر|روى) ',x) and not re.search('حدثنا|أخبرنا',x[:60]): continue
        if b=='muslim':
            # a second number printed inside the same paragraph block
            ps=re.split(r'\n(?=\W*\(\d{1,4}\))',u['t'])
            for k,q in enumerate(ps): O.append(dict(u,t=q,tj=u['tj'] if k==0 else ''))
        else: O.append(u)
    return O
if __name__=='__main__':
    for b in sys.argv[1:]:
        U=parse(b); nums=[u['num'] for u in U if u['num']]; s=set(nums)
        pickle.dump(U,open(f'/home/claude/work/audit/U_{b}.pkl','wb'))
        C.mine=lambda x:[{'idInBook':i,'arabic':u['t'].replace('§','')} for i,u in enumerate(U)]
        os.chdir('/home/claude/work/audit'); C.run(b.split('_')[0]); os.rename(b.split('_')[0]+'.pkl',f'p_{b}.pkl')
        print('  ',b,'units',len(U),'unnumbered',sum(u['num'] is None for u in U),'tarjama',sum(bool(u['tj']) for u in U),'gaps',[i for i in range(1,max(s)+1) if i not in s][:30] if b not in('muslim','malik') else '',flush=True)
