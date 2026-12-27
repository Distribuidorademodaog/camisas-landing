# -*- coding: utf-8 -*-
"""
Checkout de los packs: el cliente elige una camisa y cree que puede elegir las 3 de una,
sin ver que debe pulsar "Siguiente camisa". (Pedido del dueño, 2026-12-27.)

Cuando el boton dice "Siguiente camisa" y ya esta habilitado (la camisa de este paso
ya se eligio), se pone azul oscuro con letra blanca y palpita (crece y titila) para
llamar la atencion. Un MutationObserver sobre el boton lo detecta en todos los caminos
(adelante, atras, pack 3 o 5) sin tocar la logica del checkout.

Uso:  python boton_siguiente_camisa_2026_12_27.py [--dry-run]
"""
import glob
import io
import os
import sys

DRY = "--dry-run" in sys.argv
os.chdir(os.path.dirname(os.path.abspath(__file__)))

ANCLA_CSS = ".co-next:disabled { opacity:0.38; cursor:not-allowed; }"
CSS = ANCLA_CSS + """
/* Siguiente camisa: azul oscuro y palpitando tras elegir la camisa (2026-12-27) */
.co-next.co-next-pulse {
  background:#0F1A2E; color:#fff; box-shadow:0 0 0 0 rgba(15,26,46,0.55);
  animation:coNextPulse 1.1s ease-in-out infinite;
}
@keyframes coNextPulse {
  0%,100% { transform:scale(1);    background:#0F1A2E; box-shadow:0 0 0 0 rgba(37,99,235,0.6); }
  50%     { transform:scale(1.05); background:#1D4ED8; box-shadow:0 0 0 8px rgba(37,99,235,0); }
}
@media (prefers-reduced-motion: reduce) {
  .co-next.co-next-pulse { animation:coNextBlink 1.4s steps(2,start) infinite; }
  @keyframes coNextBlink { to { background:#1D4ED8; } }
}"""

JS = """<script>
// Siguiente camisa: azul oscuro y palpitando cuando ya se eligio la camisa (2026-12-27)
(function () {
  var b = document.getElementById('coNextBtn');
  if (!b || !window.MutationObserver) return;
  function marcar() {
    var txt = b.textContent || '', on = false;
    if (!b.disabled) {
      if (/^\\s*Siguiente camisa/i.test(txt)) on = true;
      // ultima camisa: el boton dice Continuar (solo en los pasos de camisa, no en talla/pack)
      else if (/^\\s*Continuar/i.test(txt)) {
        try { on = currentStep >= STEP_SHIRT && currentStep < STEP_SHIRT + S.packQty; } catch (e) {}
      }
      // formulario: Confirmar pedido palpita cuando los datos obligatorios estan completos
      else if (/Confirmar pedido/i.test(txt)) on = datosCompletos();
    }
    if (b.classList.contains('co-next-pulse') !== on) b.classList.toggle('co-next-pulse', on);
  }
  function datosCompletos() {
    var ids = ['f_nombre', 'f_cedula', 'f_ciudad', 'f_barrio', 'f_direccion', 'f_celular'];
    for (var i = 0; i < ids.length; i++) {
      var el = document.getElementById(ids[i]);
      if (!el || el.offsetParent === null) continue;   // campo que esta pagina no pide
      var val = (el.value || '').trim();
      if (!val) return false;
      if (ids[i] === 'f_celular' && val.replace(/\\D/g, '').length < 10) return false;
    }
    return !!document.getElementById('f_nombre') && !!document.getElementById('f_celular');
  }
  document.addEventListener('input', function (e) {
    if (e.target && /^f_/.test(e.target.id || '')) marcar();
  });
  new MutationObserver(marcar).observe(b, { attributes: true, attributeFilter: ['disabled'],
                                            childList: true, characterData: true, subtree: true });
  marcar();
})();
</script>
</body>"""

n = 0
for f in sorted(glob.glob("*.html")):
    with io.open(f, encoding="utf-8", newline="") as h:
        t = h.read()
    if 'id="coNextBtn"' not in t or "co-next-pulse" in t:
        continue
    if t.count(ANCLA_CSS) != 1 or t.count("</body>") != 1:
        print("SIN ANCLA, se salta:", f)
        continue
    t = t.replace(ANCLA_CSS, CSS).replace("</body>", JS)
    n += 1
    if not DRY:
        with io.open(f, "w", encoding="utf-8", newline="") as h:
            h.write(t)
print("paginas cambiadas: %d%s" % (n, " (dry-run)" if DRY else ""))
