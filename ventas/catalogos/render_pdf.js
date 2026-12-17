// Convierte el HTML del catálogo en PDF con Chromium (lo llama construir.py).
// Uso: node render_pdf.js entrada.html salida.pdf  → imprime en la última línea un JSON con problemas de diagramación.
const { chromium } = require('playwright');

(async () => {
  const [entrada, salida] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.emulateMedia({ media: 'print' });
  await page.goto('file://' + entrada, { waitUntil: 'load' });
  const problemas = await page.evaluate(async () => {
    await document.fonts.ready;
    // títulos con data-fit="N": se achican hasta caber en N líneas sin desbordar el ancho
    for (const el of document.querySelectorAll('[data-fit]')) {
      const lineas = +el.dataset.fit;
      let s = parseFloat(getComputedStyle(el).fontSize);
      const lh = parseFloat(getComputedStyle(el).lineHeight) / s;
      const cabe = () => el.scrollWidth <= el.clientWidth + 1 && el.getBoundingClientRect().height <= lineas * s * lh + 6;
      while (!cabe() && s > 40) { s -= 2; el.style.fontSize = s + 'px'; }
    }
    const out = [];
    document.querySelectorAll('.page').forEach((pg, i) => {
      const n = 'P' + String(i + 1).padStart(2, '0');
      const pgr = pg.getBoundingClientRect();
      // contenido que pisa el pie (o el borde inferior de la página)
      const pie = pg.querySelector(':scope > .pie:not(.sobre)');
      const limite = pie ? pie.getBoundingClientRect().top : pgr.bottom;
      let max = 0;
      pg.querySelectorAll(':scope > *:not(.pie):not(.marca-agua):not(.ondas):not(.pestana):not(.sello) *').forEach(e => {
        if (e.closest('.iso-gigante')) return;
        const r = e.getBoundingClientRect();
        if (r.height > 0) max = Math.max(max, r.bottom);
      });
      if (max > limite + 1) out.push(`${n}: el contenido se sale ${Math.round(max - limite)}px por abajo`);
      // portadilla: la lista no debe salirse del bloque de color
      const col = pg.querySelector('.color');
      if (col) {
        const fin = Math.max(...[...col.querySelectorAll('.lista a, .etiqueta')].map(e => e.getBoundingClientRect().bottom));
        if (fin > col.getBoundingClientRect().bottom + 1) out.push(`${n}: la lista se sale del bloque de color`);
      }
      // espacios de foto demasiado bajos
      pg.querySelectorAll('.foto').forEach(f => {
        const h = f.getBoundingClientRect().height;
        if (h < 110) out.push(`${n}: un espacio de foto quedó de ${Math.round(h)}px de alto`);
      });
      // textos que se salen por el ancho
      pg.querySelectorAll('.barra .nom, .lista a, .insignias, .canal, .cta .t, .cab h2, .dos, .perso').forEach(c => {
        if (c.scrollWidth > c.clientWidth + 1) out.push(`${n}: una fila se sale por el ancho (${c.className})`);
      });
      pg.querySelectorAll('*').forEach(e => {
        const r = e.getBoundingClientRect();
        if (r.width > 0 && r.right > pgr.right + 1 && !e.closest('.marca-agua, .iso-gigante, .ondas'))
          out.push(`${n}: un elemento se sale por la derecha (${e.className.baseVal ?? e.className})`);
      });
    });
    return [...new Set(out)];
  });
  await page.pdf({ path: salida, width: '1080px', height: '1920px', printBackground: true, preferCSSPageSize: true });
  await browser.close();
  console.log(JSON.stringify(problemas));
})().catch(e => { console.error(e); process.exit(1); });
