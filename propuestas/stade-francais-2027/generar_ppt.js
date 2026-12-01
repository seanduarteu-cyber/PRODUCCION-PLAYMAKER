// Presentación para el club (PowerPoint) con la propuesta comercial 2027 de Stade Français.
// Sin costos, márgenes ni supuestos internos: solo lo que ve el club.
//
// Uso:
//   python3 propuestas/stade-francais-2027/exportar_datos_ppt.py      (lee el Excel y escribe datos_ppt.json)
//   NODE_PATH=<carpeta con pptxgenjs, react-icons, react, react-dom y sharp>/node_modules \
//     node propuestas/stade-francais-2027/generar_ppt.js
// Crea Propuesta_Comercial_Stade_Francais_2027.pptx.

const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");

const DIR = __dirname;
const D = JSON.parse(fs.readFileSync(path.join(DIR, "datos_ppt.json"), "utf8"));
const SALIDA = path.join(DIR, "Propuesta_Comercial_Stade_Francais_2027.pptx");
const RECURSOS = path.join(DIR, "..", "_recursos");
const SKILL = process.env.PPTX_SKILL || "/root/.claude/skills/synced/bc307280-4611-44d6-aa94-f2bad7ad32ae_766667a6-21fa-41c9-a3ab-adb5c42c724e/pptx";

const THEME = {
  name: "Playmaker Stade Francais 2027",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "141E3C", lt1: "FFFFFF", dk2: "1B33A6", lt2: "F3F4F8",
    accent1: "B1A542", accent2: "1B33A6", accent3: "D0101F", accent4: "141E3C", accent5: "6E7280", accent6: "E4E7EF",
    hlink: "1B33A6", folHlink: "6E7280",
  },
};

const pesos = (n) => "$" + String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
const num = (n) => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
const pct = (p) => `${Math.round(p * 100)}%`;
const proporcion = (p) => `1 a ${(1 / p).toFixed(1).replace(".", ",").replace(",0", "")}`;

async function icono(Comp) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { size: 256, color: "#FFFFFF" }));
  const buf = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

