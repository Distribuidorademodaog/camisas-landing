# -*- coding: utf-8 -*-
"""
2026-12-26 -- en escritorio el sitio es una columna central (.phone, 720 px) y el
<body> es flex en fila. Varias secciones quedaron FUERA de .phone y se veian como
columnas angostas a la derecha:

  - index.html: un </div> de mas tras los testimonios cerraba .phone antes de la
    tabla de medidas -> tabla y FAQ salian a la derecha.
  - 37 paginas: los colapsables de blog y ciudades y el <nav class="cc-relacionados">
    («Explora todo el catalogo») se anadieron despues del cierre de .phone.

Arreglo: (index) se quita el </div> sobrante; en todas, el cierre de .phone se mueve
detras del ultimo bloque de fuera y el <nav> (con su <style>) se sube ahi, de modo
que el orden queda: ... tabla de medidas, FAQ, blog, ciudades, catalogo.

Uso:  python columna_principal_2026_12_26.py [--dry-run]
"""
import glob
import io
import re
import sys
from html.parser import HTMLParser

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
SKIP = ('lb-overlay', 'co-overlay', 'wa-float', 'sticky-cta')

INDEX_SOBRANTE = ('    </div>\n    </div>\n\n        <div style="padding:20px 24px 0;">\n'
                  '      <button class="cta-gold">Yo también quiero la mía')
INDEX_ARREGLADO = ('    </div>\n\n        <div style="padding:20px 24px 0;">\n'
                   '      <button class="cta-gold">Yo también quiero la mía')


class Analiza(HTMLParser):
    def __init__(self, h):
        super().__init__(convert_charrefs=False)
        self.lineas = [0]
        for m in re.finditer('\n', h):
            self.lineas.append(m.end())
        self.stack = []          # (tag, cls, start)
        self.ph = None
        self.cierre = None       # offset del </div> que cierra .phone
        self.fuera = []          # [cls, start, end]
        self.feed(h)

    def off(self):
        l, c = self.getpos()
        return self.lineas[l - 1] + c

    def handle_starttag(self, t, a):
        if t in VOID:
            return
        cls = dict(a).get('class') or ''
        if self.ph is None and 'phone' in cls.split():
            self.ph = len(self.stack)
        self.stack.append((t, cls, self.off()))

    def handle_endtag(self, t):
        if t in VOID:
            return
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == t:
                tag, cls, start = self.stack[i]
                end = self.off() + len('</%s>' % t)
                if self.ph is not None and i == self.ph and self.cierre is None:
                    self.cierre = self.off()
                elif (self.cierre is not None and i == self.ph and tag not in ('script', 'style', 'noscript')
                      and not any(k in cls for k in SKIP)):
                    self.fuera.append([cls, start, end])
                del self.stack[i:]
                break


def arregla(h, f):
    if f == 'index.html':
        if h.count(INDEX_SOBRANTE) != 1:
            raise SystemExit('index.html: no encuentro el </div> sobrante')
        h = h.replace(INDEX_SOBRANTE, INDEX_ARREGLADO)
    a = Analiza(h)
    if not a.fuera:
        return h, 0
    nav = [x for x in a.fuera if 'cc-relacionados' in x[0]]
    resto = [x for x in a.fuera if 'cc-relacionados' not in x[0]]
    edits = []                                  # (start, end, texto)
    bloque_nav = ''
    if nav:
        ns, ne = nav[0][1], nav[0][2]
        m = re.search(r'<style>(?:(?!</style>).)*\.cc-relacionados\{(?:(?!</style>).)*</style>\s*$', h[:ns], re.S)
        if m:
            ns = m.start()
        bloque_nav = h[ns:ne]
        edits.append((ns, ne, ''))
    # destino: tras el ultimo bloque de fuera (y su <script> pegado, si lo hay)
    if resto:
        dest = resto[-1][2]
        m = re.match(r'\s*<script>(?:(?!</script>).)*</script>', h[dest:], re.S)
        if m:
            dest += m.end()
    else:
        dest = a.cierre + len('</div>')
    edits.append((dest, dest, '\n' + (bloque_nav + '\n' if bloque_nav else '') + '</div><!-- /.phone -->\n'))
    edits.append((a.cierre, a.cierre + len('</div>'), ''))
    edits.sort(key=lambda e: e[0], reverse=True)
    for s, e, txt in edits:
        h = h[:s] + txt + h[e:]
    return h, len(a.fuera)


def main():
    dry = '--dry-run' in sys.argv
    tocados = 0
    for f in sorted(glob.glob('*.html') + glob.glob('blog/*.html') + glob.glob('guias/*.html')):
        f = f.replace('\\', '/')
        h = io.open(f, encoding='utf-8', newline='').read()
        if 'class="phone"' not in h:
            continue
        crlf = '\r\n' in h
        if crlf:
            h = h.replace('\r\n', '\n')
        nuevo, n = arregla(h, f)
        if nuevo != h:
            tocados += 1
            # comprobacion: ya no debe quedar nada fuera de .phone
            quedan = Analiza(nuevo).fuera
            if quedan:
                raise SystemExit('%s: sigue fuera %r' % (f, [x[0] for x in quedan]))
            if crlf:
                nuevo = nuevo.replace('\n', '\r\n')
            if not dry:
                io.open(f, 'w', encoding='utf-8', newline='').write(nuevo)
    print('paginas arregladas:', tocados, '(DRY-RUN)' if dry else '')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    main()
