# -*- coding: utf-8 -*-
"""
2026-12-26 -- decision del negocio: vuelve el pack de 1 camisa, ahora a $120.000,
y sale el pack de 2 ($215.000). Packs vigentes: 1 = $120.000 · 3 = $295.000 ·
5 = $430.000. Envio gratis en todos.

Como ahora SI hay precio unitario, los tachados pasan a calcularse sobre $120.000:
3 sueltas = $360.000 (ahorras $65.000) y 5 sueltas = $600.000 (ahorras $170.000).

Ademas: en la pantalla de gracias, a quien compro 1 camisa se le ofrece una
2.a camisa por $90.000 (inventario en vivo, filtrado a su talla). Ver
SEGUNDA_CAMISA_JS.

Parte 1: plantilla de las 79 paginas con checkout (conteos exactos).
Parte 2: textos editoriales, archivos para IA y posts.json/pillars.json.

Uso:  python pack2_a_pack1_120000_2026_12_26.py [--dry-run]
"""
import glob
import io
import os
import sys

PLANTILLA = [
    # metas
    ('<meta property="product:price:amount" content="215000">',
     '<meta property="product:price:amount" content="120000">', 1),
    ('content="CC-PACK-2"', 'content="CC-PACK-1"', 1),
    ('<meta name="twitter:data1" content="$215.000 COP">',
     '<meta name="twitter:data1" content="$120.000 COP">', 1),
    # JSON-LD
    ('"name": "Pack Básico - 2 Camisas", "sku": "CC-PACK-2", "price": "215000"',
     '"name": "Pack Básico - 1 Camisa", "sku": "CC-PACK-1", "price": "120000"', 1),
    ('"lowPrice": "86000", "highPrice": "107500"', '"lowPrice": "86000", "highPrice": "120000"', 1),
    ('"offers": {"@type": "Offer", "price": "107500"', '"offers": {"@type": "Offer", "price": "120000"', 4),
    # hero, comparativa y barra fija
    ('<div class="price-main">2 camisas $215.000</div>', '<div class="price-main">1 camisa $120.000</div>', 1),
    ('<div class="price-old" style="text-decoration:none;">$107.500 por camisa</div>',
     '<div class="price-old" style="text-decoration:none;">o 3 por $295.000 · envío gratis</div>', 1),
    ('>$86.000–$107.500</div>', '>$86.000–$120.000</div>', 1),
    ('<strong>2 camisas $215.000</strong>', '<strong>1 camisa $120.000</strong>', 1),
    # tarjetas de pack bajo el hero
    ('<div class="pkx-save">Ahorras<strong>$50.000</strong></div>',
     '<div class="pkx-save">Ahorras<strong>$65.000</strong></div>', 1),
    ('<span class="pkx-old">$345.000</span>', '<span class="pkx-old">$360.000</span>', 1),
    ('<div class="pkx-card pkx-mini" data-pack-qty="2" data-pack-price="215000">\n'
     '          <div class="pkx-label">Pack Básico</div>\n'
     '          <div class="pkx-name">2 Camisas</div>\n'
     '          <span class="pkx-price">$215.000</span>\n'
     '          <span class="pkx-old"></span>\n'
     '          <div class="pkx-unit">$107.500 por camisa</div>',
     '<div class="pkx-card pkx-mini" data-pack-qty="1" data-pack-price="120000">\n'
     '          <div class="pkx-label">Pack Básico</div>\n'
     '          <div class="pkx-name">1 Camisa</div>\n'
     '          <span class="pkx-price">$120.000</span>\n'
     '          <span class="pkx-old"></span>\n'
     '          <div class="pkx-unit">Ideal para probar</div>', 1),
    ('<span class="pkx-old">$575.000</span>', '<span class="pkx-old">$600.000</span>', 1),
    ('<div class="pkx-unit">$86.000 por camisa<b>Ahorras $145.000</b></div>',
     '<div class="pkx-unit">$86.000 por camisa<b>Ahorras $170.000</b></div>', 1),
    # paso "Elige tu pack" del checkout
    ('onclick="pickPack(this,2,215000)"', 'onclick="pickPack(this,1,120000)"', 1),
    ('<div class="pk-emoji">👔👔</div>\n        <div class="pk-info">\n          <div class="pk-name pk-name-l">2 Camisas</div>',
     '<div class="pk-emoji">👔</div>\n        <div class="pk-info">\n          <div class="pk-name pk-name-l">1 Camisa</div>', 1),
    ('<div class="pk-tag pk-tag-l">Ideal para empezar</div>', '<div class="pk-tag pk-tag-l">Ideal para probar</div>', 1),
    ('<div class="pk-price pk-price-l">$215.000</div>', '<div class="pk-price pk-price-l">$120.000</div>', 1),
    ('<div class="pk-unit pk-unit-l">$107.500 por camisa</div>', '<div class="pk-unit pk-unit-l">Envío gratis</div>', 1),
    ('">$345.000</div></div>', '">$360.000</div></div>', 1),
    ('">Ahorras $50.000</div>', '">Ahorras $65.000</div>', 1),
    ('<div class="pk-old" style="color:rgba(0,0,0,0.18);">$575.000</div>', '<div class="pk-old" style="color:rgba(0,0,0,0.18);">$600.000</div>', 1),
    ('<div class="pk-save" style="color:#2A6B46;">Ahorras $145.000</div>', '<div class="pk-save" style="color:#2A6B46;">Ahorras $170.000</div>', 1),
    ("else if (txt.includes('215')) openCheckoutWithPack(2, 215000);",
     "else if (txt.includes('120')) openCheckoutWithPack(1, 120000);", 1),
    # oferta de 2.a camisa en la pantalla de gracias
    ("  const { bumps, customerTalla } = getBumpsForCustomer();\n  _customerTalla = customerTalla;\n",
     "  const { bumps, customerTalla } = getBumpsForCustomer();\n  _customerTalla = customerTalla;\n"
     "  const _b2 = bumpSegundaCamisa();\n  if (_b2) bumps.unshift(_b2);\n", 1),
    ("function renderOrderBumps() {", "__SEGUNDA__function renderOrderBumps() {", 1),
]

