// Imprime contrato.html en A4 con número de página: Contrato_Stade_Francais_Playmaker_2027.pdf
// Uso: node propuestas/stade-francais-2027/contrato/imprimir_pdf.js
const path = require("path");
const { chromium } = require("playwright");

(async () => {
  const dir = __dirname;
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto("file://" + path.join(dir, "contrato.html"), { waitUntil: "load" });
  await page.waitForTimeout(500);
  await page.pdf({
    path: path.join(dir, "Contrato_Stade_Francais_Playmaker_2027.pdf"),
    format: "A4",
    printBackground: true,
    margin: { top: "18mm", bottom: "20mm", left: "20mm", right: "20mm" },
    displayHeaderFooter: true,
    headerTemplate: "<span></span>",
    footerTemplate:
      '<div style="width:100%;font-family:Helvetica,Arial,sans-serif;font-size:7px;color:#6E7280;padding:0 20mm;' +
      'display:flex;justify-content:space-between;letter-spacing:1px">' +
      "<span>CONTRATO PLAYMAKER Y STADE FRANÇAIS, TEMPORADA 2027</span>" +
      '<span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span></div>',
  });
  await browser.close();
  console.log("OK Contrato_Stade_Francais_Playmaker_2027.pdf");
})();
