"""
Transformación triple para camisascolombia.com (26 dic 2026):
1. Paleta: azul+dorado → negro+blanco+plata (estilo Hugo Boss / CK)
2. Desktop: layout full-width (quitar .phone de 720 px)
3. Hero price block: más transparente para ver la foto

Aplica a todos los .html del repo excepto _bak*, node_modules, .git.
Después correr sincronizar_landings → build_landings → verificar_cambios.
"""
import glob, os, re, sys

os.chdir(r'C:\Users\Janus\camisas-landing-clone')

# ═══════════════════════════════════════════════════════
# 1. REEMPLAZOS DE COLOR  (orden importa: específicos primero)
# ═══════════════════════════════════════════════════════
COLOR_REPLACEMENTS = [
    # ── CSS variable declarations in :root ──
    ('--gold: #9A7B3C',   '--gold: #B0B0B0'),
    ('--gold-light: #C4A35A', '--gold-light: #D0D0D0'),
    ('--gold-bright: #D4B060', '--gold-bright: #E8E8E8'),
    ('--ivory: #F5F0E8',  '--ivory: #F5F5F5'),
    ('--ivory-dark: #EDE7DB', '--ivory-dark: #EBEBEB'),
    ('--muted: #7a7060',  '--muted: #888888'),
    ('--navy: #121C2E',   '--navy: #0A0A0A'),
    ('--navy-mid: #1E2D47', '--navy-mid: #1A1A1A'),
    ('--border: rgba(154,123,60,0.2)',  '--border: rgba(160,160,160,0.25)'),
    ('--border-light: rgba(154,123,60,0.12)', '--border-light: rgba(160,160,160,0.15)'),

    # ── Hardcoded hex colors (case-insensitive handled below) ──
    ('#D8D2C8', '#F5F5F5'),
    ('#d8d2c8', '#F5F5F5'),
    ('#0e1828', '#0A0A0A'),
    ('#0E1828', '#0A0A0A'),
    ('#121C2E', '#0A0A0A'),
    ('#1E2D47', '#1A1A1A'),
    ('#1e2d47', '#1A1A1A'),
    ('#C4A35A', '#D0D0D0'),
    ('#c4a35a', '#D0D0D0'),
    ('#9A7B3C', '#B0B0B0'),
    ('#9a7b3c', '#B0B0B0'),
    ('#D4B060', '#E8E8E8'),
    ('#d4b060', '#E8E8E8'),
    ('#C6A96C', '#C0C0C0'),
    ('#c6a96c', '#C0C0C0'),
    ('#F5F0E8', '#F5F5F5'),
    ('#f5f0e8', '#F5F5F5'),
    ('#EDE7DB', '#EBEBEB'),
    ('#ede7db', '#EBEBEB'),
    ('#faf7f1', '#F8F8F8'),
    ('#FAF7F1', '#F8F8F8'),
    ('#7a7060', '#888888'),
    ('#7A7060', '#888888'),

    # ── rgba with gold/navy components ──
    ('rgba(154,123,60,',  'rgba(160,160,160,'),
    ('rgba(18,28,46,',    'rgba(10,10,10,'),
    ('rgba(212,176,96,',  'rgba(176,176,176,'),
]

# ═══════════════════════════════════════════════════════
# 2. HERO PRICE BLOCK → más transparente
# ═══════════════════════════════════════════════════════
PRICE_BLOCK_OLD = 'backdrop-filter: blur(8px);'
PRICE_BLOCK_NEW = 'backdrop-filter: blur(2px);'

# ═══════════════════════════════════════════════════════
# 3. DESKTOP MEDIA QUERY → full-width
# ═══════════════════════════════════════════════════════
DESKTOP_OLD_RE = re.compile(
    r'@media\s*\(min-width:\s*768px\)\s*\{'
    r'\s*body\s*\{[^}]+display:\s*flex[^}]+\}'         # body { ... display:flex ... }
    r'\s*\.phone\s*\{[^}]*(?:720px|max-width:\s*720)[^}]*\}'  # .phone { ...720px... }
    r'\s*\.notch\s*\{\s*display:\s*none;?\s*\}'
    r'\s*\.status\s*\{\s*display:\s*none;?\s*\}'
    r'\s*\}',
    re.DOTALL
)

