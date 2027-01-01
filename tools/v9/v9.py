import gzip,glob,os,hashlib,json,shutil
os.chdir('/home/claude/work/out'); os.makedirs('v9',exist_ok=True)
for f in sorted(glob.glob('books/*.json')):
    b=os.path.basename(f)[:-5]; raw=open(f,'rb').read()
    with open(f'v9/{b}.json.gz','wb') as o:
        with gzip.GzipFile(filename='',mode='wb',fileobj=o,compresslevel=9,mtime=0) as g: g.write(raw)
    shutil.copy(f'sharh_{b}.json.gz',f'v9/sharh_{b}.json.gz')
m={}
for f in sorted(os.listdir('v9')):
    if f.endswith('.gz'): d=open('v9/'+f,'rb').read(); m[f]={'bytes':len(d),'sha256':hashlib.sha256(d).hexdigest()}
json.dump(m,open('v9/manifest.json','w'),indent=1)
import re
p='/home/claude/mishkat/app/src/main/java/com/mishkat/quran/data/HadithBooksRepository.kt'; s=open(p,encoding='utf8').read()
pins='\n'.join(f'        "{k}" to Pinned({v["bytes"]}L, "{v["sha256"]}"),' for k,v in m.items())
a=s.index('mapOf(\n        "abudawud.json.gz"')+7; b=s.index('\n    )',a); s=s[:a]+pins+s[b:]
open(p,'w',encoding='utf8').write(s)
for f in glob.glob('assets/*'): shutil.copy(f,'/home/claude/mishkat/app/src/main/assets/')
