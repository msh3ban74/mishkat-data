import re
ONE={'".\ufffd\ufffd\ufffd قَالَ':'". قَالَ','فَانْزِع\ufffd\ufffd':'فَانْزِعْ','تَظَاهَرَت\u064e\ufffd\ufffd':'تَظَاهَرَتَا','عَا\ufffd\ufffdِشَةُ':'عَائِشَةُ','يُ\ufffd\ufffdْطِرْ':'يُفْطِرْ','بَعْض\ufffd\ufffd':'بَعْضُ','أَعْلَم\ufffd\ufffd':'أَعْلَمُ','لَيْلَة\ufffd\ufffd':'لَيْلَةَ','بِطُولِهِ،\nN (\n- ':'بِطُولِهِ،\n','#وَيَسْعَى@٣٤٨':'وَيَسْعَى',' xsتعالى':' تعالى','رسول الله r ':'رسول الله ﷺ ',' vوَ':' وَ','>\x20': '> '}
def fix(t):
    for a,b in ONE.items(): t=t.replace(a,b)
    if '\ufffd' in t: print('STILL BROKEN',t[max(0,t.index('\ufffd')-30):][:60])
    t=re.sub(r'\s*⦗[٠-٩0-9]+⦘\s*',' ',t)
    t=re.sub(r'#\s*([^#]{2,1500}?)\s*#',r'{\1}',t)
    t=re.sub(r' ?\bL\d{2,5}\b','',t); t=t.replace('@QB@','').replace('@QE@','').replace('$$','')
    t=re.sub(r'(?<![A-Za-z])K(?![A-Za-z])','ﷺ',t); t=re.sub(r'(?<![A-Za-z])E(?![A-Za-z])','ﷺ',t); t=re.sub(r'(?<![A-Za-z])G(?![A-Za-z])','عز وجل',t)
    t=re.sub(r'(?<=[ء-ي])C(?![A-Za-z])','رحمه الله',t); t=re.sub(r'(?<![A-Za-z])C(?![A-Za-z])','رحمه الله',t)
    t=re.sub(r' ?> \d+ ?(?=\d)',' ',t) if '>' in t else t
    t=re.sub('[\uf020\uf09d>\u202a-\u202e\u200b-\u200f\ufeff]','',t)
    return re.sub(r' {2,}',' ',t).strip()
