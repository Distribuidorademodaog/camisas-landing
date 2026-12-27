# -*- coding: utf-8 -*-
"""
Plan B de la auditoria SEO+GEO del 2026-12-27 (puntos 5-10). Reversible con git.

 5. Nombres del inventario en el checkout: Tommy -> TH, Lacoste -> Lac, Harmont se
    quita (misma regla que camisas2). Se hace al MOSTRAR, no en inventario_data.json,
    que lo leen otros sistemas.
 6. Ahorros del pack ($65.000 / $170.000), "$95-115K" -> $120.000, fuera "Mas vendido"
    (-> "Recomendado") y la barra "Pocas unidades" (sin dato de stock), plazo de entrega
    de la plantilla en un solo enunciado (1 a 3 dias en ciudades principales, 3 a 6 en
    municipios alejados; el "1-6 dias" del pie ya encaja).
 7. Home: enlaces a oxford, tipo lino, cuadros y manga larga. Bloque de plantilla que
    llamaba "polo" al oxford y al tipo lino.
 8. Schema: AggregateOffer 120000-430000, Wikipedia 404 -> paginas que existen,
    SearchAction a /buscar (404) fuera, "Credit Card" solo donde hay Wompi.
 9. Catalogo del checkout: miniaturas WebP de 400 px (/camisas/t/<archivo>.webp, las
    genera un cron en el servidor de media) con loading=lazy y vuelta a la original si
    falta la miniatura.
10. build_blog.py y _blog/*.json al dominio media.camisascolombia.com.

Uso:  python plan_b_2026_12_27.py [--dry-run]
"""
import glob
import io
import os
import re
import sys

DRY = "--dry-run" in sys.argv
os.chdir(os.path.dirname(os.path.abspath(__file__)))

PAGINAS = sorted(glob.glob("*.html") + glob.glob("blog/*.html") + glob.glob("blog/*/*.html")
                 + glob.glob("guias/*.html") + glob.glob("guias/*/*.html"))
FUENTES = sorted(glob.glob("_landings/*") + glob.glob("_cities/*") + glob.glob("_blog/*")
                 + ["posts.json", "pillars.json", "cities.json", "llms.txt", "llms-full.txt",
                    "build_blog.py", "build_landings.py", "build_cities.py"] + glob.glob("ai/*"))
ARCHIVOS = [f for f in PAGINAS + FUENTES if os.path.isfile(f) and not f.endswith((".py", ".pyc"))
            or f in ("build_blog.py", "build_landings.py", "build_cities.py")]
ARCHIVOS = [f for f in dict.fromkeys(ARCHIVOS) if os.path.isfile(f)]

cuenta = {}


def sub(t, viejo, nuevo, clave, regex=False, n=0):
    if regex:
        t2, k = re.subn(viejo, nuevo, t, count=n)
    else:
        k = t.count(viejo)
        t2 = t.replace(viejo, nuevo)
    if k:
        cuenta[clave] = cuenta.get(clave, 0) + k
    return t2


NL = r"\r?\n"

# ── 5 + 9: checkout ──────────────────────────────────────────────────────────
FN_MARCA = ("// Marcas ajenas del inventario: iniciales acordadas o fuera (2026-12-27).\n"
            "function marcaIniciales(n) {\n"
            "  return String(n || '').replace(/\\btomm[y]\\b/gi, 'TH').replace(/\\blac[o]ste\\b/gi, 'Lac')\n"
            "    .replace(/\\s*\\bharmon[t]\\b/gi, '').replace(/\\s{2,}/g, ' ').trim();\n"
            "}\n\n")


