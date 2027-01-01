exec(open('/home/claude/work/audit/pr.py').read())
import sys
def main(b,f):
    P=toc.parse(b,f); u=0
    for p in P:
        p['t']=clean(p['t'])
        if b=='muslim':
            m=re.match(r'\s*\(?\s*\((\d{1,4})\)',p['t'])
            if m:u=int(m.group(1))
            p['num']=u
    nums=[p['num'] for p in P]
    C.mine=lambda x:[{'idInBook':i,'arabic':p['t']} for i,p in enumerate(P)]
    os.chdir('/home/claude/work/audit')
    C.run(b); os.rename(f'{b}.pkl',f'P_{b}_{f}.pkl')
    os.chdir('/home/claude/work/py')
    s=set(nums); print('   ',b,f,'units',len(P),'nums',len(s),'max',max(s),'dup',len(nums)-len(s),'gaps',sum(i not in s for i in range(1,max(s)+1)),'chars',sum(len(p['t']) for p in P),'tashkeel',round(sum(len(re.findall('[\u064b-\u0652]',p['t'])) for p in P[:300])/sum(len(p['t']) for p in P[:300]),2),flush=True)
main(*sys.argv[1:])
