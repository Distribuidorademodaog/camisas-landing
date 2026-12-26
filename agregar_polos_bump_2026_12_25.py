#!/usr/bin/env python3
"""Agrega 5 variantes de polo (verde, caqui, beige, terracota, celeste) al bump5
en ORDER_BUMPS_CONFIG de todas las páginas HTML."""

import glob, os, sys

os.environ.setdefault('PYTHONIOENCODING', 'utf-8')

OLD = """      { id: 'blanca',     name: 'Blanca',      img: 'https://media.camisascolombia.com/order-bumps/polo-blanca-v2.webp',     tallas: ['S','M','L','XL','XXL','3XL'] },
      { id: 'negra',      name: 'Negra',       img: 'https://media.camisascolombia.com/order-bumps/polo-negra-v2.webp',      tallas: ['S','M','L','XL','XXL','3XL'] },
    ]
  }
];"""

NEW = """      { id: 'blanca',     name: 'Blanca',      img: 'https://media.camisascolombia.com/order-bumps/polo-blanca-v2.webp',     tallas: ['S','M','L','XL','XXL','3XL'] },
      { id: 'negra',      name: 'Negra',       img: 'https://media.camisascolombia.com/order-bumps/polo-negra-v2.webp',      tallas: ['S','M','L','XL','XXL','3XL'] },
      { id: 'verde',      name: 'Verde',       img: 'https://media.camisascolombia.com/order-bumps/polo-verde.webp',         tallas: ['S','M','L','XL','XXL','3XL'] },
      { id: 'caqui',      name: 'Caqui',       img: 'https://media.camisascolombia.com/order-bumps/polo-caqui.webp',         tallas: ['S','M','L','XL','XXL','3XL'] },
      { id: 'beige',      name: 'Beige',       img: 'https://media.camisascolombia.com/order-bumps/polo-beige.webp',         tallas: ['S','M','L','XL','XXL','3XL'] },
      { id: 'terracota',  name: 'Terracota',   img: 'https://media.camisascolombia.com/order-bumps/polo-terracota.webp',     tallas: ['S','M','L','XL','XXL','3XL'] },
      { id: 'celeste',    name: 'Celeste',     img: 'https://media.camisascolombia.com/order-bumps/polo-celeste.webp',       tallas: ['S','M','L','XL','XXL','3XL'] },
    ]
  }
];"""

ROOT = os.path.dirname(os.path.abspath(__file__))
files = sorted(glob.glob(os.path.join(ROOT, '*.html')))

changed = 0
skipped = 0
already = 0

for f in files:
    with open(f, 'r', encoding='utf-8') as fh:
        html = fh.read()
    if OLD not in html:
        if "polo-verde.webp" in html:
            already += 1
        else:
            skipped += 1
            print(f"  SKIP (no bump5 bloque): {os.path.basename(f)}")
        continue
    html = html.replace(OLD, NEW)
    with open(f, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(html)
    changed += 1

print(f"\nResultado: {changed} cambiadas, {already} ya tenian, {skipped} sin bump5")
if skipped > 0:
    print("AVISO: algunas paginas no tienen el bloque bump5 esperado")
