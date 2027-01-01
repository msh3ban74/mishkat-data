import gzip,json,re,collections,random,sys
from tkparse import norm
D='/home/claude/work/data2/'
def load(b):
    H={h['idInBook']:h['arabic'] for h in json.load(open(D+f'books/{b}.json'))['hadiths']}
    S=json.load(gzip.open(D+f'sharh_{b}.json.gz')); return H,S
if __name__=='__main__':
    random.seed(3)
    for b in ['bukhari','muslim','abudawud','tirmidhi','nasai','ibnmajah','malik','bulugh_almaram']:
        H,S=load(b); E=S['entries']; nums=[e['num'] for e in E]; L=sorted(len(e['sharh']) for e in E)
        print('=====',b,'hadiths',len(H),'sharh',len(E),'dups',len(nums)-len(set(nums)),'missing',len(set(H)-set(nums)),'orphan',len(set(nums)-set(H)),'median',L[len(L)//2],'max',L[-1],'tiny<60',sum(x<60 for x in L),S['source'],list(E[0]))
        for e in random.sample(E,2): print('  H',e['num'],H.get(e['num'],'')[:160].replace('\n',' ')); print('  S',e['sharh'][:350].replace('\n',' / '))
