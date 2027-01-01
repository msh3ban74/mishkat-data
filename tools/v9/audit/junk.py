import json,gzip,re,glob,collections,os
H=re.compile(r'(?:^|\s)(?:و?ال|ال[ْ]?|[بلك]ال)$'); 
def strip(t): return re.sub('[\u064b-\u0652\u0670ـ]','',t)
for f in sorted(glob.glob('/home/claude/work/out/v9/*.json.gz')):
    d=json.load(gzip.open(f)); hs=d.get('hadiths') if isinstance(d,dict) else None
    if not hs: continue
    c=collections.defaultdict(list)
    for h in hs:
        t=h.get('arabic') or ''; n=h['idInBook']; s=strip(t).strip()
        if len(s)<12: c['short'].append(n)
        if re.search('[A-Za-z]',s): c['latin'].append(n)
        if re.search(r'&\w+;|<[a-z/]|https?:|�',s): c['web'].append(n)
        if H.search(s): c['halfword'].append(n)
        if re.search(r'[\[\(،,:]$',s): c['openend'].append(n)
        last=s.split('\n')[-1]
        if '\n' in s and re.match(r'^(باب|كتاب)\b',last) and len(last)<90: c['tailhead'].append(n)
        if s.count('[')!=s.count(']'): c['brackets'].append(n)
        if len(s)>60 and len(re.findall('[\u064b-\u0652]',t))/len(s)<.25: c['bare'].append(n)
        if re.search(r'(\S+ \S+ \S+ \S+ \S+ \S+) \1\b',s): c['doubled'].append(n)
    ids=[h['idInBook'] for h in hs]
    print(os.path.basename(f)[:-8],len(hs),'order ok' if ids==sorted(ids) else 'ORDER?',{k:(len(v),v[:12]) for k,v in c.items()})
