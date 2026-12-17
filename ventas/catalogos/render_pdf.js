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
      const b = pg.querySelector('.body');
      if (b) {
        const fondo = b.getBoundingClientRect().bottom;
        const max = Math.max(...[...b.querySelectorAll('*')].map(e => e.getBoundingClientRect().bottom));
        if (max > fondo + 1) out.push(`${n}: el contenido se sale ${Math.round(max - fondo)}px por abajo`);
      }
      pg.querySelectorAll('.flex').forEach(f => {
        const h = f.getBoundingClientRect().height;
        if (h < 260) out.push(`${n}: un espacio de foto quedó de ${Math.round(h)}px de alto`);
      });
      pg.querySelectorAll('.chips, .incluye, .fila-btn, .canal').forEach(c => {
        if (c.scrollWidth > c.clientWidth + 1) out.push(`${n}: una fila se sale por el ancho`);
      });
    });
    return out;
  });
  await page.pdf({ path: salida, width: '1080px', height: '1920px', printBackground: true, preferCSSPageSize: true });
  await browser.close();
  console.log(JSON.stringify(problemas));
})().catch(e => { console.error(e); process.exit(1); });