SEGUNDA_CAMISA_JS = """// 2.a camisa por $90.000 (2026-12-26): solo a quien compro 1 camisa. Sale del
// inventario en vivo (CATALOG), filtrada a la talla que eligio; sin esa talla, no se muestra.
const SEGUNDA_CAMISA = { precioAntes: 120000, precioAhora: 90000 };
function bumpSegundaCamisa() {
  if (S.packQty !== 1 || !S.shirts.length || !CATALOG.length) return null;
  const talla = S.shirts[0].talla;
  const ya = S.shirts[0].camisa;   // nombre de la camisa que ya pidio
  const variants = CATALOG
    .filter(c => c.name !== ya && variantHasTalla(c.tallas, talla))
    .map(c => ({ id: c.id, name: c.name, img: c.img, tallas: c.tallas }));
  if (!variants.length) return null;
  return { id: 'bumpCamisa', name: 'Segunda camisa', precioAntes: SEGUNDA_CAMISA.precioAntes,
           precioAhora: SEGUNDA_CAMISA.precioAhora, variants };
}

"""

P1 = "<li><strong>1 camisa:</strong> $120.000"
TEXTOS = [
    # --- listas de precios
    ("<li><strong>Pack de 2 camisas:</strong> $215.000, es decir <strong>$107.500 cada una</strong>.</li>", P1 + ".</li>"),
    ("<li><strong>Pack de 2 camibusos:</strong> $215.000, es decir <strong>$107.500 cada uno</strong>.</li>",
     "<li><strong>1 camibuso:</strong> $120.000.</li>"),
    ("<li><strong>Pack de 2 camisas:</strong> $215.000 ($107.500 cada una), ideal si ya sabes que colores necesitas para tu evento.</li>",
     P1 + ", ideal si ya sabes exactamente el color que necesitas para tu evento.</li>"),
    ("<li><strong>Pack de 2 camisas:</strong> $215.000 ($107.500 cada una) &mdash; para el graduando y un acompanante.</li>",
     P1 + " &mdash; suficiente si solo el graduando la necesita.</li>"),
    ("<li><strong>Pack de 2 camisas:</strong> $215.000 ($107.500 cada una), ideal para llegar a esta boda con dos opciones de look.</li>",
     P1 + ", ideal si solo necesitas el look para esta boda.</li>"),
    ("<li><strong>Pack de 2 camisas:</strong> $215.000 ($107.500 cada una), ideal para empezar con dos tonos de azul.</li>",
     P1 + ", ideal para probar tu primer azul.</li>"),
    ("<li><strong>Pack de 2 camisas:</strong> $215.000 ($107.500 cada una) &mdash; ya de por si un tercio de lo que cuesta el polo de marca.</li>",
     P1 + " &mdash; ya de por si un tercio de lo que cuesta el polo de marca.</li>"),
    ("<li><strong>Pack de 2 camisas:</strong> $215.000 ($107.500 cada una) &mdash; ideal para probar un par de colores.</li>",
     P1 + " &mdash; ideal para probar un color puntual.</li>"),
    ("<li><strong>Pack de 2 camisas:</strong> $215.000 ($107.500 cada una) &mdash; la forma de probar el algodon pique premium.</li>",
     P1 + " &mdash; la forma de probar el algodon pique premium.</li>"),
    ("<li><strong>Pack de 2 camisas:</strong> $215.000 ($107.500 cada una), la misma calidad premium en el pack mas pequeno.</li>",
     P1 + ", la misma calidad premium comprando una sola.</li>"),
    ("<li><strong>Pack de 2 camisas:</strong> $215.000 ($107.500 cada una) &mdash; la compra minima.</li>",
     P1 + " &mdash; referencia de venta unitaria.</li>"),
    ("<li><strong>Pack de 2 camisas &mdash; $215.000:</strong> te queda cada una en <strong>$107.500</strong>. Ideal para probar la tela",
     "<li><strong>1 camisa &mdash; $120.000:</strong> ideal para probar la tela"),
    # --- FAQ y frases
    ("En el pack de 2 cada camibuso queda en $107.500. Todos son el mismo algodon pique premium, sin diferencia de calidad entre comprar dos o cinco.",
     "El camibuso individual cuesta $120.000. Todos son el mismo algodon pique premium, sin diferencia de calidad entre comprar uno o cinco."),
    ("En el pack de 2 cada camisa queda en $107.500. Todas son el mismo algodon pique premium, sin diferencia de calidad entre comprar dos o cinco.",
     "La camisa individual cuesta $120.000. Todas son el mismo algodon pique premium, sin diferencia de calidad entre comprar una o cinco."),
    ("En el pack de 2 cada camisa queda en $107.500. Y si:", "La camisa individual cuesta $120.000. Y si:"),
    ("$215.000 el pack de 2, $295.000 el pack de 3", "$120.000 una camisa, $295.000 el pack de 3"),
    ("No. Vale $215.000 el pack de 2 igual que cualquier otra talla", "No. Vale $120.000 la unidad igual que cualquier otra talla"),
    ("No. Cuesta $215.000 el pack de 2, exactamente lo mismo que en talla S", "No. Cuesta $120.000 la unidad, exactamente lo mismo que una talla S"),
    ("<strong>$215.000</strong> el pack de 2, <strong>$295.000</strong> el pack de 3",
     "<strong>$120.000</strong> la camisa, <strong>$295.000</strong> el pack de 3"),
    ("<strong>pack de 2 por $215.000</strong>, el <strong>pack de 3", "<strong>1 camisa por $120.000</strong>, el <strong>pack de 3"),
    ("<strong>pack de 2 en $215.000</strong> ($107.500 cada una), <strong>pack de 3", "<strong>1 camisa $120.000</strong>, <strong>pack de 3"),
    ("$98.333 en el pack de 3, o $107.500 en el pack de 2.", "$98.333 en el pack de 3, o $120.000 la camisa individual."),
    ("El pack de 2 cuesta $215.000 ($107.500 cada una). El pack de 3 sale a $295.000",
     "La camisa individual cuesta $120.000. El pack de 3 sale a $295.000"),
    ("El pack de 2 cuesta $215.000 ($107.500 cada camisa), con descuentos",
     "La camisa individual cuesta $120.000, con descuentos"),
    ("El pack de 2 cuesta <strong>$215.000</strong> ($107.500 cada camisa), con descuentos",
     "La camisa individual cuesta <strong>$120.000</strong>, con descuentos"),
    ("El pack de 2 cuesta <strong>$215.000</strong>, con descuentos", "La camisa individual cuesta <strong>$120.000</strong>, con descuentos"),
    ("El pack de 2 sale a $107.500 cada una, el pack de 3 sale a", "La camisa individual cuesta $120.000, el pack de 3 sale a"),
    ("En pack de 2 cada camisa sale a $107.500 ($215.000 el pack). En pack de 3 sale a",
     "La camisa individual cuesta $120.000. En pack de 3 sale a"),
    ("(pack de 2, pack de 3 o pack de 5)", "(1 camisa, pack de 3 o pack de 5)"),
    ("el pack de 2 ($215.000), el pack de 3", "una camisa suelta ($120.000), el pack de 3"),
    ("frente a $107.500 en el pack de 2: son $21.500 menos por camisa", "frente a $120.000 de una camisa suelta: son $34.000 menos por camisa"),
    # --- pagina de packs
    ("Hay tres packs: el pack de 2 camisas por $215.000 (cada una en $107.500), el pack de 3 camisas",
     "Hay dos packs: el pack de 3 camisas"),
    ("Hay tres packs: el <strong>pack de 2 camisas por $215.000</strong> (cada una en $107.500), el <strong>pack de 3 camisas",
     "Hay dos packs: el <strong>pack de 3 camisas"),
    ("Comprar 3 sueltas costaria $345.000; en pack de 3 pagas $295.000. Comprar 6 sueltas serian $575.000;",
     "Comprar 3 sueltas costaria $360.000; en pack de 3 pagas $295.000. Comprar 5 sueltas serian $600.000;"),
    ("costarian $345.000 (tres veces $115.000)", "costarian $360.000 (tres veces $120.000)"),
    ("<strong>5 camisas sueltas</strong> costarian $575.000.", "<strong>5 camisas sueltas</strong> costarian $600.000."),
    ("pasas de $107.500 en el pack de 2 a $98.333 en el pack de 3", "pasas de $120.000 la camisa suelta a $98.333 en el pack de 3"),
    ("ahorras $145.000 frente al precio por camisa", "ahorras $170.000 frente al precio por camisa"),
    # --- blog
    ("El pedido mínimo es el pack de 2 camisas y no hay costo extra por contraentrega: pagas el mismo precio.",
     "No hay mínimo de compra ni costo extra por contraentrega. Pides desde 1 camisa y aplica el mismo precio."),
    ("cuesta entre $86.000 y $107.500.", "cuesta entre $86.000 y $120.000."),
    ("cuesta $107.500 en el pack de 2 o $98.333 cuando compras pack de 3. La diferencia: $192.500-$600.000 de ahorro por camisa. Multiplicado por 3 camisas en el armario, son $577.500-$1.800.000.",
     "cuesta $120.000 individual o $98.333 cuando compras pack de 3. La diferencia: $180.000-$600.000 de ahorro por camisa. Multiplicado por 3 camisas en el armario, son $540.000-$1.800.000."),
    ("($86.000-$107.500)", "($86.000-$120.000)"),
    ("$86.000-$107.500 por camisa", "$86.000-$120.000 por camisa"),
    ("Si compras polos de una en una a $115.000, armar una colección de 5 te cuesta $575.000.",
     "Si compras polos de una en una a $120.000, armar una colección de 5 te cuesta $600.000."),
    # --- archivos para IA
    ("- [Pack Básico — 2 camisas](https://www.camisascolombia.com/): $215.000 COP. $107.500 por camisa.",
     "- [Pack Básico — 1 camisa](https://www.camisascolombia.com/): $120.000 COP. $120.000 por camisa."),
    ("Precios vigentes: 2 camisas $215.000 COP ($107.500 c/u) · 3 camisas", "Precios vigentes: 1 camisa $120.000 COP · 3 camisas"),
    ('"unidades": 2,\n    "precio": 215000', '"unidades": 1,\n    "precio": 120000'),
    ('"unidades": 2,\n   "precio_cop": 215000,\n   "precio_por_camisa_cop": 107500',
     '"unidades": 1,\n   "precio_cop": 120000,\n   "precio_por_camisa_cop": 120000'),
]