def checkout(t, f):
    if "item.nombre.replace(/-/g,' ')" not in t:
        return t
    if "function marcaIniciales" not in t:
        t = sub(t, re.compile(r"(async )?function loadCatalog\(\) \{"), lambda m: FN_MARCA + m.group(0),
                "5 funcion marcaIniciales", regex=True, n=1)
    t = sub(t, "name:   item.nombre.replace(/-/g,' ')", "name:   marcaIniciales(item.nombre).replace(/-/g,' ')",
            "5 nombre mostrado con iniciales")
    t = sub(t, "img:    'https://media.camisascolombia.com/camisas/' + file,",
            "img:    'https://media.camisascolombia.com/camisas/' + file,\n"
            "        thumb:  'https://media.camisascolombia.com/camisas/t/' + file + '.webp',",
            "9 campo thumb") if "camisas/t/' + file" not in t else t
    # rejilla del catalogo (88 px) y lista de la camisa por camisa (82 px)
    t = sub(t,
            r'<img src="\$\{c\.img\}" alt="\$\{c\.name\}"(\s+)style="width:100%;height:100%;object-fit:cover;display:block;"(\s+)onerror="',
            r'<img src="${c.thumb||c.img}" alt="${c.name}" loading="lazy" decoding="async"\1style="width:100%;height:100%;object-fit:cover;display:block;"\2onerror="' + "if(this.dataset.f!=='1'){this.dataset.f='1';this.src='${c.img}';return;}",
            "9 miniaturas lazy en la rejilla", regex=True)
    # variantes de bumps tomadas del catalogo: llevan su miniatura
    t = sub(t, ".map(c => ({ id: c.id, name: c.name, img: c.img, tallas: c.tallas }));",
            ".map(c => ({ id: c.id, name: c.name, img: c.img, thumb: c.thumb, tallas: c.tallas }));",
            "9 thumb en variantes de bump")
    t = sub(t, ".map(c => ({ id: c.id, name: c.name, img: c.img, tallas: ['5XL'] }));",
            ".map(c => ({ id: c.id, name: c.name, img: c.img, thumb: c.thumb, tallas: ['5XL'] }));",
            "9 thumb en variantes de bump 5XL")
    t = sub(t,
            r'(<div class="ob-thumb\$\{i===0\?\' sel\':\'\'\}" id="\$\{bump\.id\}-thumb-\$\{v\.id\}"\s+onclick="selectVariant\(\'\$\{bump\.id\}\',\'\$\{v\.id\}\'\)">\s+)<img src="\$\{v\.img\}" alt="\$\{v\.name\}"(\s+)onerror="',
            r'\1<img src="${v.thumb||v.img}" alt="${v.name}" loading="lazy" decoding="async"\2onerror="' + "if(this.dataset.f!=='1'&&'${v.thumb||''}'){this.dataset.f='1';this.src='${v.img}';return;}",
            "9 miniaturas lazy en bumps", regex=True)
    return t


# ── 6: ahorros, rango viejo, sellos, plazo ──────────────────────────────────
def textos(t, f):
    t = sub(t, "pagas $295.000: te ahorras $50.000.", "pagas $295.000: te ahorras $65.000.", "6 ahorro pack 3")
    t = sub(t, "pagas $430.000: te ahorras $145.000, casi el valor de dos camisas.",
            "pagas $430.000: te ahorras $170.000, mas que el valor de una camisa.", "6 ahorro pack 5")
    t = sub(t, "por $430.000 te ahorras $145.000", "por $430.000 te ahorras $170.000", "6 ahorro pack 5")
    t = sub(t, "a precio justo ($95-115K)", "a precio justo ($120.000)", "6 rango $95-115K")
    t = sub(t, "alternativa premium colombiana ($95-115K)", "alternativa premium colombiana ($120.000)",
            "6 rango $95-115K")
    t = sub(t, "($95-115K)", "($120.000)", "6 rango $95-115K")
    t = sub(t, '<div class="pkx-ribbon">🏆 Más vendido</div>', '<div class="pkx-ribbon">⭐ Recomendado</div>',
            "6 sello Mas vendido")
    t = sub(t, '<div class="pk-feat-badge">🏆 Más vendido</div>', '<div class="pk-feat-badge">⭐ Recomendado</div>',
            "6 sello Mas vendido")
    t = sub(t, "// Preselecciona el Pack 3 (Más vendido)", "// Preselecciona el Pack 3 (Recomendado)",
            "6 comentario")
    t = sub(t,
            r'[ \t]*<div class="stock-strip">' + NL + r'[ \t]*<span style="font-size:13px;">🔥</span>' + NL
            + r'[ \t]*<div class="stock-track"><div class="stock-fill"></div></div>' + NL
            + r'[ \t]*<div class="stock-label"><strong>¡Pocas unidades!</strong> <span>Stock limitado hoy</span></div>'
            + NL + r'[ \t]*</div>' + NL,
            "", "6 barra Pocas unidades", regex=True)
    # plazo: un solo enunciado
    t = sub(t, "<span>📦 Entrega <em>3 a 6 días</em></span>", "<span>📦 Entrega <em>1 a 6 días</em></span>",
            "6 plazo sello")
    t = sub(t, "Entrega en <strong>3 a 6 días</strong>.</p>",
            "Entrega en <strong>1 a 6 días hábiles</strong> según tu ciudad.</p>", "6 plazo hero")
    t = sub(t, "para confirmar la entrega en <strong>3 a 6 días hábiles.</strong>",
            "para confirmar la entrega: <strong>1 a 6 días hábiles</strong> según tu ciudad.", "6 plazo gracias")
    t = sub(t, r"Entregamos en <strong>3 a 6 días hábiles</strong> a todo Colombia — [^.<]*\.",
            "Entregamos en <strong>1 a 3 días hábiles</strong> en las ciudades principales y en "
            "<strong>3 a 6 días hábiles</strong> en municipios más alejados.", "6 plazo FAQ", regex=True)
    t = sub(t, r'"Entregamos en 3 a 6 días hábiles a todo Colombia — [^."]*\.',
            '"Entregamos en 1 a 3 días hábiles en las ciudades principales y en 3 a 6 días hábiles '
            'en municipios más alejados.', "6 plazo FAQ JSON-LD", regex=True)
    t = sub(t, "Entrega en 3 a 6 días. Tracking incluido.",
            "Entrega en 1 a 6 días hábiles según tu ciudad. Tracking incluido.", "6 plazo tarjeta")
    t = sub(t, "En 1-6 días el transportador llega a tu dirección.",
            "En 1 a 6 días hábiles, según tu ciudad, el transportador llega a tu dirección.", "6 plazo blog")
    return t


