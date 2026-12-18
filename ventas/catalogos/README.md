# Catálogos Playmaker

Catálogos de venta en PDF: 6 por disciplina (fútbol, básquetbol, vóleibol, hockey, rugby y multideporte) y uno general.
Formato vertical 9:16 (una página = una pantalla de celular), con índice y botones clicables. No llevan precios ni plazos.

| Archivo | Estado |
|---|---|
| `salida/Playmaker_Catalogo_Futbol.pdf` | Borrador para revisar (fotos y datos marcados como POR CONFIRMAR) |
| `salida/Pendientes_Futbol.md` | Lista de todo lo que falta, con su página |

## Estilo (según el Manual de Marca)

- **Colores (2.3):** negro dominante, blanco y naranjo #ED6C23 solo como acento (regla 60-30-10). Casi todas las páginas son negras; el índice, líneas, telas y "cómo trabajamos" son blancas. Sin contar los espacios de foto, queda cerca de 65% negro, 23% blanco y 2% naranjo.
- **Títulos (2.4.2):** Gothic CG Nº1, siempre en MAYÚSCULAS. El número de sección va en naranjo y el subtítulo también, como en el manual ("2.2 EL LOGO" / "VERSIÓN HORIZONTAL"). Las secciones se numeran 1, 2, 3… y cada prenda o pack lleva su sub-número (1.1, 1.2…).
- **Textos:** Poppins Regular, con Medium y Bold para destacar.
- **Logo (2.2.2, 2.4.3):** logo horizontal abajo a la izquierda en todas las páginas, alineado con el margen de los títulos y acompañado de WWW.PLAYMAKER.CL (en Gobold Bold Italic). Va blanco sobre negro y negro sobre blanco, sin cajas, sombras ni degradados. El isotipo aparece como marca de agua en la portada y en las portadillas.
- **Botón de cotizar:** barra blanca (negra en páginas blancas) con la flecha en un cuadro naranjo. El de WhatsApp va entero en naranjo.

Todo el estilo está en `plantillas/catalogo.css`.

## Cómo está armado

Todos los catálogos salen de la misma fuente. Si se corrige un módulo común, se actualizan los 7.

| Archivo | Qué contiene | Dónde aparece |
|---|---|---|
| `datos/comun.yaml` | Quiénes somos, líneas, telas, personalización, cómo trabajamos, royalty, pedido mínimo, contacto | En los 7 catálogos |
| `datos/presentacion_salida.yaml` | Módulo "Presentación y salida" | En los 6 por disciplina y una vez en el general |
| `datos/futbol.yaml` | Foto de la portadilla, prendas y packs de fútbol | Solo en fútbol |

Un dato en `null` sale en el PDF como **POR CONFIRMAR**. Para sacar una prenda o un pack, se agrega `incluir: false`.

## Fotos, logos y tipografía

- **Fotos:** se guardan en `assets/fotos/` con el código como nombre de archivo (ej. `FUT-CAMISETA-1.jpg`), en vertical y de al menos 1080 px de ancho. Cada foto reemplaza su espacio marcado de forma automática y se comprime para que el PDF siga liviano. Los códigos están en `salida/Pendientes_*.md`.
- **Logos:** están en `assets/marca/` en vectores (SVG), sacados del Manual de Marca con `herramientas/extraer_marca.py`: logo horizontal, isotipo, logotipo, imagotipo vertical y la URL, en blanco y en negro. Si el manual cambia, se vuelve a correr la herramienta con el PDF nuevo.
- **Gothic CG Nº1:** se copia a `assets/fuentes/` con un nombre que empiece con "gothic" y se usa sola. Mientras no esté, los títulos usan League Gothic, que es la versión libre (licencia OFL) del mismo diseño (Alternate Gothic Nº1). Antes de usar Gothic CG Nº1 hay que confirmar que su licencia permite incrustarla en un PDF.
- **Gobold Bold Italic** no se usa como fuente: el manual la reserva para el logo y la URL, que van como dibujo.

## Generar los PDF

```bash
python3 ventas/catalogos/construir.py futbol
```

```bash
python3 ventas/catalogos/construir.py todos
```

El script necesita Python 3 con `pyyaml`, `jinja2`, `pypdf`, `pillow` y `segno`, además de Node con Playwright (Chromium). Al terminar, avisa si alguna página se desborda.

## Publicación (OneDrive y agente de WhatsApp)

- Los nombres de archivo no llevan tildes, ñ, espacios ni fecha, así que nunca cambian. La versión está escrita en la página de contacto y en las propiedades del PDF.
- Para actualizar un catálogo, se sube el PDF nuevo con el mismo nombre a la misma carpeta de OneDrive y se elige **Reemplazar**: el link se mantiene. Nunca hay que borrar, renombrar ni mover el archivo.
- El agente manda el PDF como documento (WhatsApp muestra la portada como vista previa) y el link como respaldo.
- Los botones "Cotizar" abren WhatsApp con un mensaje que nombra la prenda y el catálogo. El número se completa en `datos/comun.yaml` → `contacto.whatsapp`.