async function main() {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.author = "Playmaker SpA";
  pres.company = "Playmaker SpA";
  pres.title = "Propuesta comercial 2027 Stade Français";
  const C = pres.SchemeColor;

  const ICON = {};
  for (const [k, comp] of Object.entries({
    canje: fa.FaHandshake, categorias: fa.FaUsers, tienda: fa.FaStore, royalty: fa.FaCoins, camiseta: fa.FaTshirt,
    insignia: fa.FaShieldAlt, franja: fa.FaGripLines, elastico: fa.FaCompressArrowsAlt, etiqueta: fa.FaTag,
    estrella: fa.FaStar, regla: fa.FaRulerHorizontal, calendario: fa.FaCalendarAlt, check: fa.FaCheck,
  })) ICON[k] = await icono(comp);

  const logoBlanco = path.join(RECURSOS, "playmaker_logo_horizontal_blanco.png");
  const logoNavy = path.join(RECURSOS, "playmaker_logo_horizontal_navy.png");
  const escudo = path.join(DIR, "logos", "stade_francais_escudo_blanco.png");
  const imgCamiseta = path.join(DIR, "img", "montaje_final", "02_camiseta_trazos_azul.jpg");
  const imgSeven = path.join(DIR, "img", "montaje_final", "18_seven.jpg");

  // ---------------------------------------------------------------- layouts
  pres.defineSlideMaster({
    title: "PORTADA",
    background: { color: C.text1 },
    objects: [
      { image: { path: logoBlanco, x: 0.8, y: 0.7, w: 2.3, h: 0.6 } },
      { placeholder: { options: { name: "kicker", type: "body", x: 0.8, y: 2.35, w: 7.6, h: 0.5, fontSize: 16, bold: true,
        color: C.accent1, charSpacing: 4, margin: 0 }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.9, w: 7.8, h: 1.3, fontSize: 54, bold: true,
        color: C.background1, margin: 0, valign: "top", align: "left" }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.35, w: 7.4, h: 1.0, fontSize: 20, italic: true,
        color: C.background2, margin: 0, valign: "top" }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "CONTENIDO",
    background: { color: C.background1 },
    margin: [0.5, 0.6, 0.6, 0.6],
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.85, fontSize: 34, bold: true,
        color: C.text1, margin: 0, valign: "middle", align: "left" }, text: "" } },
      { text: { text: "Propuesta comercial Stade Français 2027", options: { x: 0.6, y: 6.98, w: 6, h: 0.3, fontSize: 10,
        color: C.accent5, margin: 0, valign: "middle" } } },
      { image: { path: logoNavy, x: 10.75, y: 7.0, w: 1.0, h: 0.26 } },
    ],
    slideNumber: { x: 12.15, y: 6.98, w: 0.55, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
  });
  pres.defineSlideMaster({
    title: "CIERRE",
    background: { color: C.text1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 0.6, w: 11.7, h: 0.9, fontSize: 40, bold: true,
        color: C.background1, margin: 0, valign: "middle", align: "left" }, text: "" } },
      { image: { path: logoBlanco, x: 0.8, y: 6.55, w: 1.9, h: 0.5 } },
    ],
  });

  const contenido = (seccion, titulo) => {
    const s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: seccion });
    s.addText(titulo, { placeholder: "title" });
    return s;
  };
  const circulo = (s, x, y, d, ic, color = C.text1) => {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color }, line: { color, width: 0 }, objectName: "Circulo icono" });
    s.addImage({ data: ICON[ic], x: x + d * 0.24, y: y + d * 0.24, w: d * 0.52, h: d * 0.52, altText: ic });
  };
  const texto = (s, t, o) => s.addText(t, { isTextBox: true, margin: 0, fontSize: 15, color: C.text1, valign: "top", ...o });
  const tarjeta = (s, x, y, w, h, color = C.background2) =>
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color }, line: { color, width: 0 } });

  // ---------------------------------------------------------------- 1. portada
  pres.addSection({ title: "Portada" });
  const s1 = pres.addSlide({ masterName: "PORTADA", sectionTitle: "Portada" });
  s1.addText("PROPUESTA COMERCIAL 2027", { placeholder: "kicker" });
  s1.addText("Stade Français", { placeholder: "title" });
  s1.addText("Canje del primer equipo, compras de las categorías y tienda oficial", { placeholder: "body" });
  s1.addImage({ path: escudo, x: 9.3, y: 1.9, w: 3.0, h: 3.0 * 842 / 811, altText: "Escudo de Stade Français" });
  texto(s1, "Presentada por Playmaker SpA. Santiago, diciembre de 2026", { x: 0.8, y: 6.6, w: 7, h: 0.4, fontSize: 14,
    color: C.background2 });

  // ---------------------------------------------------------------- 2. cifras
  pres.addSection({ title: "El convenio" });
  const s2 = contenido("El convenio", "El convenio 2027 en cifras");
  texto(s2, "Valores con IVA. El canje se valoriza a precio público.", { x: 0.6, y: 1.25, w: 12, h: 0.4, fontSize: 16,
    color: C.accent5 });
  const tt = D.tienda_total;
  const cifras = [
    ["canje", "Canje del primer equipo masculino", pesos(D.canje.primer_equipo), "Indumentaria de jugadores y cuerpo técnico, a precio público"],
    ["categorias", "Compras de las categorías", pesos(D.convenio.compras), `${num(D.grupos.reduce((a, g) => a + g.unidades, 0))} prendas a precio categorías`],
    ["tienda", "Venta de la tienda oficial", pesos(tt.venta), `${num(tt.unidades)} prendas a socios e hinchas, a precio público`],
    ["royalty", "Royalty para el club", pesos(tt.royalty_dinero), `en dinero, o ${pesos(tt.royalty_compras)} en compras`],
  ];
  const wC = (12.13 - 3 * 0.3) / 4;
  cifras.forEach(([ic, et, val, cap], i) => {
    const x = 0.6 + i * (wC + 0.3);
    tarjeta(s2, x, 1.95, wC, 3.95);
    circulo(s2, x + 0.35, 2.25, 0.85, ic);
    texto(s2, et, { x: x + 0.35, y: 3.3, w: wC - 0.6, h: 0.75, fontSize: 16, bold: true });
    texto(s2, val, { x: x + 0.35, y: 4.1, w: wC - 0.5, h: 0.65, fontSize: 28, bold: true, fontFace: THEME.headFontFace,
      color: C.text2 });
    texto(s2, cap, { x: x + 0.35, y: 4.85, w: wC - 0.6, h: 0.9, fontSize: 13, color: C.accent5 });
  });
  texto(s2, "El canje del primer equipo se gana con las compras de las categorías. La tienda oficial genera un royalty para el club.",
    { x: 0.6, y: 6.2, w: 12.1, h: 0.45, fontSize: 16 });

  // ---------------------------------------------------------------- 3. cómo funciona
  const s3 = contenido("El convenio", "Cómo funciona el convenio");
  const pilares = [
    ["canje", "Canje del primer equipo", "El primer equipo masculino recibe su indumentaria en canje, valorizada a precio público. El canje se gana con las compras de las categorías."],
    ["categorias", "Compras de las categorías", "Galos +45, galas, menores y adultos compran a precio categorías, con una compra única por categoría."],
    ["tienda", "Tienda oficial", "Socios e hinchas compran a precio público en la preventa web. No cuenta para el canje: genera un royalty para el club."],
  ];
  const wP = (12.13 - 2 * 0.5) / 3;
  pilares.forEach(([ic, t, d], i) => {
    const x = 0.6 + i * (wP + 0.5);
    circulo(s3, x, 1.7, 1.0, ic);
    texto(s3, `${i + 1}. ${t}`, { x, y: 2.9, w: wP, h: 0.85, fontSize: 21, bold: true, fontFace: THEME.headFontFace,
      valign: "bottom" });
    texto(s3, d, { x, y: 3.9, w: wP, h: 1.5, fontSize: 16, color: C.text1 });
  });
  tarjeta(s3, 0.6, 5.55, 12.13, 1.05);
  circulo(s3, 0.85, 5.7, 0.75, "estrella", C.accent1);
  texto(s3, [
    { text: "Meta del convenio: ", options: { bold: true } },
    { text: "por cada $1 de canje del primer equipo, $4 de compras de las categorías. El porcentaje de canje sube con el volumen de compras." },
  ], { x: 1.85, y: 5.7, w: 10.6, h: 0.75, fontSize: 16, valign: "middle" });

  // ---------------------------------------------------------------- 4 y 5. precios
  pres.addSection({ title: "Precios y productos" });
  const tablaPrecios = (s, lineas) => {
    const cab = ["PRODUCTO", "PRECIO PÚBLICO", "PRECIO PRIMER EQUIPO", "PRECIO CATEGORÍAS"].map((t, k) => ({
      text: t, options: { bold: true, color: C.background1, fill: { color: C.text1 }, fontSize: 12, align: k ? "center" : "left", valign: "middle" },
    }));
    const filas = [cab];
    lineas.forEach((l) => {
      filas.push([{ text: l.toUpperCase(), options: { colspan: 4, bold: true, fontSize: 12, color: C.text2, fill: { color: C.accent6 } } }]);
      D.productos.filter((p) => p.linea.toLowerCase() === l.toLowerCase()).forEach((p) => {
        const o = p.destacado ? { bold: true, fill: { color: C.accent1 }, color: C.text1 } : { color: C.text1 };
        filas.push([
          { text: p.destacado ? `${p.nombre}  (destacada)` : p.nombre, options: { ...o } },
          { text: pesos(p.publico), options: { ...o, align: "center" } },
          { text: pesos(p.primer_equipo), options: { ...o, align: "center" } },
          { text: pesos(p.categorias), options: { ...o, align: "center" } },
        ]);
      });
    });
    s.addTable(filas, { x: 0.6, y: 1.45, w: 8.3, colW: [4.1, 1.4, 1.4, 1.4], fontSize: 13, rowH: 0.34, valign: "middle",
      border: { type: "solid", pt: 0.5, color: "E4E7EF" }, margin: [0.03, 0.1, 0.03, 0.1] });
  };
  const s4 = contenido("Precios y productos", "Tres precios por producto");
  tablaPrecios(s4, ["Juego", "Entrenamiento"]);
  [["etiqueta", "Precio público", "Socios e hinchas, en la preventa de la tienda oficial."],
   ["canje", "Precio primer equipo", "Precio de entrada para los jugadores del primer equipo, en compras fuera del canje."],
   ["categorias", "Precio categorías", "Compra única de cada categoría: galos, galas, menores y adultos."]].forEach(([ic, t, d], i) => {
    const y = 1.45 + i * 1.65;
    circulo(s4, 9.3, y, 0.7, ic);
    texto(s4, t, { x: 10.2, y, w: 2.55, h: 0.4, fontSize: 17, bold: true });
    texto(s4, d, { x: 10.2, y: y + 0.42, w: 2.55, h: 1.1, fontSize: 14, color: C.accent5 });
  });
  const s5 = contenido("Precios y productos", "Presentación, abrigo y línea para socios");
  tablaPrecios(s5, ["Presentación y abrigo", "Socios e hinchas"]);
  [["etiqueta", "Valores con IVA", "Los tres precios incluyen IVA y terminan en 900."],
   ["regla", "Tallas de 4 a 4XL", "Curva completa en toda la línea, con moldes según la prenda."],
   ["camiseta", "Diseños 2027", "Según la propuesta gráfica presentada al club."]].forEach(([ic, t, d], i) => {
    const y = 1.45 + i * 1.65;
    circulo(s5, 9.3, y, 0.7, ic);
    texto(s5, t, { x: 10.2, y, w: 2.55, h: 0.4, fontSize: 17, bold: true });
    texto(s5, d, { x: 10.2, y: y + 0.42, w: 2.55, h: 1.1, fontSize: 14, color: C.accent5 });
  });

  // ---------------------------------------------------------------- 6. producto destacado
  const s6 = contenido("Precios y productos", "Producto destacado: la camiseta primer equipo");
  s6.addImage({ path: imgCamiseta, x: 0.6, y: 1.45, w: 6.6, h: 4.4, altText: "Camiseta de juego primer equipo local" });
  texto(s6, "Local y visita, en tallas de 4 a 4XL", { x: 0.6, y: 5.95, w: 6.6, h: 0.4, fontSize: 13, color: C.accent5 });
  texto(s6, "El mismo estándar que usan los jugadores del primer equipo, para que todo el club pueda tenerla.",
    { x: 7.6, y: 1.45, w: 5.1, h: 0.9, fontSize: 16 });
  [["insignia", "Insignia estampada texturizada"], ["franja", "Franja antideslizante en la basta"],
   ["elastico", "Elástico antideslizante"]].forEach(([ic, t], i) => {
    const y = 2.5 + i * 0.75;
    circulo(s6, 7.6, y, 0.55, ic);
    texto(s6, t, { x: 8.35, y, w: 4.3, h: 0.55, fontSize: 16, bold: true, valign: "middle" });
  });
  const pe = D.productos.find((p) => p.destacado), cat = D.productos.find((p) => /categor/i.test(p.nombre));
  [[`Camiseta primer equipo`, pe.publico, C.text1, C.background1], [`Camiseta de categorías`, cat.publico, C.background2, C.text1]]
    .forEach(([t, v, bg, fg], i) => {
      const x = 7.6 + i * 2.6;
      tarjeta(s6, x, 4.95, 2.45, 1.35, bg);
      texto(s6, t, { x: x + 0.2, y: 5.08, w: 2.1, h: 0.4, fontSize: 13, bold: true, color: fg });
      texto(s6, pesos(v), { x: x + 0.2, y: 5.45, w: 2.1, h: 0.5, fontSize: 24, bold: true, fontFace: THEME.headFontFace, color: fg });
      texto(s6, "precio público", { x: x + 0.2, y: 5.92, w: 2.1, h: 0.3, fontSize: 11, color: i ? C.accent5 : C.accent6 });
    });

  // ---------------------------------------------------------------- 7. canje primer equipo
  pres.addSection({ title: "Canje" });
  const s7 = contenido("Canje", "Canje del primer equipo masculino");
  const filas7 = [["PRODUCTO", "PERSONAS", "UNIDADES", "ENTREGA", "VALOR A PRECIO PÚBLICO"].map((t, k) => ({
    text: t, options: { bold: true, color: C.background1, fill: { color: C.text1 }, fontSize: 12, align: k ? "center" : "left" } }))];
  let sem1 = 0, sem2 = 0;
  D.primer_equipo.secciones.forEach((sec) => {
    filas7.push([{ text: `${sec.seccion.toUpperCase()} (${sec.personas})`, options: { colspan: 5, bold: true, fontSize: 12, color: C.text2, fill: { color: C.accent6 } } }]);
    sec.filas.filter((f) => f.unidades > 0).forEach((f) => {
      if (/1/.test(f.semestre)) sem1 += f.valor; else sem2 += f.valor;
      filas7.push([f.producto, { text: num(sec.personas), options: { align: "center" } }, { text: num(f.unidades), options: { align: "center" } },
        { text: f.semestre.toLowerCase(), options: { align: "center" } }, { text: pesos(f.valor), options: { align: "center" } }]);
    });
  });
  filas7.push([{ text: "TOTAL CANJE", options: { bold: true, color: C.background1, fill: { color: C.text1 } } },
    { text: "", options: { fill: { color: C.text1 } } },
    { text: num(D.primer_equipo.unidades), options: { bold: true, color: C.background1, fill: { color: C.text1 }, align: "center" } },
    { text: "", options: { fill: { color: C.text1 } } },
    { text: pesos(D.primer_equipo.valor), options: { bold: true, color: C.background1, fill: { color: C.text1 }, align: "center" } }]);
  s7.addTable(filas7, { x: 0.6, y: 1.45, w: 8.5, colW: [3.5, 1.1, 1.1, 1.3, 1.5], fontSize: 13, rowH: 0.36, valign: "middle",
    color: C.text1, border: { type: "solid", pt: 0.5, color: "E4E7EF" }, margin: [0.03, 0.1, 0.03, 0.1] });
  tarjeta(s7, 9.5, 1.45, 3.23, 4.9);
  circulo(s7, 9.8, 1.75, 0.8, "canje");
  texto(s7, "Canje total", { x: 9.8, y: 2.75, w: 2.7, h: 0.4, fontSize: 16, bold: true });
  texto(s7, pesos(D.primer_equipo.valor), { x: 9.8, y: 3.15, w: 2.8, h: 0.6, fontSize: 28, bold: true, fontFace: THEME.headFontFace, color: C.text2 });
  texto(s7, `1° semestre: ${pesos(sem1)}\n2° semestre: ${pesos(sem2)}`, { x: 9.8, y: 3.85, w: 2.75, h: 0.7, fontSize: 14, color: C.accent5 });
  texto(s7, "Se gana con las compras de las categorías: por cada $1 de canje, $4 de compras.", { x: 9.8, y: 4.75, w: 2.75, h: 1.3, fontSize: 14 });

  // ---------------------------------------------------------------- 8. canje por volumen
  const cj = D.canje;
  const s8 = contenido("Canje", "Canje por volumen de compras");
  texto(s8, "El porcentaje de canje sube con las compras de las categorías (con IVA). Las ventas de la tienda oficial no cuentan.",
    { x: 0.6, y: 1.25, w: 12.1, h: 0.4, fontSize: 16, color: C.accent5 });
  const X0 = 0.6, W = 8.0, MAXV = 32000000, xv = (v) => X0 + W * Math.min(v, MAXV) / MAXV;
  const fondoTramo = [C.background2, C.accent6, C.accent1];
  D.tramos.forEach((t, i) => {
    const desde = t.desde, hasta = i < D.tramos.length - 1 ? D.tramos[i + 1].desde : MAXV;
    s8.addShape(pres.shapes.RECTANGLE, { x: xv(desde), y: 2.75, w: xv(hasta) - xv(desde), h: 0.9, fill: { color: fondoTramo[i] },
      line: { color: C.background1, width: 1.5 }, objectName: `Tramo ${i + 1}` });
    texto(s8, `${t.tramo}: ${pct(t.pct)}`, { x: xv(desde) + 0.1, y: 2.2, w: xv(hasta) - xv(desde) - 0.1, h: 0.45, fontSize: 15, bold: true });
    texto(s8, `desde ${pesos(desde)}`,
      { x: xv(desde) + 0.1, y: 3.72, w: xv(hasta) - xv(desde) - 0.1, h: 0.35, fontSize: 12, color: C.accent5 });
  });
  s8.addShape(pres.shapes.RECTANGLE, { x: X0, y: 3.05, w: xv(cj.compras) - X0, h: 0.3, fill: { color: C.text1 },
    line: { color: C.text1, width: 0 }, objectName: "Compras actuales" });
  texto(s8, [{ text: "Compras de las categorías hoy: ", options: { bold: true } }, { text: pesos(cj.compras) }],
    { x: X0, y: 4.3, w: 8, h: 0.4, fontSize: 16 });
  const tabla8 = [["TRAMO", "COMPRAS DESDE", "% DE CANJE", "PROPORCIÓN"].map((t) => ({ text: t, options: { bold: true,
    color: C.background1, fill: { color: C.text1 }, fontSize: 12, align: "center" } }))];
  D.tramos.forEach((t, i) => {
    const o = i + 1 === cj.tramo ? { bold: true, fill: { color: C.accent6 } } : {};
    tabla8.push([t.tramo, pesos(t.desde), pct(t.pct), proporcion(t.pct)].map((x) => ({ text: x, options: { ...o, align: "center" } })));
  });
  s8.addTable(tabla8, { x: X0, y: 4.9, w: 8.0, colW: [1.6, 2.4, 2.0, 2.0], fontSize: 14, rowH: 0.38, valign: "middle",
    color: C.text1, border: { type: "solid", pt: 0.5, color: "E4E7EF" } });
  tarjeta(s8, 9.1, 1.85, 3.63, 4.9);
  [["Canje ganado hoy", `${pesos(cj.ganado)}`, `tramo ${cj.tramo}, ${pct(cj.pct)} de las compras`],
   ["Canje del primer equipo", pesos(cj.primer_equipo), "a precio público"],
   ["Compras para cubrirlo", pesos(cj.necesarias), `faltan ${pesos(cj.faltan)}`]].forEach(([t, v, c], i) => {
    const y = 2.1 + i * 1.5;
    texto(s8, t, { x: 9.4, y, w: 3.1, h: 0.35, fontSize: 15, bold: true });
    texto(s8, v, { x: 9.4, y: y + 0.37, w: 3.1, h: 0.55, fontSize: 26, bold: true, fontFace: THEME.headFontFace, color: i === 2 ? C.accent3 : C.text2 });
    texto(s8, c, { x: 9.4, y: y + 0.92, w: 3.1, h: 0.35, fontSize: 13, color: C.accent5 });
  });

  // ---------------------------------------------------------------- 9. seven
  const s9 = contenido("Canje", "Canje futuro: el seven del primer equipo");
  s9.addImage({ path: imgSeven, x: 0.6, y: 1.45, w: 6.6, h: 4.4, altText: "Camiseta de seven sin mangas" });
  const sv = D.seven.secciones[0];
  const svFilas = sv.filas.filter((f) => f.unidades > 0);
  texto(s9, "Indumentaria de seven para el primer equipo, como canje adicional.", { x: 7.6, y: 1.45, w: 5.1, h: 0.8, fontSize: 16 });
  tarjeta(s9, 7.6, 2.35, 5.13, 1.7);
  circulo(s9, 7.85, 2.6, 0.7, "camiseta");
  const plural = (u, p) => (u === 1 ? p : p.replace(/^(\S+)/, (w) => (/s$/i.test(w) ? w : w + "s"))).toLowerCase();
  texto(s9, svFilas.map((f) => `${num(f.unidades)} ${plural(f.unidades, f.producto)}`).join("\n"),
    { x: 8.75, y: 2.6, w: 3.8, h: 0.7, fontSize: 16, bold: true });
  texto(s9, `Valor: ${pesos(D.seven.valor)} a precio público`, { x: 8.75, y: 3.35, w: 3.8, h: 0.4, fontSize: 14, color: C.accent5 });
  [["calendario", "Se entrega en la medida en que el saldo del canje por volumen lo cubre."],
   ["check", `Con compras de las categorías por ${pesos(cj.necesarias_total)}, el canje cubre el primer equipo y el seven.`]]
    .forEach(([ic, t], i) => {
      const y = 4.35 + i * 0.95;
      circulo(s9, 7.6, y, 0.55, ic);
      texto(s9, t, { x: 8.35, y: y - 0.05, w: 4.35, h: 0.8, fontSize: 15 });
    });

  // ---------------------------------------------------------------- 10. compras de las categorías
  pres.addSection({ title: "Compras y tienda" });
  const s10 = contenido("Compras y tienda", "Compras de las categorías");
  s10.addChart(pres.charts.BAR, [{ name: "Compras", labels: D.grupos.map((g) => g.grupo), values: D.grupos.map((g) => g.compras) }], {
    x: 0.6, y: 1.45, w: 6.4, h: 4.9, barDir: "bar", chartColors: [C.text2], showValue: true, dataLabelPosition: "outEnd",
    dataLabelFormatCode: '"$"#,##0', dataLabelFontSize: 13, dataLabelColor: "141E3C", dataLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 14, catAxisLabelColor: "141E3C", catAxisLabelFontFace: "+mn-lt", catAxisOrientation: "maxMin",
    valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false,
    showTitle: true, title: "Compras por grupo (con IVA)", titleFontSize: 14, titleColor: "141E3C", titleFontFace: "+mn-lt",
    valAxisMaxVal: Math.max(...D.grupos.map((g) => g.compras)) * 1.3, barGapWidthPct: 60,
  });
  const tabla10 = [["GRUPO", "JUGADORES", "PRENDAS", "COMPRAS"].map((t, k) => ({ text: t, options: { bold: true,
    color: C.background1, fill: { color: C.text1 }, fontSize: 12, align: k ? "center" : "left" } }))];
  D.grupos.forEach((g) => tabla10.push([g.grupo, { text: num(g.jugadores), options: { align: "center" } },
    { text: num(g.unidades), options: { align: "center" } }, { text: pesos(g.compras), options: { align: "center" } }]));
  tabla10.push([{ text: "TOTAL", options: { bold: true, fill: { color: C.accent6 } } },
    ...[num(D.grupos.reduce((a, g) => a + g.jugadores, 0)), num(D.grupos.reduce((a, g) => a + g.unidades, 0)), pesos(D.convenio.compras)]
      .map((x) => ({ text: x, options: { bold: true, fill: { color: C.accent6 }, align: "center" } }))]);
  s10.addTable(tabla10, { x: 7.4, y: 1.55, w: 5.33, colW: [1.6, 1.2, 1.05, 1.48], fontSize: 14, rowH: 0.42, valign: "middle",
    color: C.text1, border: { type: "solid", pt: 0.5, color: "E4E7EF" } });
  tarjeta(s10, 7.4, 4.45, 5.33, 1.35);
  circulo(s10, 7.65, 4.75, 0.6, "camiseta");
  texto(s10, "Cada jugador: camiseta de juego de categorías, short y medias. Galos +45 con su camiseta edición especial.",
    { x: 8.45, y: 4.6, w: 4.1, h: 1.1, fontSize: 14, valign: "middle" });

  // ---------------------------------------------------------------- 11. jugadores por categoría
  const s11 = contenido("Compras y tienda", "Jugadores y compras por categoría");
  const cats = D.grupos.flatMap((g) => g.categorias.filter((c) => c.jugadores > 0).map((c) => ({ ...c, grupo: g.grupo })));
  const mitad = Math.ceil(cats.length / 2);
  [cats.slice(0, mitad), cats.slice(mitad)].forEach((parte, j) => {
    const t = [["CATEGORÍA", "JUGADORES", "COMPRAS"].map((x, k) => ({ text: x, options: { bold: true, color: C.background1,
      fill: { color: C.text1 }, fontSize: 12, align: k ? "center" : "left" } }))];
    parte.forEach((c) => t.push([c.categoria, { text: num(c.jugadores), options: { align: "center" } },
      { text: pesos(c.compras), options: { align: "center" } }]));
    s11.addTable(t, { x: 0.6 + j * 6.25, y: 1.45, w: 5.85, colW: [2.65, 1.4, 1.8], fontSize: 13, rowH: 0.42, valign: "middle",
      color: C.text1, border: { type: "solid", pt: 0.5, color: "E4E7EF" } });
  });

  // ---------------------------------------------------------------- 12. tienda oficial
  const s12 = contenido("Compras y tienda", "Tienda oficial: venta a socios e hinchas");
  texto(s12, "Preventa web a precio público. No cuenta para el canje: genera un royalty para el club.",
    { x: 0.6, y: 1.25, w: 12.1, h: 0.4, fontSize: 16, color: C.accent5 });
  const porProd = D.tienda.length ? Math.round(tt.unidades / D.tienda.length) : 0;
  [["tienda", "Prendas proyectadas", num(tt.unidades), `${porProd} unidades de cada producto`],
   ["etiqueta", "Venta a precio público", pesos(tt.venta), "con IVA"],
   ["royalty", "Venta neta", pesos(tt.venta_neta), "sin IVA, base del royalty"]].forEach(([ic, t, v, c], i) => {
    const y = 1.95 + i * 1.55;
    circulo(s12, 0.6, y, 0.75, ic);
    texto(s12, t, { x: 1.55, y, w: 4.4, h: 0.35, fontSize: 15, bold: true });
    texto(s12, v, { x: 1.55, y: y + 0.35, w: 4.4, h: 0.55, fontSize: 26, bold: true, fontFace: THEME.headFontFace, color: C.text2 });
    texto(s12, c, { x: 1.55, y: y + 0.9, w: 4.4, h: 0.35, fontSize: 13, color: C.accent5 });
  });
  [["En dinero", tt.royalty_dinero, `${pct(tt.royalty_pct)} de la venta neta`, C.background2, C.text1, C.text2],
   ["En compras", tt.royalty_compras, `con un ${pct(tt.bono_pct)} adicional`, C.text1, C.background1, C.accent1]]
    .forEach(([t, v, c, bg, fg, fv], i) => {
      const x = 6.4 + i * 3.25;
      tarjeta(s12, x, 1.95, 3.0, 2.9, bg);
      texto(s12, "ROYALTY PARA EL CLUB", { x: x + 0.3, y: 2.2, w: 2.5, h: 0.3, fontSize: 11, bold: true, color: fv, charSpacing: 2 });
      texto(s12, t, { x: x + 0.3, y: 2.55, w: 2.5, h: 0.45, fontSize: 20, bold: true, color: fg });
      texto(s12, pesos(v), { x: x + 0.3, y: 3.15, w: 2.6, h: 0.65, fontSize: 30, bold: true, fontFace: THEME.headFontFace, color: fv });
      texto(s12, c, { x: x + 0.3, y: 3.95, w: 2.5, h: 0.6, fontSize: 14, color: fg });
    });
  tarjeta(s12, 6.4, 5.1, 6.25, 1.25);
  circulo(s12, 6.65, 5.35, 0.7, "calendario", C.accent1);
  texto(s12, "El royalty es válido solo para la temporada 2027. El club elige recibirlo en dinero, o en compras con el adicional.",
    { x: 7.6, y: 5.25, w: 4.9, h: 0.95, fontSize: 15, valign: "middle" });

  // ---------------------------------------------------------------- 13. próximos pasos
  pres.addSection({ title: "Próximos pasos" });
  const s13 = pres.addSlide({ masterName: "CIERRE", sectionTitle: "Próximos pasos" });
  s13.addText("Próximos pasos", { placeholder: "title" });
  [["Confirmar jugadores y tallas", "Cantidad de jugadores de cada categoría y su curva de tallas."],
   ["Validar el canje y los tramos", "Canje del primer equipo, tramos de compra y canje futuro del seven."],
   ["Aprobar los diseños 2027", "Diseños finales de la línea de juego, entrenamiento y presentación."],
   ["Abrir la preventa", "Lanzamiento de la tienda oficial con la camiseta primer equipo."]].forEach(([t, d], i) => {
    const x = 0.8 + (i % 2) * 5.95, y = 2.0 + Math.floor(i / 2) * 2.2;
    s13.addShape(pres.shapes.OVAL, { x, y, w: 0.8, h: 0.8, fill: { color: C.accent1 }, line: { color: C.accent1, width: 0 } });
    texto(s13, String(i + 1), { x, y, w: 0.8, h: 0.8, fontSize: 24, bold: true, align: "center", valign: "middle",
      color: C.text1, fontFace: THEME.headFontFace });
    texto(s13, t, { x: x + 1.05, y: y - 0.02, w: 4.6, h: 0.45, fontSize: 20, bold: true, color: C.background1 });
    texto(s13, d, { x: x + 1.05, y: y + 0.5, w: 4.6, h: 0.9, fontSize: 16, color: C.background2 });
  });
  s13.addImage({ path: escudo, x: 11.3, y: 6.15, w: 1.0, h: 1.0 * 842 / 811, altText: "Escudo de Stade Français" });

  await pres.writeFile({ fileName: SALIDA });
  const { applyTheme } = require(path.join(SKILL, "scripts", "apply_theme.js"));
  await applyTheme(SALIDA, THEME);
  console.log("OK", path.basename(SALIDA));
}

main().catch((e) => { console.error(e); process.exit(1); });
