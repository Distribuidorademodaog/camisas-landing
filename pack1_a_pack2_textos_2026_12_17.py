# -*- coding: utf-8 -*-
"""
Parte 2 del cambio pack de 1 ($115.000) -> pack de 2 ($215.000, $107.500 c/u)
-- 2026-12-17. Textos editoriales propios de cada pagina y archivos para IA
(llms.txt, llms-full.txt, ai/*.json) + fuentes posts.json / pillars.json.

Cada regla es un literal; se exige que aparezca al menos una vez en el HTML.
NO se tocan las comparaciones contra "camisas sueltas a $115.000" que sostienen
los tachados $345.000 / $575.000 (decision pendiente del negocio).

Uso:  python pack1_a_pack2_textos_2026_12_17.py [--dry-run]
"""
import glob
import io
import os
import re
import sys

P2 = "<li><strong>Pack de 2 camisas:</strong> $215.000"
TEXTOS = [
    # --- listas de precios "1 camisa: $115.000" (colas distintas por pagina)
    ("<li><strong>1 camisa:</strong> $115.000.</li>",
     P2 + ", es decir <strong>$107.500 cada una</strong>.</li>"),
    ("<li><strong>1 camibuso:</strong> $115.000.</li>",
     "<li><strong>Pack de 2 camibusos:</strong> $215.000, es decir <strong>$107.500 cada uno</strong>.</li>"),
    ("<li><strong>1 camisa:</strong> $115.000, ideal si ya sabes exactamente el color que necesitas para tu evento.</li>",
     P2 + " ($107.500 cada una), ideal si ya sabes que colores necesitas para tu evento.</li>"),
    ("<li><strong>1 camisa:</strong> $115.000 &mdash; suficiente si solo el graduando la necesita.</li>",
     P2 + " ($107.500 cada una) &mdash; para el graduando y un acompanante.</li>"),
    ("<li><strong>1 camisa:</strong> $115.000, ideal si solo necesitas el look para esta boda.</li>",
     P2 + " ($107.500 cada una), ideal para llegar a esta boda con dos opciones de look.</li>"),
    ("<li><strong>1 camisa:</strong> $115.000, ideal para probar tu primer azul.</li>",
     P2 + " ($107.500 cada una), ideal para empezar con dos tonos de azul.</li>"),
    ("<li><strong>1 camisa:</strong> $115.000 &mdash; ya de por si un tercio de lo que cuesta el polo de marca.</li>",
     P2 + " ($107.500 cada una) &mdash; ya de por si un tercio de lo que cuesta el polo de marca.</li>"),
    ("<li><strong>1 camisa:</strong> $115.000 &mdash; ideal para probar un color puntual.</li>",
     P2 + " ($107.500 cada una) &mdash; ideal para probar un par de colores.</li>"),
    ("<li><strong>1 camisa:</strong> $115.000 &mdash; la forma de probar el algodon pique premium.</li>",
     P2 + " ($107.500 cada una) &mdash; la forma de probar el algodon pique premium.</li>"),
    ("<li><strong>1 camisa:</strong> $115.000, la misma calidad premium comprando una sola.</li>",
     P2 + " ($107.500 cada una), la misma calidad premium en el pack mas pequeno.</li>"),
    ("<li><strong>1 camisa:</strong> $115.000 &mdash; referencia de venta unitaria.</li>",
     P2 + " ($107.500 cada una) &mdash; la compra minima.</li>"),
    ("<li><strong>1 camisa &mdash; $115.000:</strong> ideal para probar la tela",
     "<li><strong>Pack de 2 camisas &mdash; $215.000:</strong> te queda cada una en <strong>$107.500</strong>. Ideal para probar la tela"),
    # --- frases de FAQ (aparecen en el HTML y en el JSON-LD)
    ("El camibuso individual cuesta $115.000. Todos son el mismo algodon pique premium, sin diferencia de calidad entre comprar uno o seis.",
     "En el pack de 2 cada camibuso queda en $107.500. Todos son el mismo algodon pique premium, sin diferencia de calidad entre comprar dos o cinco."),
    ("La camisa individual cuesta $115.000. Todas son el mismo algodon pique premium, sin diferencia de calidad entre comprar una o seis.",
     "En el pack de 2 cada camisa queda en $107.500. Todas son el mismo algodon pique premium, sin diferencia de calidad entre comprar dos o cinco."),
    ("La camisa individual cuesta $115.000. Y si:", "En el pack de 2 cada camisa queda en $107.500. Y si:"),
    ("$115.000 la unidad, $295.000 el pack de 3", "$215.000 el pack de 2, $295.000 el pack de 3"),
    ("No. Vale $115.000 la unidad igual que cualquier otra talla",
     "No. Vale $215.000 el pack de 2 igual que cualquier otra talla"),
    ("$115.000 una camisa, $295.000 el pack de 3", "$215.000 el pack de 2, $295.000 el pack de 3"),
    ("No. Cuesta $115.000 la unidad, exactamente lo mismo que una talla S",
     "No. Cuesta $215.000 el pack de 2, exactamente lo mismo que en talla S"),
    ("<strong>$115.000</strong> la camisa, <strong>$295.000</strong> el pack de 3",
     "<strong>$215.000</strong> el pack de 2, <strong>$295.000</strong> el pack de 3"),
    ("<strong>$115.000</strong> la unidad, <strong>$295.000</strong> el pack de 3",
     "<strong>$215.000</strong> el pack de 2, <strong>$295.000</strong> el pack de 3"),
    ("<strong>1 camisa por $115.000</strong>, el <strong>pack de 3",
     "<strong>pack de 2 por $215.000</strong>, el <strong>pack de 3"),
    ("<strong>1 camisa $115.000</strong>, <strong>pack de 3",
     "<strong>pack de 2 en $215.000</strong> ($107.500 cada una), <strong>pack de 3"),
    ("$98.333 en el pack de 3, o $115.000 la camisa individual.",
     "$98.333 en el pack de 3, o $107.500 en el pack de 2."),
    ("La camisa individual cuesta $115.000. El pack de 3 sale a $295.000",
     "El pack de 2 cuesta $215.000 ($107.500 cada una). El pack de 3 sale a $295.000"),
    ("Una unidad cuesta $115.000, el pack de 3 sale a", "El pack de 2 sale a $107.500 cada una, el pack de 3 sale a"),
    ("La camisa individual cuesta $115.000, el pack de 3 sale a", "El pack de 2 sale a $107.500 cada una, el pack de 3 sale a"),
    ("Una camisa individual cuesta $115.000, el pack de 3 sale a", "El pack de 2 sale a $107.500 cada una, el pack de 3 sale a"),
    ("La camisa individual cuesta $115.000. En pack de 3 sale a",
     "En pack de 2 cada camisa sale a $107.500 ($215.000 el pack). En pack de 3 sale a"),
    ("(1 camisa, pack de 3 o pack de 5)", "(pack de 2, pack de 3 o pack de 5)"),
    ("una camisa suelta ($115.000), el pack de 3", "el pack de 2 ($215.000), el pack de 3"),
    # --- pagina de packs
    ("Hay dos packs: el pack de 3 camisas",
     "Hay tres packs: el pack de 2 camisas por $215.000 (cada una en $107.500), el pack de 3 camisas"),
    ("Hay dos packs: el <strong>pack de 3 camisas",
     "Hay tres packs: el <strong>pack de 2 camisas por $215.000</strong> (cada una en $107.500), el <strong>pack de 3 camisas"),
    (" Tambien puedes comprar 1 sola por $115.000, pero entre mas camisas lleves, mas barata sale cada una.",
     " Entre mas camisas lleves, mas barata sale cada una."),
    ("pasas de $115.000 la camisa suelta a $98.333 en el pack de 3",
     "pasas de $107.500 en el pack de 2 a $98.333 en el pack de 3"),
    # --- blog
    ("No hay mínimo de compra ni costo extra por contraentrega. Pides desde 1 camisa y aplica el mismo precio.",
     "El pedido mínimo es el pack de 2 camisas y no hay costo extra por contraentrega: pagas el mismo precio."),
    ("una alternativa premium colombiana ($115.000)", "una alternativa premium colombiana (desde $86.000)"),
    ("cuesta entre $95.000 y $115.000.", "cuesta entre $86.000 y $107.500."),
    ("cuesta $115.000 individual o $98.333 cuando compras pack de 3. La diferencia: $185.000-$600.000 de ahorro por camisa. Multiplicado por 3 camisas en el armario, son $555.000-$1.800.000.",
     "cuesta $107.500 en el pack de 2 o $98.333 cuando compras pack de 3. La diferencia: $192.500-$600.000 de ahorro por camisa. Multiplicado por 3 camisas en el armario, son $577.500-$1.800.000."),
    ("($95.000-$115.000)", "($86.000-$107.500)"),
    ("$95.000-$115.000 por camisa", "$86.000-$107.500 por camisa"),
    # --- archivos para IA
    ("- [Pack Básico — 1 camisa](https://www.camisascolombia.com/): $115.000 COP. $115.000 por camisa.",
     "- [Pack Básico — 2 camisas](https://www.camisascolombia.com/): $215.000 COP. $107.500 por camisa."),
    ("En los packs de 3 y de 5 los colores se eligen uno a uno",
     "En todos los packs los colores se eligen uno a uno"),
    ("Precios vigentes: 1 camisa $115.000 COP · 3 camisas",
     "Precios vigentes: 2 camisas $215.000 COP ($107.500 c/u) · 3 camisas"),
    ('"unidades": 1,\n    "precio": 115000', '"unidades": 2,\n    "precio": 215000'),
    ('"unidades": 1,\n   "precio_cop": 115000,\n   "precio_por_camisa_cop": 115000',
     '"unidades": 2,\n   "precio_cop": 215000,\n   "precio_por_camisa_cop": 107500'),
]

OTROS = ["llms.txt", "llms-full.txt", "ai/faq.json", "ai/service.json", "ai/summary.json",
         "posts.json", "pillars.json"]


def main():
    dry = "--dry-run" in sys.argv
    pgs = sorted(set(p.replace(os.sep, "/") for p in
                 glob.glob("*.html") + glob.glob("blog/*.html") + glob.glob("guias/*.html"))) + OTROS
    usos = [0] * len(TEXTOS)
    tocados = []
    for f in pgs:
        h = io.open(f, encoding="utf-8", newline="").read()
        orig = h
        crlf = "\r\n" in h
        if crlf:
            h = h.replace("\r\n", "\n")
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
        print("%3d  %s" % (n, viejo[:95].replace("\n", " ")))
    print("\narchivos tocados: %d" % len(tocados))
    sin = [v for (v, _), n in zip(TEXTOS, usos) if not n]
    print("(DRY-RUN, no se escribio)" if dry else "aplicado")
    if sin:
        print("!! reglas sin uso:", len(sin))
        raise SystemExit(1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
