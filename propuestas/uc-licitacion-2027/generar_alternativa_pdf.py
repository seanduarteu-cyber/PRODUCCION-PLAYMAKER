"""Genera la alternativa comercial de la oferta a la UC, en documento separado y en tamaño carta vertical:

  entrega/Playmaker_UC_Alternativa_Comercial_Abono.pdf

Propone un abono de 50% de la orden de compra de la canasta 2027 para iniciar la producción, caucionado al 100% con
boleta de garantía bancaria, como pide la sección 11 de las bases. Va aparte porque las bases no conceden anticipos y
el Anexo 2 (punto 5) pide que cualquier alternativa comercial se presente en documento separado: la oferta base de los
Archivos 1, 2 y 3 no la incluye ni depende de ella.

Toma los valores de la canasta de presentacion/datos_presentacion.json (los mismos del Anexo 5 del Archivo 3).

Uso: python3 generar_alternativa_pdf.py
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from generar_anexos_pdf import css, cabecera, e, pct
from generar_archivo3_pdf import DATOS, EXTRA_CSS, FECHA, NODE_CARTA, firma, kv, pesos

AQUI = Path(__file__).resolve().parent
SALIDA = AQUI / "entrega" / "Playmaker_UC_Alternativa_Comercial_Abono.pdf"
PIE = "Playmaker SpA. Alternativa comercial en documento separado. Licitación UC 2027 a 2029"
ABONO = 0.50

CSS_ALT = """
.alt h1 { font-size: 19pt; margin-bottom: 2mm; }
.alt h2 { margin: 4.5mm 0 2mm; }
.alt td { padding-top: 1.1mm; padding-bottom: 1.1mm; }
.alt .cond td:first-child { width: 25%; }
.alt table.val td:first-child { width: 70%; }
.alt .firma { margin-top: 8mm; }
"""


def html(d):
    c = d["canasta"]
    plazo = f"{d['plazoIni']} días hábiles"
    abono = round(c["total"] * ABONO)
    saldo = c["total"] - abono
    p_abono, p_saldo = pct(ABONO), pct(1 - ABONO)

    propuesta = [
        ("Orden de compra", "La de la canasta 2027 del Anexo 5, que es la entrega inicial del contrato."),
        ("Abono", f"{p_abono} del valor total de la orden de compra, IVA incluido, para iniciar la producción."),
        ("Plazo de entrega", f"{plazo} desde la aprobación de los diseños y la recepción del abono."),
        ("Saldo", f"El {p_saldo} restante, a 30 días corridos desde la recepción de la factura de la entrega, con la "
                  f"recepción conforme, como indican las bases."),
        ("Caución del abono", f"Boleta de garantía bancaria de ejecución inmediata a favor de la Pontificia "
                              f"Universidad Católica de Chile (RUT 81.698.900-0), por el 100% del abono, vigente hasta "
                              f"su total amortización más 60 días corridos, como exige la sección 11 de las bases."),
        ("Amortización", "El abono se descuenta del valor de la entrega de la canasta y queda amortizado con su "
                         "recepción conforme."),
        ("Precios y condiciones", "Sin cambios: los de la oferta base, con sus descuentos, garantías y multas."),
        ("Autorización", "Requiere la autorización previa y por escrito de la UC, según la sección 11 de las bases."),
    ]
    valores = [
        ("", "Canasta 2027, valor neto del Anexo 5", c["neto"]),
        ("iva", f"IVA {pct(d['iva'])}", c["iva"]),
        ("sub", "Total de la orden de compra con IVA", c["total"]),
        ("", f"Abono de {p_abono}, IVA incluido", abono),
        ("", f"Saldo de {p_saldo}, a 30 días de la factura de la entrega", saldo),
        ("tot", "Boleta de garantía bancaria del abono (100%)", abono),
    ]
    filas = "".join(f"<tr class='{cl}'><td>{e(t)}</td><td class='n'>{pesos(v)}</td></tr>" for cl, t, v in valores)

    cuerpo = f"""
<section class="alt">
<div class="eyebrow">Alternativa comercial en documento separado de la oferta base</div>
<h1>Abono para iniciar la producción de la canasta 2027</h1>
<p class="lead">Playmaker SpA presenta esta alternativa en documento separado, como indica el punto 5 del Anexo 2. La
oferta base de los Archivos 1, 2 y 3 no la incluye ni depende de ella: es una opción que la UC puede aceptar o no, y
si no la acepta, rige la oferta base sin cambios.</p>

<h2>Lo que se propone</h2>
{kv([(e(a), e(b)) for a, b in propuesta], 'kv cond')}

<h2>Valores de referencia</h2>
<table class="val">
<thead><tr><th>Concepto</th><th class="n">Monto (CLP)</th></tr></thead>
{filas}</table>
<p class="nota">Valores del Anexo 5 del Archivo 3. El abono se calcula sobre el valor de la orden de compra que emita
la UC.</p>

<h2>Si la UC no acepta esta alternativa</h2>
<p>Rige la oferta base: entrega de la canasta 2027 en {e(plazo)} desde la orden de compra con los diseños y la muestra
patrón aprobados (visto bueno de la UC), y pago a 30 días corridos desde la recepción de la factura, sin
anticipos.</p>
{firma()}
</section>"""
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>Playmaker UC Alternativa Comercial</title>
<style>{css()}{EXTRA_CSS}{CSS_ALT}</style></head><body>{cabecera()}{cuerpo}</body></html>"""


def main():
    subprocess.run([sys.executable, str(AQUI / "presentacion" / "exportar_datos.py")], check=True)
    d = json.loads(DATOS.read_text())
    SALIDA.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        h = Path(tmp) / "alternativa.html"
        h.write_text(html(d), encoding="utf-8")
        subprocess.run(["node", "-e", NODE_CARTA, json.dumps({"html": str(h), "pdf": str(SALIDA), "pie": PIE})],
                       check=True)
    print(SALIDA.relative_to(AQUI))


if __name__ == "__main__":
    main()
