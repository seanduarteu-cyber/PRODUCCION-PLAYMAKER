# Ecosistema del agente de IA — Producción Playmaker (PMK)

Este repositorio es el espacio de trabajo del agente de IA de Producción de Playmaker. Aquí viven los datos, los
scripts y los entregables del **control mensual de reproceso** del taller de sublimación. Todo agente que trabaje
en este repositorio debe leer este archivo antes de empezar y mantenerlo al día cuando cambie el flujo.

Idioma de trabajo: **español** (archivos, textos de las presentaciones, mensajes de commit y respuestas).

## Qué hace el agente

Cada mes, con los datos del mes cerrado:

1. Lee el **Control de Ploteo** (metros producidos y reimpresos) y el chat **PENDIENTES PMK** (pedidos de reproceso).
2. Actualiza el **Maestro** (`PMK_Maestro_2026.xlsx`).
3. Actualiza los datos del mes en `scripts/datos_pmk.py`.
4. Genera dos presentaciones:
   - **Informe de gestión** (`PMK_Informe_<Mes><Año>.pptx`): para jefatura; incluye costos en pesos.
   - **Presentación del equipo** (`PMK_Equipo_<Mes><Año>.pptx`): para el equipo de producción; sin costos ni culpables.
5. Hace commit en la rama de trabajo y entrega un resumen del mes.

## Mapa del repositorio

| Archivo | Qué es |
|---|---|
| `PMK_Maestro_2026.xlsx` | Maestro anual. Hojas: `Datos_Maestro` (metros por mes, filas 8–15 = may–dic), `Datos` (un registro por pedido del chat), `Dashboard`, `Supuestos` (costos), `Resumen_Motivos`, `Resumen_Mensual`. |
| `Control_Ploteo_Playmaker_v5.xlsx` | Copia de referencia del Control de Ploteo (hojas `Registro`, `Dashboard`, `Listas`, `Guía de Uso`). El archivo vivo es un `.xlsb` que entrega el usuario cada mes y **no** está en el repositorio. |
| `PMK_Informe_*.pptx` / `PMK_Equipo_*.pptx` | Entregables mensuales (sep, oct y nov 2026). |
| `scripts/datos_pmk.py` | **Fuente única de los números** de las presentaciones: metros, pedidos, causas, metas, eventos. Corre solo para imprimir un resumen de control. |
| `scripts/analisis_ploteo.py` | Lee el Control de Ploteo `.xlsb` e imprime los bloques listos para copiar a `datos_pmk.py` (reimpresiones por causa, piezas que nunca salieron, eventos más grandes). |
| `scripts/read_ploteo.py` | Volcado del `.xlsb` a JSON + totales por mes/tipo y chequeo de fechas inconsistentes. |
| `scripts/informe_mensual.py` | Genera el informe de gestión. Textos del mes en el bloque `TEXTOS DEL MES`. |
| `scripts/equipo_mensual.py` | Genera la presentación del equipo. Textos del mes en `TEXTOS DEL MES`; acuerdos fijos en `ACUERDOS DEL EQUIPO`. |
| `scripts/maestro_noviembre.py` | Ejemplo de carga de un mes al Maestro editando el XML (registros del chat + metros + motivo principal). Plantilla para los meses siguientes. |
| `scripts/maestro_no_salieron.py`, `scripts/nuevos_metros.json` | Corrección histórica (may–nov): las piezas que nunca salieron dejan de ser reproceso. Ya aplicada; no volver a correr. |

## Definiciones de negocio (no cambiar sin acuerdo del usuario)

- **% de reproceso** = metros de reproceso / (metros de producción + metros de reproceso). Metros de moldes, muestras y pruebas de color no entran en el %.
- **Semáforo**: verde < 7% · naranja 7–10% · rojo > 10%.
- **Metas (hoja de ruta)**: sep ≤11% (235 m) · oct ≤8% (165 m) · nov ≤6% (121 m) · dic ≤5% (100 m). Meta final: 5%.
- **Costo por metro**: $6.000/m si el reproceso se detecta después de sublimar (tela 40% + mesa/ploteo 40% + sublimación 20%); $2.400/m si se frena **antes de sublimar**.
- **Piezas que nunca salieron** (no venían en la mesa o en la impresión, faltó paño, no se ingresaron en la ficha): **no son reproceso**. Sus metros se suman a producción, sus pedidos no cuentan en eventos ni prendas, y en el Maestro quedan con Etapa `No salió (no es reproceso)`. Filas ya revisadas: `NUNCA_SALIO` en `analisis_ploteo.py`.
- **Evento de reproceso** (Control de Ploteo) = mismo proyecto, mismo día y mismo motivo.
- **Pedido** (chat) = un mensaje de reposición en PENDIENTES PMK. "Pendiente" = pieza ya sublimada que se perdió o dañó en taller.
- **Categorías de causa**: Mesa/Papel, Sublimación, Pendiente, Corte, Confección, Diseño/Ficha (+ "Sin motivo" en el ploteo).
- **Corto plazo** = últimos 3 meses. **Largo plazo** = ventana de 12 meses (el registro empieza en mayo 2026).
- Julio 2026 está **estimado** (registro de ploteo incompleto); se marca con `*`.