# ── 7: enlazado y "polo" oxford ─────────────────────────────────────────────
PLANTILLA_POLO = re.compile(
    r"Encuentra <strong>camisas polo manga corta</strong>, <strong>camisas polo manga larga</strong>, "
    r"<strong>polo Oxford</strong>, <strong>polo tipo lino</strong>, polo de <strong>cuadros</strong> y "
    r"polo de <strong>rayas</strong>")
DESTINOS = [("camisas-oxford-hombre-colombia", "camisas oxford"),
            ("camisas-tipo-lino-hombre", "camisas tipo lino"),
            ("camisas-cuadros-hombre", "camisas de cuadros"),
            ("camisas-manga-larga-contraentrega", "camisas manga larga")]


def enlazado(t, f):
    if PLANTILLA_POLO.search(t):
        propia = os.path.splitext(os.path.basename(f))[0]
        partes = []
        for slug, txt in DESTINOS:
            if slug == propia:
                partes.append("<strong>%s</strong>" % txt)
            else:
                partes.append('<a href="/%s" data-link="tipos-2026-12">%s</a>' % (slug, txt))
        nuevo = ("Encuentra camisas de botón: %s, %s, %s y %s, además de <strong>camisas polo</strong> "
                 "manga corta y de <strong>rayas</strong>" % tuple(partes))
        t = sub(t, PLANTILLA_POLO, nuevo.replace("\\", "\\\\"), "7 plantilla polo->tipos con enlaces", regex=True)
    t = sub(t, '"name": "Camisa Polo Oxford para Hombre", "description": "Camisa polo estilo Oxford,',
            '"name": "Camisa Oxford para Hombre", "description": "Camisa de botón en tela Oxford,',
            "7 schema oxford no es polo")
    t = sub(t, '"name": "Camisa Polo Oxford", "category": "Camisas Polo"}',
            '"name": "Camisa Oxford", "category": "Camisas de botón"}', "7 schema oxford no es polo")
    t = sub(t, '"Camisa Polo Tipo Lino para Hombre", "description": "Camisa polo tipo lino,',
            '"Camisa Tipo Lino para Hombre", "description": "Camisa de botón tipo lino,',
            "7 schema tipo lino no es polo")
    t = sub(t, 'alt="Camisas polo Oxford hombre estilo clásico"', 'alt="Camisas Oxford para hombre, estilo clásico"',
            "7 alt oxford")
    t = sub(t, 'alt="Camisas polo Oxford para hombre, corte clásico"', 'alt="Camisas Oxford para hombre, corte clásico"',
            "7 alt oxford")
    if f == "index.html" and "/camisas-tipo-lino-hombre\" data-link=\"hub-2026-09\"" not in t:
        t = sub(t,
                '    <li><a href="/camisas-polo-premium-colombia" data-link="hub-2026-09">Camisas polo para hombre</a></li>',
                '    <li><a href="/camisas-oxford-hombre-colombia" data-link="hub-2026-09">Camisas Oxford</a></li>\n'
                '    <li><a href="/camisas-tipo-lino-hombre" data-link="hub-2026-09">Camisas tipo lino</a></li>\n'
                '    <li><a href="/camisas-cuadros-hombre" data-link="hub-2026-09">Camisas de cuadros</a></li>\n'
                '    <li><a href="/camisas-manga-larga-contraentrega" data-link="hub-2026-09">Camisas manga larga</a></li>\n'
                '    <li><a href="/camisas-polo-premium-colombia" data-link="hub-2026-09">Camisas polo para hombre</a></li>',
                "7 home: 4 tipos en el hub")
        t = sub(t, '    <li><a href="/camisas-oxford-hombre-colombia" data-link="hub-2026-09">Camisas Oxford</a></li>\n'
                   '    <li><a href="/camisas-polo-por-mayor-colombia"',
                '    <li><a href="/camisas-polo-por-mayor-colombia"', "7 home: oxford sin duplicar")
    return t


