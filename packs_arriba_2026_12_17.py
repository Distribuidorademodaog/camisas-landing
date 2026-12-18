# -*- coding: utf-8 -*-
"""
Los 3 packs suben justo debajo del hero y se redisenan -- 2026-12-17.

  - Bloque nuevo (clases pkx-*) antes del video de la tela, en las 79 paginas
    con checkout: el pack de 3 es la tarjeta grande destacada; los packs de 2
    y de 5 van en dos tarjetas pequenas debajo.
  - El bloque viejo de packs se quita de su sitio (mas abajo); la tabla de
    medidas que compartia seccion se queda donde estaba.
  - Los botones siguen siendo .pack-btn dentro de [data-pack-qty], que es lo
    que escucha el checkout. Se conserva la clase pack-container (la exige
    verificar_cambios.py).

Uso:  python packs_arriba_2026_12_17.py [--dry-run]
"""
import glob
import io
import sys

CSS = """<style>
/* PACKS ARRIBA 2026-12-17 */
.pkx-sec{background:var(--ivory);padding:30px 0 30px;}
.pkx-head{padding:0 24px;text-align:center;}
.pkx-kicker{font-family:'Outfit',sans-serif;font-size:10px;font-weight:700;letter-spacing:.2em;text-transform:uppercase;color:var(--gold);margin-bottom:8px;}
.pkx-title{font-family:'Cormorant Garamond',serif;font-size:34px;font-weight:700;line-height:1.05;letter-spacing:-.02em;color:var(--navy);}
.pkx-title em{font-style:italic;color:var(--gold);}
.pkx-sub{font-family:'Outfit',sans-serif;font-size:12px;color:var(--muted);margin-top:8px;}
.pkx-wrap{padding:26px 16px 0;gap:14px;}
.pkx-card{position:relative;border-radius:16px;font-family:'Outfit',sans-serif;}
.pkx-hero{background:linear-gradient(160deg,#1E2D47 0%,#121C2E 62%);border:2px solid var(--gold-bright);padding:30px 20px 20px;color:#fff;box-shadow:0 18px 40px rgba(18,28,46,.38),0 0 0 5px rgba(212,176,96,.16);}
.pkx-ribbon{position:absolute;top:-15px;left:50%;transform:translateX(-50%);white-space:nowrap;background:linear-gradient(135deg,var(--gold-light),var(--gold-bright));color:var(--navy);font-size:11.5px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;padding:7px 18px;border-radius:999px;box-shadow:0 6px 16px rgba(0,0,0,.28);}
.pkx-hero-top{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;}
.pkx-label{font-size:10px;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:var(--gold-bright);margin-bottom:4px;}
.pkx-name{font-family:'Cormorant Garamond',serif;font-size:38px;font-weight:700;line-height:1;color:#fff;}
.pkx-save{flex:none;background:rgba(42,200,100,.14);border:1px solid rgba(79,216,138,.45);border-radius:10px;padding:7px 12px;text-align:center;font-size:9.5px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:#7be3a8;}
.pkx-save strong{display:block;font-family:'Cormorant Garamond',serif;font-size:24px;font-weight:700;letter-spacing:0;line-height:1.05;color:#4fd88a;}
.pkx-price-row{display:flex;align-items:baseline;gap:12px;margin-top:16px;}
.pkx-price{font-family:'Cormorant Garamond',serif;font-size:56px;font-weight:700;line-height:.95;letter-spacing:-.02em;color:var(--gold-bright);}
.pkx-old{font-size:17px;color:rgba(255,255,255,.45);text-decoration:line-through;}
.pkx-unit{font-size:14px;font-weight:600;color:#fff;margin-top:8px;}
.pkx-perks{list-style:none;margin:16px 0 18px;padding:14px 0 0;border-top:1px solid rgba(255,255,255,.12);display:grid;grid-template-columns:1fr 1fr;gap:8px 10px;}
.pkx-perks li{font-size:12px;line-height:1.3;color:rgba(255,255,255,.85);display:flex;gap:6px;}
.pkx-perks li::before{content:'\\2713';color:#4fd88a;font-weight:700;}
.pack-btn.pkx-btn-main{background:linear-gradient(135deg,var(--gold-light),var(--gold-bright));color:var(--navy);font-size:15px;padding:17px 14px;border-radius:10px;box-shadow:0 8px 24px rgba(212,176,96,.4);animation:pkxPulse 2.4s ease-in-out infinite;}
@keyframes pkxPulse{0%,100%{transform:scale(1);}50%{transform:scale(1.025);}}
@media (prefers-reduced-motion:reduce){.pack-btn.pkx-btn-main{animation:none;}}
.pkx-duo{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:10px;}
.pkx-mini{background:#fff;border:1px solid rgba(18,28,46,.14);padding:16px 12px 12px;text-align:center;display:flex;flex-direction:column;box-shadow:0 4px 14px rgba(18,28,46,.06);}
.pkx-mini .pkx-label{color:var(--gold);}
.pkx-mini .pkx-name{font-size:25px;color:var(--navy);}
.pkx-mini .pkx-price{font-size:31px;color:var(--navy);display:block;margin-top:10px;}
.pkx-mini .pkx-old{font-size:12px;color:#9ca3af;display:block;margin-top:2px;min-height:15px;}
.pkx-mini .pkx-unit{font-size:11.5px;font-weight:500;color:#4a5568;margin-top:6px;flex:1;}
.pkx-mini .pkx-unit b{display:block;color:var(--green);font-weight:700;}
.pkx-tag{position:absolute;top:-10px;left:50%;transform:translateX(-50%);white-space:nowrap;background:var(--green);color:#fff;font-size:9px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;padding:4px 10px;border-radius:999px;}
.pack-btn.pkx-btn-mini{margin-top:12px;padding:11px 8px;font-size:11.5px;background:transparent;border:1.5px solid var(--navy);color:var(--navy);}
</style>"""

