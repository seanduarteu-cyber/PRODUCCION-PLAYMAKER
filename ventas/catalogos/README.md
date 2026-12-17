# Catálogos Playmaker

Catálogos de venta en PDF: 6 por disciplina (fútbol, básquetbol, vóleibol, hockey, rugby y multideporte) y uno general.
Formato vertical 9:16 (una página = una pantalla de celular), con índice y botones clicables. No llevan precios ni plazos.

| Archivo | Estado |
|---|---|
| `salida/Playmaker_Catalogo_Futbol.pdf` | Borrador para revisar (fotos y datos marcados como POR CONFIRMAR) |
| `salida/Pendientes_Futbol.md` | Lista de todo lo que falta, con su página |

## Estilo

Estilo de catálogo comercial de equipamiento deportivo, con los colores, letras y logo de Playmaker:
- **Portada** negra con ondas suaves, el nombre de la disciplina en grande (cursiva y negrita) y el slogan.
- **Índice** en barras de color (naranjo y negro alternados), con número de página, nombre y miniatura. Cada barra lleva a su sección.
- **Portadillas de sección** (disciplina en naranjo; "Presentación y salida" en negro): isotipo gigante de fondo, el título en una caja blanca, la lista de prendas con su página y una foto de acción abajo.
- **Páginas de producto** blancas: filete grueso sobre el título ("FÚTBOL / COMPETENCIA"), una foto grande y otra de detalle, el nombre y el N° sobre la foto, viñetas cortas, insignias de líneas y telas, el sello "Se pide por separado" y la pestaña de la sección en el borde derecho.
- **Títulos** en mayúscula, cursiva y negrita. **Textos** en Poppins.
- **Botón de cotizar:** una barra negra con una flecha en un cuadro naranjo.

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
- **Logos:** van en `assets/marca/` como `imagotipo_blanco.svg`, `imagotipo_negro.svg`, `isotipo_blanco.svg` e `isotipo_negro.svg`. Mientras no estén, el encabezado muestra el nombre en texto.
- **Gothic CG Nº1:** se copia a `assets/fuentes/` con un nombre que empiece con "gothic". Mientras no esté, los títulos usan Barlow Condensed (libre, con cursivas reales) como reemplazo. Antes de usarla hay que confirmar que su licencia permite incrustarla en un PDF.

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