DESKTOP_NEW = """@media (min-width: 768px) {
  body {
    display: block;
    background: var(--ivory);
    min-height: 100vh;
  }
  .phone {
    width: 100% !important;
    max-width: none !important;
    box-shadow: none !important;
    border-radius: 0;
    min-height: 100vh;
  }
  .phone > .sec,
  .phone > .size-howto,
  .phone > .carrusel-section,
  .phone > .blog-toggle-wrap,
  .phone > .blog-collapsible {
    padding-left: max(0px, calc((100% - 1120px) / 2));
    padding-right: max(0px, calc((100% - 1120px) / 2));
  }
  .phone > .cc-relacionados {
    margin-left: max(24px, calc((100% - 1072px) / 2));
    margin-right: max(24px, calc((100% - 1072px) / 2));
  }
  .hero { min-height: 620px; }
  .hero-content {
    padding-left: max(24px, calc((100% - 1072px) / 2));
    max-width: calc(max(24px, calc((100% - 1072px) / 2)) + 560px);
  }
  .hero-img { width: 62%; right: 0; }
  .hero-title { font-size: 64px; }
  .hero-video-wrap { max-width: 600px; }
  .cta-gold, .hero-cta { max-width: 520px; margin-left: auto; margin-right: auto; }
  .notch { display: none; }
  .status { display: none; }
}"""

# Also kill the duplicate .notch media query that some pages have
NOTCH_DUP_RE = re.compile(
    r'\n@media\s*\(min-width:\s*768px\)\s*\{\s*\.notch\s*\{\s*display:\s*none;?\s*\}\s*\}',
)

# ═══════════════════════════════════════════════════════
# GATHER FILES
# ═══════════════════════════════════════════════════════
files = sorted(glob.glob('**/*.html', recursive=True))
files = [f for f in files if not any(x in f for x in ['_bak', 'node_modules', '.git', 'bak-'])]
print(f'Archivos HTML encontrados: {len(files)}')

stats = {'color': 0, 'desktop': 0, 'price': 0, 'notch_dup': 0}
changed_files = []

for fpath in files:
    with open(fpath, 'r', encoding='utf-8') as fh:
        original = fh.read()

    html = original

    # 1. Color replacements
    for old, new in COLOR_REPLACEMENTS:
        if old in html:
            html = html.replace(old, new)

    # 2. Price block transparency
    if PRICE_BLOCK_OLD in html:
        html = html.replace(PRICE_BLOCK_OLD, PRICE_BLOCK_NEW)
        stats['price'] += 1

    # 3. Desktop media query → full-width
    m = DESKTOP_OLD_RE.search(html)
    if m:
        html = html[:m.start()] + DESKTOP_NEW + html[m.end():]
        stats['desktop'] += 1

    # 4. Remove duplicate .notch media query
    html, n = NOTCH_DUP_RE.subn('', html)
    stats['notch_dup'] += n

    if html != original:
        color_diffs = sum(1 for old, new in COLOR_REPLACEMENTS if old in original and old not in html)
        stats['color'] += color_diffs
        changed_files.append(fpath)
        with open(fpath, 'w', encoding='utf-8', newline='') as fh:
            fh.write(html)

print(f'\nArchivos modificados: {len(changed_files)}')
print(f'Reemplazos de color: {stats["color"]}')
print(f'Media query desktop -> full-width: {stats["desktop"]}')
print(f'Price block transparencia: {stats["price"]}')
print(f'Notch duplicado removido: {stats["notch_dup"]}')

if not changed_files:
    print('\n⚠️  No se hizo ningún cambio.')
    sys.exit(1)

# Show first few changed files
print('\nPrimeros archivos cambiados:')
for f in changed_files[:10]:
    print(f'  {f}')
if len(changed_files) > 10:
    print(f'  ... y {len(changed_files) - 10} más')

# Verify no gold/navy remnants in index.html
with open('index.html', 'r', encoding='utf-8') as fh:
    idx = fh.read()

remnants = []
for pattern in ['#9A7B3C', '#C4A35A', '#D4B060', '#121C2E', '#1E2D47', '#0e1828',
                '#D8D2C8', '#F5F0E8', '#7a7060', 'rgba(154,123,60']:
    if pattern in idx:
        remnants.append(pattern)

if remnants:
    print(f'\n⚠️  Restos de colores viejos en index.html: {remnants}')
else:
    print('\n✅ index.html limpio de colores viejos')
