"""Order bump «polo premium» (bump5): deja solo blanca y negra."""
import re, glob

PAT = re.compile(rb"^[ \t]*\{ id: '(?:amarilla|azuloscura)',[^\n]*order-bumps/polo-(?:amarilla|azuloscura)[^\n]*\n", re.M)

n = 0
for f in glob.glob('*.html'):
    data = open(f, 'rb').read()
    new, k = PAT.subn(b'', data)
    if k:
        assert k == 2, (f, k)
        open(f, 'wb').write(new)
        n += 1
print(n, 'páginas')