OTROS = ["llms.txt", "llms-full.txt", "ai/faq.json", "ai/service.json", "ai/summary.json", "posts.json", "pillars.json"]


def paginas():
    return sorted(set(p.replace(os.sep, "/") for p in
                  glob.glob("*.html") + glob.glob("blog/*.html") + glob.glob("guias/*.html")))


def main():
    dry = "--dry-run" in sys.argv
    errores, tocados = [], []
    usos = [0] * len(TEXTOS)
    for f in paginas() + OTROS:
        h = io.open(f, encoding="utf-8", newline="").read()
        orig = h
        crlf = "\r\n" in h
        if crlf:
            h = h.replace("\r\n", "\n")
        if f.endswith(".html") and "pickPack(this," in h:
            for viejo, nuevo, esperadas in PLANTILLA:
                n = h.count(viejo)
                if n != esperadas:
                    errores.append("%s: %d (esperaba %d) de %r" % (f, n, esperadas, viejo[:70]))
                h = h.replace(viejo, nuevo)
            h = h.replace("__SEGUNDA__", SEGUNDA_CAMISA_JS)
        for i, (viejo, nuevo) in enumerate(TEXTOS):
            n = h.count(viejo)
            if n:
                usos[i] += n
                h = h.replace(viejo, nuevo)
        if crlf:
            h = h.replace("\n", "\r\n")
        if h != orig:
            tocados.append(f)
            if not dry:
                io.open(f, "w", encoding="utf-8", newline="").write(h)
    for (viejo, _), n in zip(TEXTOS, usos):
        if not n:
            print("  sin uso:", viejo[:90].replace("\n", " "))
    print("archivos tocados:", len(tocados))
    for e in errores[:40]:
        print("!!", e)
    print("(DRY-RUN, no se escribio)" if dry else "aplicado")
    if errores:
        raise SystemExit(1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