# ── 8: schema ───────────────────────────────────────────────────────────────
WIKI = {
    "https://es.wikipedia.org/wiki/Camisa_Oxford": "https://es.wikipedia.org/wiki/Oxford_(tela)",
    "https://es.wikipedia.org/wiki/Camisa_polo_clasica": "https://es.wikipedia.org/wiki/Camisa_polo",
    "https://es.wikipedia.org/wiki/Polo_(prenda)": "https://es.wikipedia.org/wiki/Camisa_polo",
    "https://es.wikipedia.org/wiki/Polo_Premium": "https://es.wikipedia.org/wiki/Camisa_polo",
    "https://es.wikipedia.org/wiki/Moda_masculina": "https://es.wikipedia.org/wiki/Moda",
}


def schema(t, f):
    t = sub(t, '"lowPrice": "86000", "highPrice": "120000", "offerCount": "3"',
            '"lowPrice": "120000", "highPrice": "430000", "offerCount": "3"', "8 AggregateOffer")
    for v, n in WIKI.items():
        t = sub(t, '"' + v + '"', '"' + n + '"', "8 Wikipedia 404 -> existente")
    # Marca_de_lujo: no hay que asociar la tienda a marcas de lujo; se quita la entrada
    # (resto del de-branding: "Premium" = "marca de moda referente en camisas polo")
    t = sub(t, r'\{"@type": "Thing", "name": "[^"]*", "sameAs": "https://es\.wikipedia\.org/wiki/Marca_de_lujo"'
               r'(, "description": "[^"]*")?\}(, )?',
            "", "8 Wikipedia Marca_de_lujo fuera", regex=True)
    t = sub(t, r',\s*"https://es\.wikipedia\.org/wiki/Marca_de_lujo"', "", "8 Wikipedia Marca_de_lujo fuera", regex=True)
    t = sub(t, ', "potentialAction": {"@type": "SearchAction", "target": {"@type": "EntryPoint", "urlTemplate": '
               '"https://www.camisascolombia.com/buscar?q={search_term_string}"}, "query-input": "required name=search_term_string"}',
            "", "8 SearchAction /buscar fuera")
    if "wompi" not in t.lower():
        t = sub(t, '"paymentAccepted": "Cash on Delivery, Credit Card, Debit Card"', '"paymentAccepted": "Cash on Delivery"',
                "8 paymentAccepted sin tarjeta (no hay Wompi)")
    return t


# ── 10: dominio viejo en el generador del blog ──────────────────────────────
def dominio(t, f):
    return sub(t, "https://media.paquetecompleto.com.co/", "https://media.camisascolombia.com/", "10 dominio media")


cambiados = []
for f in ARCHIVOS:
    with io.open(f, "r", encoding="utf-8", newline="") as h:
        orig = h.read()
    t = orig
    for paso in (checkout, textos, enlazado, schema, dominio):
        t = paso(t, f)
    if t != orig:
        cambiados.append(f)
        if not DRY:
            with io.open(f, "w", encoding="utf-8", newline="") as h:
                h.write(t)

for k in sorted(cuenta):
    print("%5d  %s" % (cuenta[k], k))
print("archivos cambiados: %d%s" % (len(cambiados), " (dry-run)" if DRY else ""))
