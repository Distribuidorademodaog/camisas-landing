import re,glob
n=0
for f in glob.glob('**/*.html',recursive=True):
    b=open(f,'rb').read()
    s=b.decode('utf-8')
    m=re.search(r"const ORDER_BUMPS_CONFIG = \[.*?\r?\n\];",s,re.S)
    if not m: continue
    block=m.group(0)
    new,k=re.subn(r",(\r?\n)  \{\r?\n    id: 'bump6',.*?(\r?\n\];)$",r"\2",block,flags=re.S)
    if k!=1: continue
    assert "id: 'bump2'" in new and "id: 'bump5'" in new and 'bump6' not in new and 'bump7' not in new, f
    open(f,'wb').write((s[:m.start()]+new+s[m.end():]).encode('utf-8'))
    n+=1
print('paginas cambiadas:',n)
