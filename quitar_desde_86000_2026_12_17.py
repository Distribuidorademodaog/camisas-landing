# -*- coding: utf-8 -*-
"""
Se retira el gancho "Desde $86.000" de todo el sitio -- 2026-12-17.
Decision del negocio (tras cambiar el pack de 1 por el pack de 2 a $215.000).

  - Hero: "Desde $86.000" -> "2 camisas $215.000" / "$107.500 por camisa",
    sin el recuadro "Ahorras $145.000" (era el ahorro del pack de 5).
  - Barra fija inferior: "Desde $86.000" -> "2 camisas $215.000".
  - Titles/descriptions (meta, og, twitter, JSON-LD, feed) y textos: fuera.
  - FAQs de precio: se conserva el dato "$86.000 por unidad en el pack de 5",
    sin el "Desde".
El precio del pack de 5 ($430.000, $86.000 por camisa) NO cambia.

Uso:  python quitar_desde_86000_2026_12_17.py [--dry-run]
"""
import glob
import io
import os
import re
import sys

HERO_VIEJO = re.compile(
    r'<div class="price-main">Desde \$86\.000</div>(\s*)'
    r'<div class="price-old">\$107\.500 en pack de 2</div>(\s*)</div>\s*'
    r'<div class="hero-savings">\s*<div class="save-label">Ahorras</div>\s*'
    r'<div class="save-amt">\$145\.000</div>\s*</div>')
HERO_NUEVO = (r'<div class="price-main">2 camisas $215.000</div>\1'
              r'<div class="price-old" style="text-decoration:none;">$107.500 por camisa</div>\2</div>')

# literales primero (casos con redaccion propia), luego los genericos
LITERALES = [
    ('<div class="sticky-cta-price"><strong>Desde $86.000</strong>',
     '<div class="sticky-cta-price"><strong>2 camisas $215.000</strong>'),
    ("+20 colores, tallas S a 5XL y packs desde $86.000.", "+20 colores y tallas S a 5XL."),
    (" (desde $86.000): tela", ": tela"),
    (" Polos nuevos desde $86.000.", ""),
    (" Polos desde $86.000, contraentrega.", " Polos con pago contraentrega."),
    ("Desde $86.000 en pack, tallas S a 5XL", "Tallas S a 5XL"),
    (" Desde $86.000 en pack. Paga al recibir", " Paga al recibir"),
    ("El precio arranca desde <strong>$86.000</strong> segun el pack, con descuentos al llevar varios colores.",
     "El pack de 2 cuesta <strong>$215.000</strong>, con descuentos al llevar mas camisas."),
    ("El precio arranca desde $86.000 segun el pack, con descuentos al llevar varios colores.",
     "El pack de 2 cuesta $215.000, con descuentos al llevar mas camisas."),
    ("arranca <strong>desde $86.000</strong> comprando el pack, no porque",
     "baja a <strong>$86.000</strong> en el pack de 5, no porque"),
    ("Desde $86.000, con descuentos por pack de varios colores",
     "El pack de 2 cuesta $215.000 ($107.500 cada camisa), con descuentos por pack de varios colores"),
    ("Desde <strong>$86.000</strong>, con descuentos por pack de varios colores",
     "El pack de 2 cuesta <strong>$215.000</strong> ($107.500 cada camisa), con descuentos por pack de varios colores"),
    ("deja cada una desde $86.000;", "deja cada una hasta en $86.000;"),
    # FAQs: se conserva el dato del pack de 5, sin el "Desde"
    ("Desde $86.000 por unidad", "$86.000 por unidad"),
    ("Desde <strong>$86.000</strong> por unidad", "<strong>$86.000</strong> por unidad"),
]
GENERICOS = [
    (re.compile(r",? desde \$86\.000(?: en pack de 5| en pack| por unidad)?(?=[,.\"<]| \|)"), ""),
    (re.compile(r",? desde 86\.000 pesos(?: por unidad)?(?: en pack)?(?=[,.\"<])"), ""),
]
RESTO = re.compile(r"[Dd]esde\s+(?:<strong>)?\$?86\.?000")

OTROS = ["llms.txt", "llms-full.txt", "ai/faq.json", "feed.xml", "posts.json", "pillars.json"]


def main():
    dry = "--dry-run" in sys.argv
    pgs = sorted(set(p.replace(os.sep, "/") for p in
                 glob.glob("*.html") + glob.glob("blog/*.html") + glob.glob("guias/*.html"))) + OTROS
    n_hero = 0
    usos = {}
    tocados = 0
    restos = []
    muestras = {}
    for f in pgs:
        h = io.open(f, encoding="utf-8", newline="").read()
        orig = h
        h, n = HERO_VIEJO.subn(HERO_NUEVO, h)
        n_hero += n
        for viejo, nuevo in LITERALES:
            n = h.count(viejo)
            if n:
                usos[viejo] = usos.get(viejo, 0) + n
                h = h.replace(viejo, nuevo)
        for pat, rep in GENERICOS:
            for m in pat.finditer(h):
                k = h[max(0, m.start() - 45):m.end() + 25].replace("\n", " ")
                muestras.setdefault(k, f)
            h, n = pat.subn(rep, h)
            if n:
                usos[pat.pattern] = usos.get(pat.pattern, 0) + n
        for m in RESTO.finditer(h):
            restos.append("%s: %s" % (f, h[max(0, m.start() - 60):m.end() + 40].replace("\n", " ")))
        if h != orig:
            tocados += 1
            if not dry:
                io.open(f, "w", encoding="utf-8", newline="").write(h)
    print("hero:", n_hero)
    for k, n in usos.items():
        print("%4d  %s" % (n, k[:90]))
    if dry:
        print("\n-- muestras del generico --")
        for k, f in sorted(muestras.items(), key=lambda x: x[1]):
            print(f, "|", k)
    print("\narchivos tocados:", tocados)
    print("restos:", len(restos))
    for r in restos:
        print("  !!", r)
    print("(DRY-RUN, no se escribio)" if dry else "aplicado")
    if restos or n_hero != 79:
        raise SystemExit(1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
