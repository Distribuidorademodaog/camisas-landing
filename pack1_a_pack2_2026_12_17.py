# -*- coding: utf-8 -*-
"""
El pack de 1 camisa ($115.000) se retira y entra el pack de 2 por $215.000
-- 2026-12-17. Decision del negocio.

    pack de 2: $215.000  ->  $107.500 por camisa (215.000 / 2)

Parte 1 (este script): la PLANTILLA comun de las 79 paginas con checkout
(tarjetas de pack, paso "Elige tu pack", metas de producto, JSON-LD, hero).
Los textos editoriales propios de cada pagina van en la parte 2 (TEXTOS).

No se tocan las referencias tachadas de los packs de 3 y 5 ($345.000 y
$575.000): siguen calculadas sobre $115.000 la unidad.

Uso:  python pack1_a_pack2_2026_12_17.py [--dry-run]
"""
import glob
import io
import os
import re
import sys

# (patron literal, reemplazo, veces esperadas por pagina con checkout)
PLANTILLA = [
    # metas
    ('<meta property="product:price:amount" content="115000">',
     '<meta property="product:price:amount" content="215000">', 1),
    ('content="CC-PACK-1"', 'content="CC-PACK-2"', 1),
    ('<meta name="twitter:data1" content="$115.000 COP">',
     '<meta name="twitter:data1" content="$215.000 COP">', 1),
    # JSON-LD
    ('"name": "Pack Básico - 1 Camisa", "sku": "CC-PACK-1", "price": "115000"',
     '"name": "Pack Básico - 2 Camisas", "sku": "CC-PACK-2", "price": "215000"', 1),
    ('"lowPrice": "86000", "highPrice": "115000"',
     '"lowPrice": "86000", "highPrice": "107500"', 1),
    ('"offers": {"@type": "Offer", "price": "115000"',
     '"offers": {"@type": "Offer", "price": "107500"', 4),
    # hero y comparativa
    ('<div class="price-old">$115.000 por unidad suelta</div>',
     '<div class="price-old">$107.500 en pack de 2</div>', 1),
    ('>$86.000–$115.000</div>', '>$86.000–$107.500</div>', 1),
    # tarjeta de pack
    ('data-pack-qty="1" data-pack-price="115000"',
     'data-pack-qty="2" data-pack-price="215000"', 1),
    ('<div class="pack-name pn-light">1 Camisa</div><div class="pack-tagline ptag-light">Ideal para probar</div>',
     '<div class="pack-name pn-light">2 Camisas</div><div class="pack-tagline ptag-light">Ideal para empezar</div>', 1),
    ('<div class="pack-icon">👔</div>', '<div class="pack-icon">👔👔</div>', 1),
    ('<div class="pack-price pp-light">$115.000</div>',
     '<div class="pack-price pp-light">$215.000</div>', 1),
    ('<div class="pack-unit pu-light">$115.000 por camisa · Envío gratis</div>',
     '<div class="pack-unit pu-light">$107.500 por camisa · Envío gratis</div>', 1),
    ('</span> 1 color a tu elección</div>', '</span> 2 colores a tu elección</div>', 1),
    # paso "Elige tu pack" del checkout
    ('onclick="pickPack(this,1,115000)"', 'onclick="pickPack(this,2,215000)"', 1),
    ('<div class="pk-emoji">👔</div>', '<div class="pk-emoji">👔👔</div>', 1),
    ('<div class="pk-name pk-name-l">1 Camisa</div>',
     '<div class="pk-name pk-name-l">2 Camisas</div>', 1),
    ('<div class="pk-tag pk-tag-l">Ideal para probar</div>',
     '<div class="pk-tag pk-tag-l">Ideal para empezar</div>', 1),
    ('<div class="pk-price pk-price-l">$115.000</div>',
     '<div class="pk-price pk-price-l">$215.000</div>', 1),
    ('<div class="pk-unit pk-unit-l">$115.000 por camisa</div>',
     '<div class="pk-unit pk-unit-l">$107.500 por camisa</div>', 1),
    ("else if (txt.includes('115')) openCheckoutWithPack(1, 115000);",
     "else if (txt.includes('215')) openCheckoutWithPack(2, 215000);", 1),
]


def paginas():
    return sorted(set(p.replace(os.sep, "/") for p in
                  glob.glob("*.html") + glob.glob("blog/*.html") + glob.glob("guias/*.html")))


def main():
    dry = "--dry-run" in sys.argv
    tocados = 0
    errores = []
    for f in paginas():
        h = io.open(f, encoding="utf-8").read()
        if "pickPack(this," not in h:
            continue
        orig = h
        for viejo, nuevo, esperadas in PLANTILLA:
            n = h.count(viejo)
            if n != esperadas:
                errores.append("%s: %d (esperaba %d) de %r" % (f, n, esperadas, viejo[:60]))
            h = h.replace(viejo, nuevo)
        if h != orig:
            tocados += 1
            if not dry:
                io.open(f, "w", encoding="utf-8", newline="").write(h)
    print("paginas con checkout tocadas:", tocados)
    for e in errores:
        print("!!", e)
    print("(DRY-RUN, no se escribio)" if dry else "aplicado")
    if errores:
        raise SystemExit(1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