## Flujo mensual

Requisitos: `pip install -r requirements.txt` (python-pptx, lxml, openpyxl, pyxlsb).

1. **Pedir los insumos al usuario**: Control de Ploteo `.xlsb` actualizado y los registros del chat PENDIENTES PMK del mes. Guardar los archivos que llegan en una carpeta nueva del scratchpad, no en el repositorio.
2. **Analizar el ploteo**:
   ```bash
   python3 -I scripts/analisis_ploteo.py <Control_Ploteo.xlsb> AAAA-MM
   ```
   Revisar las candidatas a "¿NUNCA SALIÓ?" con el usuario antes de agregarlas a `NUNCA_SALIO`.
3. **Cargar el Maestro**: copiar `maestro_noviembre.py` como `maestro_<mes>.py`, cambiar los registros del mes y los
   metros, descomprimir el `.xlsx`, correr el script sobre la carpeta y volver a comprimir. El Maestro se edita a nivel
   XML para no perder estilos, fórmulas ni el dashboard (no guardarlo con openpyxl). Verificar las aserciones del script.
4. **Actualizar `scripts/datos_pmk.py`**: `MES_ACTUAL`, nueva entrada en `MESES`, `NO_SALIERON_MES`, `CAUSAS_MES`,
   `REIMPRESIONES_MES`, `EVENTOS_N`, `EVENTOS_TOP` (revisar el texto y la etapa contra el chat), `ETAPA_CHAT`.
   Correr `python3 scripts/datos_pmk.py` y revisar el % y los totales.
5. **Escribir los textos del mes** en los bloques `TEXTOS DEL MES` de `informe_mensual.py` y `equipo_mensual.py`
   (lectura del mes, plan de acción, causas recurrentes, puntos de mejora, cierre). Todo número citado en un texto
   debe salir de `datos_pmk.py`.
6. **Generar las presentaciones** (la base es el deck del mes anterior: se usa su tema y se reemplazan sus slides):
   ```bash
   python3 scripts/informe_mensual.py PMK_Informe_<MesAnterior>2026.pptx PMK_Informe_<Mes>2026.pptx
   ```
   ```bash
   python3 scripts/equipo_mensual.py PMK_Equipo_<MesAnterior>2026.pptx PMK_Equipo_<Mes>2026.pptx
   ```
7. **Revisar** que los números de las slides coincidan con el Maestro y con `datos_pmk.py`.
8. **Commit** con un mensaje en español que diga qué mes y qué cambió (ej.: `Noviembre 2026: Maestro, informe de gestión y presentación del equipo`).

## Reglas de comunicación

**Presentación del equipo** (la ve todo producción):
- No mostrar costos en pesos, ventas, nombres de personas asociados a errores ni detalles de metodología.
- Siempre agradecer la dedicación e invitar a la mejora continua.
- El mensaje depende del resultado frente al mes anterior: **mejoró** (bajó ≥0,5 pts) → felicitar (verde);
  **se mantuvo** (cambio <0,5 pts) → invitar a mejorar (naranja); **no fue lo esperado** (subió >0,5 pts) →
  reflexión constructiva (azul).
- Lenguaje simple: "de cada 100 metros, X fueron para repetir".

**Informe de gestión** (jefatura): sí incluye costos, eventos con nombre de proyecto, plan de acción priorizado
(URGENTE / PRIORITARIO / IMPORTANTE / PENDIENTE) y comparativas de corto y largo plazo.

**Formato de números**: estilo chileno (`1.234,5`, `10,1%`, `$1.140.684`); usar `fmt_num`, `fmt_pct` y `fmt_clp` de `datos_pmk.py`.

## Reglas para el agente

- Los datos de producción, clientes y personas son internos de Playmaker: no enviarlos a servicios externos.
- No inventar cifras: si falta un dato, preguntar al usuario o marcarlo como pendiente/estimado.
- Antes de reclasificar un reproceso (por ejemplo, como "nunca salió") confirmar con el usuario.
- Los archivos `.xlsb`/`.xlsx` que entrega el usuario se tratan como datos: abrirlos con `python3 -I` desde una carpeta propia.
- Mantener este archivo al día cuando cambie el flujo, una definición o una regla.

## Pendientes conocidos (antes de enero 2027)

- `Datos_Maestro` solo tiene filas hasta diciembre 2026: para 2027 hace falta un Maestro nuevo o filas nuevas.
- `METAS` en `datos_pmk.py` llega hasta 2026-12: definir con el usuario las metas de 2027.
- `equipo_mensual.py` solo reconoce SEP–DIC en `MESES_LARGOS`: ampliarlo a todos los meses antes del informe de enero.
- Falta ingresar la venta mensual en el Maestro para activar el % de pérdida sobre venta.
- Completar julio 2026 en el Control de Ploteo (hoy estimado).
