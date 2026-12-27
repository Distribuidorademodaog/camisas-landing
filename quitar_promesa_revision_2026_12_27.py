"""Quita la promesa de revisar/probar/rechazar antes de pagar (regla dura del dueño:
fraude en contraentrega) y alarga priceValidUntil. 2026-12-27.

El script del 2026-09-05 limpió el HTML de algunas frases pero no las fuentes
(posts.json, pillars.json, _landings), y quedaron variantes vivas en 3 páginas.
"""
import glob, io, sys

REEMPLAZOS = [
    # blog/pago-contraentrega-seguro (HTML + posts.json)
    ("llega a tu dirección, lo revisas físicamente, y solo pagas si te queda y te gusta.",
     "llega a tu dirección y pagas en ese momento, al recibirlo."),
    ("5. Revisas el producto frente al transportador. 6. Si te gusta, pagas en efectivo, Nequi o Daviplata. Si no, lo devuelves sin costo.",
     "5. Recibes tu pedido y pagas al transportador en efectivo, Nequi o Daviplata. 6. Si la talla no te queda, la cambias sin costo dentro de los 30 días."),
    ("1. El vendedor asume el costo del transporte si rechazas el producto. Por eso pocos vendedores ofrecen contraentrega — requiere confianza en que el producto cumple.",
     "1. El vendedor asume el costo del transporte de ida y vuelta si el pedido no se recibe. Por eso pocos vendedores ofrecen contraentrega."),
    ('<li><strong>"Estoy obligado a recibir el paquete":</strong> falso. Puedes rechazarlo en el momento sin dar explicaciones y sin ningún cobro.</li>',
     ""),
    # posts.json (otros blogs)
    ("el producto llega a tu casa y pagas ahí mismo, sin adelantar nada. Si no, lo devuelves al transportador en el momento, sin pagar nada. Cero riesgo.",
     "el producto llega a tu casa y pagas ahí mismo, sin adelantar nada. Si la talla no te queda, la cambias sin costo dentro de los 30 días."),
    ("Si el producto no llega como esperabas (talla incorrecta, calidad pobre, defecto, no se parece a la foto), simplemente lo devuelves al transportador en el momento. No pagas nada. Cero compromiso, cero riesgo.",
     "Si la talla no te queda, la cambias sin costo dentro de los 30 días siguientes. No adelantas dinero en ningún momento antes de la entrega."),
    ("Con contraentrega, la 'devolución' es inmediata: rechazas el paquete y listo. No has pagado, no tienes nada que recuperar. Es especialmente útil si vives en zonas rurales o ciudades pequeñas donde devolver es complicado.",
     "Con contraentrega no adelantas dinero: pagas cuando el pedido llega a tu puerta. Es especialmente útil si vives en zonas rurales o ciudades pequeñas, donde reclamar un pago anticipado es complicado."),
    ("pides 3XL y te llega. Si no queda como esperabas (muy ajustada o muy grande), la devuelves al transportador sin pagar nada. Cero compromiso económico hasta confirmar el ajuste.",
     "pides 3XL, te llega a la puerta y pagas al recibirla. Si no queda como esperabas (muy ajustada o muy grande), la cambias sin costo dentro de los 30 días."),
    # pillars.json
    ("Pago contraentrega elimina ese riesgo: revisas el producto físicamente, te lo pruebas, y solo pagas si te queda. Si no, lo devuelves al transportador sin haber pagado nada.",
     "Pago contraentrega elimina ese riesgo: no adelantas dinero y pagas solo cuando el pedido llega a tu puerta. Si la talla no te queda, la cambias sin costo dentro de los 30 días."),
    # camisas-hombre-colombia
    ("Nada de anticipos ni sorpresas. Revisas tu pedido y luego pagas. ",
     "Nada de anticipos ni sorpresas. "),
    # pack-camisas-polo-hombre (HTML, FAQ schema, _landings, llms-full)
    ("como es pago contraentrega puedes recibirlo, revisarlo y pagarlo al momento.",
     "como es pago contraentrega lo pagas al momento de recibirlo."),
    # schema
    ('"priceValidUntil": "2026-12-31"', '"priceValidUntil": "2027-12-31"'),
]

ARCHIVOS = (glob.glob("*.html") + glob.glob("blog/*.html") + glob.glob("guias/*.html")
            + glob.glob("_landings/*") + glob.glob("_cities/*") + glob.glob("_blog/*")
            + ["posts.json", "pillars.json", "llms-full.txt", "llms.txt"])

usos = {a: 0 for a, _ in REEMPLAZOS}
tocados = 0
import os
for f in [x for x in ARCHIVOS if os.path.isfile(x)]:
    raw = open(f, "rb").read()
    try:
        t = raw.decode("utf-8")
    except UnicodeDecodeError:
        continue
    nuevo = t
    for a, b in REEMPLAZOS:
        n = nuevo.count(a)
        if n:
            usos[a] += n
            nuevo = nuevo.replace(a, b)
    if nuevo != t:
        open(f, "wb").write(nuevo.encode("utf-8"))
        tocados += 1

print("archivos modificados:", tocados)
for a, n in usos.items():
    print(f"{n:4d}  {a[:70]}")
if any(n == 0 for n in usos.values()):
    sys.exit("AVISO: algún reemplazo no encontró su texto")