HTML = """  <!-- ═══════ PACKS (arriba) ═══════ -->
  %s
  <div class="sec pkx-sec" id="packs">
    <div class="pkx-head">
      <div class="pkx-kicker">Elige tu pack</div>
      <h2 class="pkx-title">Más camisas, <em>más ahorro.</em></h2>
      <p class="pkx-sub">Pago contraentrega · Envío gratis · Cambios por talla</p>
    </div>
    <div class="pack-container pkx-wrap">

      <div class="pkx-card pkx-hero" data-pack-qty="3" data-pack-price="295000">
        <div class="pkx-ribbon">🏆 Más vendido</div>
        <div class="pkx-hero-top">
          <div>
            <div class="pkx-label">Pack Popular</div>
            <div class="pkx-name">3 Camisas</div>
          </div>
          <div class="pkx-save">Ahorras<strong>$50.000</strong></div>
        </div>
        <div class="pkx-price-row"><span class="pkx-price">$295.000</span><span class="pkx-old">$345.000</span></div>
        <div class="pkx-unit">Solo $98.333 por camisa</div>
        <ul class="pkx-perks">
          <li>3 colores a tu elección</li>
          <li>Envío gratis</li>
          <li>Pagas al recibir</li>
          <li>Cambios por talla</li>
        </ul>
        <button class="pack-btn pkx-btn-main">Quiero el pack de 3 →</button>
      </div>

      <div class="pkx-duo">
        <div class="pkx-card pkx-mini" data-pack-qty="2" data-pack-price="215000">
          <div class="pkx-label">Pack Básico</div>
          <div class="pkx-name">2 Camisas</div>
          <span class="pkx-price">$215.000</span>
          <span class="pkx-old"></span>
          <div class="pkx-unit">$107.500 por camisa</div>
          <button class="pack-btn pkx-btn-mini">Elegir</button>
        </div>
        <div class="pkx-card pkx-mini" data-pack-qty="5" data-pack-price="430000">
          <div class="pkx-tag">Mayor ahorro</div>
          <div class="pkx-label">Pack Pro</div>
          <div class="pkx-name">5 Camisas</div>
          <span class="pkx-price">$430.000</span>
          <span class="pkx-old">$575.000</span>
          <div class="pkx-unit">$86.000 por camisa<b>Ahorras $145.000</b></div>
          <button class="pack-btn pkx-btn-mini">Elegir</button>
        </div>
      </div>

    </div>
  </div>

""" % CSS

M_VIDEO = "  <!-- VIDEO TELA"
M_PACKS = "  <!-- ═══════ PACKS ═══════ -->"
M_TABLA = "    <!-- TABLA DE MEDIDAS -->"
ABRE = '  <div class="sec sec-light" style="padding-bottom:36px;">'


def main():
    dry = "--dry-run" in sys.argv
    n = 0
    errores = []
    for f in sorted(glob.glob("*.html")):
        h = io.open(f, encoding="utf-8", newline="").read()
        if "pickPack(this," not in h:
            continue
        nl = "\r\n" if "\r\n" in h else "\n"
        if "pkx-sec" in h:
            errores.append(f + ": ya aplicado"); continue
        if h.count(M_VIDEO) != 1 or h.count(M_PACKS) != 1 or h.count(M_TABLA) != 1:
            errores.append(f + ": marcadores"); continue
        a = h.index(M_PACKS); b = h.index(M_TABLA)
        viejo = h[a:b]
        if not viejo.startswith(M_PACKS + nl + ABRE + nl) or viejo.count('data-pack-qty=') != 3:
            errores.append(f + ": bloque viejo inesperado"); continue
        h = h[:a] + "  <!-- ═══════ TABLA DE MEDIDAS (los packs subieron bajo el hero) ═══════ -->" + nl + ABRE + nl + h[b:]
        v = h.index(M_VIDEO)
        h = h[:v] + HTML.replace("\n", nl) + h[v:]
        if h.count('data-pack-qty=') != 3 or h.count("pack-container") < 2:
            errores.append(f + ": conteo final"); continue
        n += 1
        if not dry:
            io.open(f, "w", encoding="utf-8", newline="").write(h)
    print("paginas:", n)
    for e in errores:
        print("!!", e)
    print("(DRY-RUN, no se escribio)" if dry else "aplicado")
    if errores:
        raise SystemExit(1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
