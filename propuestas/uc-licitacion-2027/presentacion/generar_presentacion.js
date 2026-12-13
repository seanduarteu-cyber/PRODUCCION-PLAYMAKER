// Presentación de la propuesta para la Dirección de Deportes UC, licitación de indumentaria 2027-2029.
//
// Hilo: quiénes somos, la propuesta en una lámina, una guía de revisión y una lámina por criterio de las
// bases (calidad, precio de la canasta, diseño, plazo, stock y reposición, incentivos), cada una con la oferta
// y dónde se respalda en la propuesta, para que la comisión la revise con su propia pauta; luego las dos
// opciones de descuento, las condiciones comerciales, la lista de precios por prenda y la valorización del
// pedido 2027 completo, por prenda y por disciplina. Sin pesos ni puntajes, y sin costos ni márgenes.
// Mismo formato que las presentaciones de Stade Français y FEVOCHI, con los colores UC.
//
// Uso:
//   python3 propuestas/uc-licitacion-2027/presentacion/exportar_datos.py   (lee el Excel recalculado)
//   NODE_PATH=<carpeta con pptxgenjs, react-icons, react, react-dom y sharp>/node_modules \
//     node propuestas/uc-licitacion-2027/presentacion/generar_presentacion.js
// Crea propuestas/uc-licitacion-2027/Presentacion_Propuesta_UC_2027-2029.pptx.

const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa6");

const DIR = __dirname;
const D = JSON.parse(fs.readFileSync(path.join(DIR, "datos_presentacion.json"), "utf8"));
const SALIDA = path.join(DIR, "..", "Presentacion_Propuesta_UC_2027-2029.pptx");
const RECURSOS = path.join(DIR, "..", "..", "_recursos");
const RENDERS = path.join(DIR, "..", "..", "uc-2027", "img");
const SKILL = process.env.PPTX_SKILL || "/root/.claude/skills/synced/bc307280-4611-44d6-aa94-f2bad7ad32ae_766667a6-21fa-41c9-a3ab-adb5c42c724e/pptx";
const { applyTheme } = require(path.join(SKILL, "scripts", "apply_theme.js"));

// Colores UC de la propuesta gráfica 2027: azul, dorado y azul noche.
const HEX = {
  texto: "141E3C", blanco: "FFFFFF", noche: "0E1A3D", claro: "EEF1F7",
  azul: "0B3D9E", dorado: "F2C31B", gris: "5A6080", celeste: "B7C6F0", linea: "D5DAE8", profundo: "081230",
};
const THEME = {
  name: "UC Playmaker 2027-2029",
  headFontFace: "Arial",
  bodyFontFace: "Calibri",
  colors: {
    dk1: HEX.texto, lt1: HEX.blanco, dk2: HEX.noche, lt2: HEX.claro,
    accent1: HEX.azul, accent2: HEX.dorado, accent3: HEX.gris, accent4: HEX.celeste, accent5: HEX.dorado, accent6: HEX.profundo,
    hlink: HEX.azul, folHlink: HEX.gris,
  },
};

const miles = (n) => Math.round(n).toLocaleString("de-DE");
const pesos = (n) => "$" + miles(n);
const pct = (p) => (Math.round(p * 1000) / 10).toString().replace(".", ",") + "%";
const rango = ([a, b]) => (a === b ? pesos(a) : pesos(a) + " a " + pesos(b));

// Controles: las cifras de la presentación cuadran con la canasta del Excel.
const sumaLotes = D.lotes.reduce((a, l) => a + l.subtotal, 0);
if (sumaLotes !== D.canasta.neto || D.canasta.neto + D.canasta.iva !== D.canasta.total) throw new Error("La canasta no cuadra");
if (D.descIncond !== 0 && D.canasta.evaluado !== D.canasta.neto) console.warn("Hay descuento incondicional: revisar las láminas de precio");

async function icono(Comp, color, px = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: px }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

async function main() {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13,333 x 7,5 pulgadas
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.author = "Playmaker SpA";
  pres.company = "Playmaker SpA";
  pres.title = "Propuesta Playmaker para la Dirección de Deportes UC 2027-2029";
  const C = pres.SchemeColor;
  const W = 13.333, MX = 0.6, CW = W - 2 * MX;

  const ICON = {};
  const usar = {
    camiseta: fa.FaShirt, tela: fa.FaWind, tijera: fa.FaScissors, check: fa.FaClipboardCheck, paleta: fa.FaPalette,
    regla: fa.FaPenRuler, camion: fa.FaTruckFast, bodega: fa.FaWarehouse, rotar: fa.FaRotate, medalla: fa.FaMedal,
    etiqueta: fa.FaTag, calendario: fa.FaCalendarCheck, escudo: fa.FaShieldHalved, contrato: fa.FaFileContract,
    mano: fa.FaHandshake, cajas: fa.FaBoxesStacked, porcentaje: fa.FaPercent, medidas: fa.FaRulerCombined,
    mapa: fa.FaMapLocationDot, fabrica: fa.FaIndustry, reloj: fa.FaStopwatch, trofeo: fa.FaTrophy,
  };
  for (const [k, comp] of Object.entries(usar)) ICON[k] = await icono(comp, HEX.blanco);

  const LOGO_B = path.join(RECURSOS, "playmaker_logo_horizontal_blanco.png");
  const LOGO_N = path.join(RECURSOS, "playmaker_logo_horizontal_navy.png");
  const PIE = "Playmaker para la Dirección de Deportes UC  |  Licitación de indumentaria deportiva 2027-2029";

  // ---------------------------------------------------------------- layouts
  const marco = (oscuro) => [
    { image: { x: MX, y: 6.93, w: 1.0, h: 0.26, path: oscuro ? LOGO_B : LOGO_N } },
    { text: { text: PIE, options: { x: 1.85, y: 6.9, w: 8.5, h: 0.32, fontSize: 10, color: oscuro ? C.accent4 : C.accent3, margin: 0, valign: "middle" } } },
    { placeholder: { options: { name: "kicker", type: "body", x: MX, y: 0.5, w: 10.0, h: 0.34, fontSize: 13, bold: true, charSpacing: 3, color: oscuro ? C.accent5 : C.accent1, margin: 0, valign: "top" }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: MX, y: 0.88, w: CW, h: 0.8, fontFace: THEME.headFontFace, fontSize: 36, bold: true, italic: true, color: oscuro ? C.background1 : C.text1, margin: 0, align: "left", valign: "top" }, text: "" } },
  ];
  pres.defineSlideMaster({
    title: "OSCURO", background: { color: C.text2 }, objects: marco(true),
    slideNumber: { x: W - MX - 0.6, y: 6.9, w: 0.6, h: 0.32, fontSize: 10, color: C.accent4, align: "right" },
  });
  pres.defineSlideMaster({
    title: "CLARO", background: { color: C.background1 }, objects: marco(false),
    slideNumber: { x: W - MX - 0.6, y: 6.9, w: 0.6, h: 0.32, fontSize: 10, color: C.accent3, align: "right" },
  });
  pres.defineSlideMaster({ title: "AZUL", background: { color: C.accent1 }, objects: [] });

  // ---------------------------------------------------------------- piezas
  const nueva = (master, seccion, kicker, titulo) => {
    const s = pres.addSlide({ masterName: master, sectionTitle: seccion });
    if (kicker) s.addText(kicker, { placeholder: "kicker" });
    if (titulo) s.addText(titulo, { placeholder: "title" });
    return s;
  };
  const texto = (s, t, o) => s.addText(t, Object.assign({ margin: 0, isTextBox: true, valign: "top" }, o));
  const circulo = (s, x, y, d, fill, iconData, nombre) => {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, objectName: nombre });
    if (iconData) s.addImage({ data: iconData, x: x + d * 0.27, y: y + d * 0.27, w: d * 0.46, h: d * 0.46, objectName: nombre + " icono" });
  };
  const numero = (s, x, y, d, fill, n, nombre, tam) => {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, objectName: nombre });
    texto(s, String(n), { x, y, w: d, h: d, align: "center", valign: "middle", fontFace: THEME.headFontFace, fontSize: tam || 18, bold: true, italic: true, color: C.background1, objectName: nombre + " número" });
  };
  const tarjeta = (s, x, y, w, h, fill, nombre) =>
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { type: "none" }, objectName: nombre });
  const medidas = {};
  const encajar = async (s, archivo, x, y, w, h, nombre) => {
    if (!medidas[archivo]) medidas[archivo] = await sharp(archivo).metadata();
    const { width, height } = medidas[archivo];
    const r = Math.min(w / width, h / height);
    const iw = width * r, ih = height * r;
    s.addImage({ path: archivo, x: x + (w - iw) / 2, y: y + (h - ih) / 2, w: iw, h: ih, objectName: nombre });
  };
  // Tabla con encabezado azul noche; `fuertes` son las filas en negrita con fondo claro (totales).
  const tabla = (s, encabezado, filas, alinear, opts, fuertes = []) => {
    const al = (i) => alinear[i] || "left";
    const rows = [encabezado.map((t, i) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 }, align: al(i) } }))];
    filas.forEach((f, k) => {
      const fuerte = fuertes.includes(k);
      rows.push(f.map((t, i) => ({ text: t, options: Object.assign({ color: C.text1, align: al(i) }, fuerte ? { bold: true, fill: { color: C.background2 } } : {}) })));
    });
    s.addTable(rows, Object.assign({ fontSize: 13, fontFace: THEME.bodyFontFace, border: { type: "solid", pt: 0.75, color: HEX.linea }, valign: "middle", margin: [0.03, 0.1, 0.03, 0.1] }, opts));
  };
  // La oferta de cada criterio de las bases, en una línea, y dónde se respalda en la propuesta. Se usa en la
  // franja inferior de cada lámina de criterio y en la guía de revisión.
  const CRIT = {
    calidad: { nombre: "Calidad técnica de muestras", respaldo: "Muestras físicas y propuesta técnica por prenda",
      oferta: "Muestra física de cada prenda, telas técnicas, costuras de doble o triple pespunte, personalización durable y garantía técnica de 12 meses." },
    precio: { nombre: "Precio de la canasta", respaldo: "Anexo 5, canasta principal",
      oferta: `${pesos(D.canasta.evaluado)} neto al año por las ${miles(D.canasta.cantidad)} prendas de la canasta (${pesos(D.canasta.total)} con IVA), con el mismo precio para cualquier volumen y talla.` },
    diseno: { nombre: "Diseño e identidad UC", respaldo: "Muestras físicas y propuesta gráfica 2027",
      oferta: "Colores institucionales, escudo y logos UC, nombre y número legibles y moldes por disciplina, con visto bueno de la UC antes de producir." },
    plazo: { nombre: "Plazo de entrega inicial", respaldo: "Anexo 5, plazo de entrega inicial",
      oferta: `${D.plazoIni} días hábiles para la compra anual completa; las órdenes más pequeñas, desde ${D.tramos[0].dias} días hábiles.` },
    stock: { nombre: "Capacidad de stock y reposición", respaldo: "Anexo 5, stock y plazo de reposición",
      oferta: `Stock en reserva local de ${pct(D.stock)} de las cantidades del año y reposición garantizada en ${D.plazoRep} días hábiles.` },
    incentivos: { nombre: "Incentivos a deportistas", respaldo: "Anexo 5, programa de incentivos",
      oferta: `${pct(D.incentivo)} del costo anual de la canasta, garantizado y sin condiciones: ${pesos(D.canasta.incentivoValor)} al año en prendas.` },
  };
  const LAM = {}; // número de lámina de cada contenido, para la guía de revisión
  const criterio = (s, clave) => {
    const c = CRIT[clave];
    LAM[clave] = pres.slides.length;
    const y = 5.88, h = 0.92, xn = W - MX - 3.75;
    tarjeta(s, MX, y, CW, h, C.background2, "Oferta del criterio");
    texto(s, "OFERTA PLAYMAKER", { x: MX + 0.25, y: y + 0.08, w: xn - MX - 0.5, h: 0.26, fontSize: 10, bold: true, charSpacing: 2, color: C.accent1 });
    texto(s, c.oferta, { x: MX + 0.25, y: y + 0.36, w: xn - MX - 0.5, h: 0.5, fontSize: 13, color: C.text1 });
    s.addShape(pres.shapes.LINE, { x: xn, y: y + 0.12, w: 0, h: h - 0.24, line: { color: HEX.linea, width: 1 }, objectName: "Separador respaldo" });
    texto(s, "RESPALDO EN LA PROPUESTA", { x: xn + 0.25, y: y + 0.08, w: 3.3, h: 0.26, fontSize: 10, bold: true, charSpacing: 2, color: C.accent1 });
    texto(s, c.respaldo, { x: xn + 0.25, y: y + 0.36, w: 3.3, h: 0.5, fontSize: 13, color: C.text1 });
  };
  // Cifra grande con su explicación, dentro de una tarjeta.
  const cifra = (s, x, y, w, h, valor, detalle, ic, col, nombre, tamValor = 30) => {
    tarjeta(s, x, y, w, h, C.background2, nombre);
    circulo(s, x + 0.3, y + 0.3, 0.62, col, ic, "Ícono " + nombre);
    texto(s, valor, { x: x + 1.08, y: y + 0.25, w: w - 1.3, h: 0.72, fontFace: THEME.headFontFace, fontSize: tamValor, bold: true, italic: true, color: col, valign: "middle" });
    texto(s, detalle, { x: x + 0.3, y: y + 1.1, w: w - 0.6, h: h - 1.25, fontSize: 15, color: C.text1 });
  };

  let sOpciones = null;

  // ================================================================ 1. portada
  pres.addSection({ title: "Apertura" });
  {
    const s = pres.addSlide({ masterName: "AZUL", sectionTitle: "Apertura" });
    const fw = 7.5 * 446 / 1024;
    s.addImage({ path: path.join(RENDERS, "portada.jpg"), x: W - fw, y: 0, w: fw, h: 7.5, objectName: "Camiseta UC 2027" });
    s.addImage({ path: LOGO_B, x: MX + 0.1, y: 0.62, w: 2.0, h: 0.52, objectName: "Logo Playmaker" });
    texto(s, "LICITACIÓN PRIVADA DE INDUMENTARIA DEPORTIVA UC 2027-2029", { x: MX + 0.1, y: 2.0, w: 8.5, h: 0.36, fontSize: 14, bold: true, charSpacing: 3, color: C.accent2 });
    texto(s, "Propuesta para la Dirección de Deportes UC", { x: MX + 0.1, y: 2.45, w: 8.6, h: 2.3, fontFace: THEME.headFontFace, fontSize: 46, bold: true, italic: true, color: C.background1 });
    texto(s, "Vestuario deportivo para las selecciones UC durante 36 meses. La oferta sigue el orden de los criterios de evaluación de las bases, para revisarla punto por punto.", { x: MX + 0.1, y: 4.95, w: 7.6, h: 1.1, fontSize: 18, color: C.background1 });
    texto(s, "Playmaker SpA  |  Diciembre de 2026", { x: MX + 0.1, y: 6.6, w: 7.5, h: 0.4, fontSize: 12, color: C.background1 });
  }

  // ================================================================ 2. quiénes somos
  pres.addSection({ title: "Quiénes somos" });
  {
    const s = nueva("CLARO", "Quiénes somos", "QUIÉNES SOMOS", "Una marca chilena que ya viste a la UC");
    texto(s, "Diseñamos y fabricamos en Chile. Cada prenda pasa por nuestra propia operación, con una sola contraparte y fechas comprometidas.", { x: MX, y: 1.8, w: CW, h: 0.45, fontSize: 18, color: C.accent3 });
    const pasos = ["Diseño", "Corte", "Impresión", "Sublimación", "Confección", "Estampado", "Entrega"];
    const paso = CW / pasos.length, d = 0.6, yc = 2.55;
    s.addShape(pres.shapes.LINE, { x: MX + paso / 2, y: yc + d / 2, w: paso * (pasos.length - 1), h: 0, line: { color: HEX.celeste, width: 1.25 }, objectName: "Línea del proceso" });
    pasos.forEach((p, i) => {
      const cx = MX + paso * i + paso / 2;
      numero(s, cx - d / 2, yc, d, C.accent1, i + 1, "Paso " + p, 15);
      texto(s, p, { x: cx - paso / 2, y: yc + d + 0.08, w: paso, h: 0.36, align: "center", fontSize: 14, bold: true, color: C.text1 });
    });
    const tarjetas = [
      ["2014", "Año en que nace Playmaker, marca chilena de indumentaria deportiva.", ICON.calendario],
      ["Universidad Católica", "Hockey, rugby en el Top 10, básquetbol en primera división y sus escuelas formativas, por tres años.", ICON.trofeo],
      ["+100", "Clubes, colegios, asociaciones y equipos vestidos en distintas ramas, con despacho a todo Chile.", ICON.mapa],
    ];
    const gap = 0.3, cw = (CW - 2 * gap) / 3;
    tarjetas.forEach(([v, t, ic], i) => cifra(s, MX + i * (cw + gap), 3.85, cw, 2.75, v, t, ic, i === 1 ? C.accent1 : C.text2, "Trayectoria " + v, i === 1 ? 22 : 32));
  }

  // ================================================================ 3. la propuesta en una lámina
  pres.addSection({ title: "Resumen" });
  {
    const s = nueva("CLARO", "Resumen", "LA PROPUESTA EN UNA LÁMINA", "Lo que ofrece Playmaker a la UC");
    const items = [
      [pesos(D.canasta.neto), `Precio neto de la canasta anual del Anexo 5 (${miles(D.canasta.cantidad)} prendas).`, ICON.etiqueta, C.accent1],
      [pct(D.desc), "De descuento si la UC compra todo el pedido 2027 en una sola orden de compra.", ICON.porcentaje, C.accent1],
      [pct(D.royalty), "Acumulable en royalty a beneficio de la UC, si compra en varias órdenes durante el año.", ICON.mano, C.accent1],
      [`${D.plazoIni} días`, "Hábiles de entrega inicial para la compra anual completa.", ICON.camion, C.text2],
      [pct(D.stock), `Stock en reserva local, con reposición garantizada en ${D.plazoRep} días hábiles.`, ICON.bodega, C.text2],
      [pct(D.incentivo), `Garantizado en prendas para deportistas destacados: ${pesos(D.canasta.incentivoValor)} al año.`, ICON.medalla, C.text2],
    ];
    const gap = 0.3, cw = (CW - 2 * gap) / 3, ch = 2.2;
    items.forEach(([v, t, ic, col], i) => cifra(s, MX + (i % 3) * (cw + gap), 1.9 + Math.floor(i / 3) * (ch + 0.3), cw, ch, v, t, ic, col, "Resumen " + v));
    texto(s, "Valores netos en pesos chilenos. Las dos opciones de descuento no se suman: aplica la que corresponda a la forma de compra.", { x: MX, y: 6.62, w: CW, h: 0.28, fontSize: 12, italic: true, color: C.accent3 });
  }

  // ================================================================ 4. matriz de evaluación
  // La tabla se llena al final, cuando ya se conocen los números de lámina.
  pres.addSection({ title: "Guía de revisión" });
  const sGuia = nueva("CLARO", "Guía de revisión", "GUÍA DE REVISIÓN", "La oferta, criterio por criterio");

  // ================================================================ 5. calidad
  pres.addSection({ title: "Criterios" });
  {
    const s = nueva("CLARO", "Criterios", "CRITERIO 1 DE 6", "Calidad técnica de muestras");
    criterio(s, "calidad");
    const items = [
      [ICON.tela, "Telas técnicas", "Tejido transpirable, de secado rápido, elástico y liviano, con alta resistencia y durabilidad."],
      [ICON.tijera, "Confección reforzada", "Costuras reforzadas de doble o triple pespunte en las zonas de mayor exigencia, como piden las fichas del Anexo 6."],
      [ICON.camiseta, "Personalización durable", "Sublimación digital en alta definición, estampado o bordado según la prenda. Escudo, logos UC, nombre y número incluidos en el precio."],
      [ICON.escudo, "Muestras y garantía", `Muestra física de cada prenda para las pruebas de la UC, garantía técnica de 12 meses y reposición de prendas rechazadas en ${D.canasta.rechazadas} días hábiles.`],
    ];
    const gap = 0.3, cw = (CW - gap) / 2, ch = 1.75;
    items.forEach(([ic, t, d], i) => {
      const x = MX + (i % 2) * (cw + gap), y = 1.9 + Math.floor(i / 2) * (ch + 0.2);
      tarjeta(s, x, y, cw, ch, C.background2, "Calidad " + t);
      circulo(s, x + 0.3, y + 0.3, 0.7, C.accent1, ic, "Ícono " + t);
      texto(s, t, { x: x + 1.2, y: y + 0.3, w: cw - 1.5, h: 0.45, fontSize: 19, bold: true, color: C.text1, valign: "middle" });
      texto(s, d, { x: x + 1.2, y: y + 0.82, w: cw - 1.5, h: ch - 0.95, fontSize: 15, color: C.accent3 });
    });
  }

  // ================================================================ 6. precio de la canasta
  {
    const s = nueva("CLARO", "Criterios", "CRITERIO 2 DE 6", "Precio de la canasta del Anexo 5");
    criterio(s, "precio");
    const filas = D.lotes.map((l) => [l.lote, l.cantidad ? miles(l.cantidad) : "Sin cantidad", pesos(l.precio), pesos(l.subtotal)]);
    filas.push(["Total neto canasta anual", miles(D.canasta.cantidad), "", pesos(D.canasta.neto)]);
    filas.push([`IVA ${pct(D.iva)}`, "", "", pesos(D.canasta.iva)]);
    filas.push(["Total general con IVA", "", "", pesos(D.canasta.total)]);
    const n = D.lotes.length;
    tabla(s, ["Lote o categoría de prenda", "Cantidad referencial anual", "Precio unitario neto", "Subtotal neto"], filas,
      ["left", "right", "right", "right"],
      { x: MX, y: 1.9, w: 8.1, colW: [3.65, 1.55, 1.4, 1.5], rowH: 0.375, fontSize: 13, objectName: "Canasta del Anexo 5" }, [n, n + 2]);
    const nx = MX + 8.4, nw = W - MX - nx;
    tarjeta(s, nx, 1.9, nw, 3.85, C.background2, "Notas de la canasta");
    texto(s, [
      { text: "Precio único", options: { bold: true, color: C.text1, breakLine: true } },
      { text: "El mismo precio por prenda para cualquier volumen y tamaño de orden.", options: { breakLine: true } },
      { text: " ", options: { fontSize: 6, breakLine: true } },
      { text: "Todas las tallas", options: { bold: true, color: C.text1, breakLine: true } },
      { text: "De XXS a XXXXL al mismo precio.", options: { breakLine: true } },
      { text: " ", options: { fontSize: 6, breakLine: true } },
      { text: "Precio por lote", options: { bold: true, color: C.text1, breakLine: true } },
      { text: "En los lotes con varias prendas, promedio ponderado por cantidad. El detalle por prenda va en la lista de precios.", options: { breakLine: true } },
      { text: " ", options: { fontSize: 6, breakLine: true } },
      { text: "Cantidades", options: { bold: true, color: C.text1, breakLine: true } },
      { text: "Compra inicial 2027 de la planilla de reposición de la UC." },
    ], { x: nx + 0.25, y: 2.05, w: nw - 0.5, h: 3.6, fontSize: 13, color: C.accent3 });
  }

  // ================================================================ 7. opciones de descuento
  {
    const s = nueva("CLARO", "Criterios", "DESCUENTOS PARA LA UC", "Dos opciones, según cómo compre la UC");
    const gap = 0.35, cw = (CW - gap) / 2, y = 1.85, h = 4.6;
    const opciones = [
      { fill: C.accent1, kicker: "OPCIÓN 1", titulo: "Compra única de la temporada 2027", valor: pct(D.desc), sub: "de descuento",
        desc: "Si la UC compra la totalidad del pedido 2027 de una sola vez, en una orden de compra.",
        filas: [["Canasta del Anexo 5", `${pesos(D.canasta.neto)} pasa a ${pesos(D.canasta.op1Neto)} neto`, `${pesos(D.canasta.op1Total)} con IVA`],
          [`Pedido 2027 completo (${miles(D.pedido2027.prendas)} prendas)`, `${pesos(D.pedido2027.neto)} pasa a ${pesos(D.pedido2027.op1Neto)} neto`, `${pesos(D.pedido2027.op1)} con IVA`]] },
      { fill: C.text2, kicker: "OPCIÓN 2", titulo: "Compras durante el año", valor: pct(D.royalty), sub: "acumulable en royalty",
        desc: "Si la UC compra en distintas órdenes durante el año, a beneficio de la institución. Se canjea en cualquier momento desde 30 días después de la última orden de compra.",
        filas: [["Canasta del Anexo 5", `${pesos(D.canasta.royalty)} de royalty al año`, ""],
          [`Pedido 2027 completo (${miles(D.pedido2027.prendas)} prendas)`, `${pesos(D.pedido2027.op2)} de royalty`, ""]] },
    ];
    opciones.forEach((o, i) => {
      const x = MX + i * (cw + gap);
      tarjeta(s, x, y, cw, h, o.fill, o.kicker);
      texto(s, o.kicker, { x: x + 0.35, y: y + 0.3, w: 2.5, h: 0.3, fontSize: 13, bold: true, charSpacing: 3, color: C.accent2 });
      texto(s, o.titulo, { x: x + 0.35, y: y + 0.62, w: cw - 0.7, h: 0.45, fontSize: 21, bold: true, color: C.background1 });
      texto(s, o.valor, { x: x + 0.35, y: y + 1.12, w: 1.9, h: 0.85, fontFace: THEME.headFontFace, fontSize: 48, bold: true, italic: true, color: C.accent2, valign: "middle" });
      texto(s, o.sub, { x: x + 2.25, y: y + 1.12, w: cw - 2.6, h: 0.85, fontSize: 18, bold: true, color: C.background1, valign: "middle" });
      texto(s, o.desc, { x: x + 0.35, y: y + 2.02, w: cw - 0.7, h: 0.8, fontSize: 14, color: C.background1 });
      o.filas.forEach(([t, v, v2], k) => {
        const yf = y + 2.92 + k * 0.82;
        s.addShape(pres.shapes.LINE, { x: x + 0.35, y: yf, w: cw - 0.7, h: 0, line: { color: HEX.celeste, width: 0.75 }, objectName: "Línea " + o.kicker + " " + k });
        texto(s, t, { x: x + 0.35, y: yf + 0.06, w: cw - 0.7, h: 0.25, fontSize: 12, bold: true, color: C.accent4 });
        texto(s, v, { x: x + 0.35, y: yf + 0.31, w: cw - 0.7, h: 0.28, fontSize: 15, bold: true, color: C.background1 });
        if (v2) texto(s, v2, { x: x + 0.35, y: yf + 0.57, w: cw - 0.7, h: 0.22, fontSize: 12, color: C.accent4 });
      });
    });
    sOpciones = s; // la nota se escribe al final, con las láminas de la valorización del pedido 2027
    LAM.opciones = pres.slides.length;
  }

  // ================================================================ 8. diseño
  {
    const s = nueva("CLARO", "Criterios", "CRITERIO 3 DE 6", "Diseño e identidad UC");
    criterio(s, "diseno");
    const renders = [["17_basquetbol_blanco_y_azul.jpg", "Básquetbol"], ["12_rugby_azul.jpg", "Rugby"], ["16_voleibol_mujeres.jpg", "Vóleibol mujeres"]];
    const gap = 0.2, iw = (CW - 2 * gap) / 3, ih = iw / 1.5;
    for (let i = 0; i < renders.length; i++) {
      const [f, t] = renders[i];
      s.addImage({ path: path.join(RENDERS, "con_logos", f), x: MX + i * (iw + gap), y: 1.85, w: iw, h: ih, objectName: "Diseño " + t });
    }
    const puntos = [
      [ICON.paleta, "Colores institucionales azul, blanco y dorado, con el escudo y los logos UC en cada prenda."],
      [ICON.medidas, "Nombre y número legibles, con la técnica adecuada a cada prenda, y moldes y calce por disciplina."],
      [ICON.check, "Visto bueno de diseño y muestra de la UC antes de producir cada orden. Propuesta gráfica 2027 completa en documento aparte."],
    ];
    puntos.forEach(([ic, t], i) => {
      const x = MX + i * (iw + gap), y = 1.85 + ih + 0.2;
      circulo(s, x, y, 0.55, C.accent1, ic, "Ícono diseño " + i);
      texto(s, t, { x: x + 0.7, y: y - 0.02, w: iw - 0.75, h: 5.72 - y, fontSize: 13, color: C.text1 });
    });
  }

  // ================================================================ 9. plazo
  {
    const s = nueva("CLARO", "Criterios", "CRITERIO 4 DE 6", "Plazo de entrega inicial");
    criterio(s, "plazo");
    tarjeta(s, MX, 1.9, 4.6, 3.85, C.accent1, "Plazo inicial");
    circulo(s, MX + 0.35, 2.2, 0.7, C.text2, ICON.camion, "Ícono plazo");
    texto(s, String(D.plazoIni), { x: MX + 0.35, y: 3.0, w: 3.9, h: 1.2, fontFace: THEME.headFontFace, fontSize: 80, bold: true, italic: true, color: C.background1, valign: "middle" });
    texto(s, "días hábiles para la compra anual completa, desde la orden de compra con diseño y muestra aprobados.", { x: MX + 0.35, y: 4.3, w: 3.9, h: 1.3, fontSize: 16, color: C.background1 });
    const t = D.tramos;
    const filas = [
      [`Hasta ${miles(t[0].hasta)} prendas`, `${t[0].dias} días hábiles`],
      [`De ${miles(t[0].hasta + 1)} a ${miles(t[1].hasta)} prendas`, `${t[1].dias} días hábiles`],
      [`De ${miles(t[1].hasta + 1)} a ${miles(t[2].hasta)} prendas`, `${t[2].dias} días hábiles`],
      [`Más de ${miles(t[2].hasta)} prendas, incluida la compra anual completa`, `${D.plazoIni} días hábiles`],
    ];
    const tx = MX + 4.9, tw = W - MX - tx;
    texto(s, "LAS ÓRDENES MÁS PEQUEÑAS SE ENTREGAN ANTES", { x: tx, y: 1.9, w: tw, h: 0.3, fontSize: 12, bold: true, charSpacing: 2, color: C.accent1 });
    tabla(s, ["Tamaño de la orden de compra", "Plazo de entrega"], filas, ["left", "right"],
      { x: tx, y: 2.3, w: tw, colW: [tw - 2.2, 2.2], rowH: 0.5, fontSize: 14, objectName: "Plazos por tamaño de orden" }, [3]);
    texto(s, `Reposiciones de stock en ${D.plazoRep} días hábiles (criterio 5).`, { x: tx, y: 5.0, w: tw, h: 0.4, fontSize: 14, italic: true, color: C.accent3 });
  }

  // ================================================================ 10. stock y reposición
  {
    const s = nueva("CLARO", "Criterios", "CRITERIO 5 DE 6", "Capacidad de stock y reposición");
    criterio(s, "stock");
    const items = [
      [pct(D.stock), `Stock en reserva local: ${miles(D.canasta.stockCanasta)} prendas sobre la canasta anual y ${miles(D.canasta.stockPlanilla)} sobre la compra 2027 de toda la planilla.`, ICON.bodega],
      [`${D.plazoRep} días`, "Hábiles de reposición garantizada desde la orden, para cualquier cantidad.", ICON.rotar],
      [`${D.canasta.rechazadas} días`, "Hábiles para reponer las prendas rechazadas en la inspección de recepción.", ICON.check],
    ];
    const gap = 0.3, cw = (CW - 2 * gap) / 3;
    items.forEach(([v, t, ic], i) => cifra(s, MX + i * (cw + gap), 1.9, cw, 2.45, v, t, ic, C.accent1, "Stock " + v, 36));
    tarjeta(s, MX, 4.6, CW, 1.05, C.text2, "Ejemplo de stock");
    circulo(s, MX + 0.3, 4.82, 0.6, C.accent1, ICON.cajas, "Ícono ejemplo");
    texto(s, [
      { text: "Cómo funciona: ", options: { bold: true, color: C.accent2 } },
      { text: `el ${pct(D.stock)} se calcula sobre las cantidades del año. Si la UC pide 3.000 prendas en el año, ${miles(3000 * D.stock)} quedan en reserva local durante todo el año para las reposiciones.`, options: { color: C.background1 } },
    ], { x: MX + 1.1, y: 4.68, w: CW - 1.4, h: 0.9, fontSize: 15, valign: "middle" });
  }

  // ================================================================ 11. incentivos
  {
    const s = nueva("CLARO", "Criterios", "CRITERIO 6 DE 6", "Incentivos a deportistas");
    criterio(s, "incentivos");
    tarjeta(s, MX, 1.9, 5.2, 3.75, C.accent1, "Incentivo");
    circulo(s, MX + 0.35, 2.25, 0.7, C.text2, ICON.medalla, "Ícono incentivo");
    texto(s, pct(D.incentivo), { x: MX + 0.35, y: 3.05, w: 4.5, h: 1.2, fontFace: THEME.headFontFace, fontSize: 80, bold: true, italic: true, color: C.accent2, valign: "middle" });
    texto(s, "del costo anual de la canasta, garantizado y sin condiciones.", { x: MX + 0.35, y: 4.35, w: 4.5, h: 0.9, fontSize: 17, color: C.background1 });
    const dx = MX + 5.5, dw = W - MX - dx;
    texto(s, pesos(D.canasta.incentivoValor), { x: dx, y: 1.95, w: dw, h: 0.9, fontFace: THEME.headFontFace, fontSize: 44, bold: true, italic: true, color: C.accent1, valign: "middle" });
    texto(s, "al año en prendas para los deportistas destacados.", { x: dx, y: 2.85, w: dw, h: 0.4, fontSize: 18, bold: true, color: C.text1 });
    texto(s, [
      { text: "Para seleccionados y campeones nacionales que defina la Dirección de Deportes UC.", options: { bullet: true, breakLine: true } },
      { text: "Se entrega en prendas Playmaker de la línea UC, sin compra mínima asociada.", options: { bullet: true, breakLine: true } },
      { text: "Se suma a cualquiera de las dos opciones de descuento.", options: { bullet: true } },
    ], { x: dx, y: 3.45, w: dw, h: 2.2, fontSize: 16, color: C.accent3, paraSpaceAfter: 8 });
  }

  // ================================================================ 12. condiciones comerciales
  pres.addSection({ title: "Condiciones" });
  {
    const s = nueva("CLARO", "Condiciones", "CONDICIONES DE LA OFERTA", "Condiciones comerciales");
    LAM.condiciones = pres.slides.length;
    const items = [
      [ICON.etiqueta, "Precio único", "Igual para cualquier volumen y tamaño de orden, sin mínimo por orden ni recargo por bajo volumen."],
      [ICON.medidas, "Todas las tallas", "De XXS a XXXXL al mismo precio."],
      [ICON.calendario, "Precios fijos", "Los primeros 12 meses; luego, reajuste anual por IPC."],
      [ICON.camiseta, "Personalización incluida", "Escudo y logos UC, nombre y número en el precio de cada prenda."],
      [ICON.camion, "Entrega en Campus San Joaquín", "Embalada por disciplina, categoría, talla, número y nombre, con flete y seguro."],
      [ICON.escudo, "Garantía técnica", "12 meses por prenda desde la recepción conforme."],
      [ICON.contrato, "Contrato marco de 36 meses", "Con órdenes de compra y pago a 30 días de la factura, según las bases."],
      [ICON.reloj, "Vigencia de la oferta", "90 días corridos desde el cierre de recepción."],
    ];
    const gap = 0.3, cw = (CW - gap) / 2, ch = 1.0;
    items.forEach(([ic, t, d], i) => {
      const x = MX + (i % 2) * (cw + gap), y = 1.9 + Math.floor(i / 2) * (ch + 0.18);
      tarjeta(s, x, y, cw, ch, C.background2, "Condición " + t);
      circulo(s, x + 0.22, y + 0.2, 0.6, C.accent1, ic, "Ícono " + t);
      texto(s, t, { x: x + 1.0, y: y + 0.14, w: cw - 1.2, h: 0.32, fontSize: 15, bold: true, color: C.text1 });
      texto(s, d, { x: x + 1.0, y: y + 0.46, w: cw - 1.2, h: 0.48, fontSize: 13, color: C.accent3 });
    });
  }

  // ================================================================ 13 a 15. lista de precios
  pres.addSection({ title: "Lista de precios" });
  {
    const enLote = (lotes) => D.precios.filter((p) => lotes.includes(p.lote));
    const L = D.lotes.map((l) => l.lote);
    const grupos = [
      ["Precios por prenda: lotes de la canasta (1 de 2)", enLote([L[0], L[1], L[3], L[4]])],
      ["Precios por prenda: lotes de la canasta (2 de 2)", enLote([L[2], L[5]])],
      ["Precios por prenda: otras prendas de la planilla", D.precios.filter((p) => !L.includes(p.lote))],
    ];
    LAM.precios = pres.slides.length + 1;
    for (const [titulo, lista] of grupos) {
      const s = nueva("CLARO", "Lista de precios", "LISTA DE PRECIOS 2027", titulo);
      let previo = null;
      const filas = lista.map((p) => {
        const lote = L.includes(p.lote) ? p.lote : "Fuera de la canasta";
        const f = [lote === previo ? "" : lote, p.producto, rango(p.neto), rango(p.iva)];
        previo = lote;
        return f;
      });
      const rh = Math.min(0.4, 4.3 / (filas.length + 1));
      tabla(s, ["Lote del Anexo 5", "Prenda", "Precio neto", "Precio con IVA"], filas, ["left", "left", "right", "right"],
        { x: MX, y: 1.85, w: CW, colW: [3.4, 4.45, 2.14, 2.14], rowH: rh, fontSize: 13, objectName: "Lista de precios" });
      texto(s, "Pesos chilenos por unidad, tallas XXS a XXXXL. Cuando una prenda tiene dos precios, varía según el modelo de cada disciplina; el detalle línea por línea de la planilla de la UC va en la lista de precios en Excel." +
        (lista.some((p) => !L.includes(p.lote)) ? " Estas prendas no forman parte de los lotes del Anexo 5: su lote queda por confirmar con la UC." : ""),
      { x: MX, y: 6.2, w: CW, h: 0.6, fontSize: 12, italic: true, color: C.accent3 });
    }
  }

  // ================================================================ 16 a 19. valorización del pedido 2027
  pres.addSection({ title: "Pedido 2027" });
  const primeraValorizacion = pres.slides.length + 1;
  {
    const P = D.pedido2027;
    const L = D.lotes.map((l) => l.lote);
    const nombreLote = (l) => (L.includes(l) ? l : l ? "Fuera de la canasta" : "Sin lote");
    const filas = D.pedidoProductos.map((p) => [nombreLote(p.lote), p.producto, p.precio ? rango(p.precio) : "Por confirmar", miles(p.prendas), pesos(p.valor)]);
    const sinPrenda = D.pedidoProductos.filter((p) => !p.lote).reduce((a, p) => a + p.prendas, 0);
    const notaSinPrenda = sinPrenda ? ` Las ${miles(sinPrenda)} prendas de Selecciones no tradicionales no tienen prenda indicada en la planilla: se valorizan cuando la UC la confirme.` : "";
    [filas.slice(0, 16), filas.slice(16)].forEach((parte, k) => {
      const s = nueva("CLARO", "Pedido 2027", "VALORIZACIÓN DEL PEDIDO 2027 COMPLETO", `Valorización por prenda (${k + 1} de 2)`);
      let previo = null;
      const rows = parte.map((f) => { const r = [f[0] === previo ? "" : f[0], ...f.slice(1)]; previo = f[0]; return r; });
      const fuertes = [];
      if (k === 1) {
        rows.push(["Total neto pedido 2027", "", "", miles(P.prendas), pesos(P.neto)]);
        rows.push([`IVA ${pct(D.iva)}`, "", "", "", pesos(P.iva)]);
        rows.push(["Total con IVA", "", "", "", pesos(P.total)]);
        fuertes.push(rows.length - 3, rows.length - 1);
      }
      tabla(s, ["Lote del Anexo 5", "Prenda", "Precio neto", "Prendas 2027", "Valor neto 2027"], rows,
        ["left", "left", "right", "right", "right"],
        { x: MX, y: 1.85, w: CW, colW: [3.4, 3.88, 1.75, 1.35, 1.75], rowH: 0.25, fontSize: 11.5, objectName: "Valorización por prenda" }, fuertes);
      texto(s, k === 0
        ? "Cantidades de la compra inicial 2027 de la planilla de reposición de la UC, con los kits separados en sus prendas. Valor línea por línea, con el precio neto de cada prenda; en la canasta del Anexo 5 cada lote usa su precio promedio, redondeado al peso."
        : `Pesos chilenos. El descuento de la opción 1 o el royalty de la opción 2 se aplican sobre este total.${notaSinPrenda}`,
      { x: MX, y: 6.32, w: CW, h: 0.5, fontSize: 11, italic: true, color: C.accent3 });
    });
    const porDisc = D.pedidoDisciplinas.map((d) => [d.disciplina, miles(d.prendas), pesos(d.valor)]);
    porDisc.push(["Total pedido 2027", miles(P.prendas), pesos(P.neto)]);
    const n = Math.ceil(porDisc.length / 4);
    for (let k = 0; k < 2; k++) {
      const s = nueva("CLARO", "Pedido 2027", "VALORIZACIÓN DEL PEDIDO 2027 COMPLETO", `Valorización por disciplina (${k + 1} de 2)`);
      const tw = (CW - 0.3) / 2;
      for (let j = 0; j < 2; j++) {
        const desde = (2 * k + j) * n, parte = porDisc.slice(desde, desde + n);
        if (!parte.length) continue;
        const total = desde + parte.length === porDisc.length ? [parte.length - 1] : [];
        tabla(s, ["Disciplina", "Prendas 2027", "Valor neto 2027"], parte, ["left", "right", "right"],
          { x: MX + j * (tw + 0.3), y: 1.85, w: tw, colW: [tw - 2.65, 1.25, 1.4], rowH: 0.32, fontSize: 12, objectName: "Valorización por disciplina " + (2 * k + j + 1) }, total);
      }
      texto(s, "El mismo pedido 2027, sumado por disciplina en el orden de la planilla de la UC. Valores netos en pesos chilenos." + (k === 1 ? notaSinPrenda : ""),
        { x: MX, y: 6.3, w: CW, h: 0.5, fontSize: 11, italic: true, color: C.accent3 });
    }
  }
  const ultimaValorizacion = pres.slides.length;
  texto(sOpciones, `Las opciones no se suman: aplica la que corresponda a la forma de compra. Detalle del pedido 2027 en las láminas ${primeraValorizacion} a ${ultimaValorizacion}.`,
    { x: MX, y: 6.53, w: CW, h: 0.3, fontSize: 13, italic: true, color: C.accent3 });

  // guía de revisión: cada criterio con su oferta, su respaldo y su lámina
  {
    const orden = ["calidad", "precio", "diseno", "plazo", "stock", "incentivos"];
    tabla(sGuia, ["Criterio de evaluación", "Oferta Playmaker", "Respaldo en la propuesta", "Lámina"],
      orden.map((k) => [CRIT[k].nombre, CRIT[k].oferta, CRIT[k].respaldo, String(LAM[k])]),
      ["left", "left", "left", "center"],
      { x: MX, y: 1.85, w: CW, colW: [2.55, 6.1, 2.6, 0.88], rowH: [0.4, 0.62, 0.62, 0.62, 0.62, 0.62, 0.62], fontSize: 12, objectName: "Guía de revisión" });
    texto(sGuia, `También en esta presentación: opciones de descuento (lámina ${LAM.opciones}), condiciones comerciales (lámina ${LAM.condiciones}), lista de precios por prenda (láminas ${LAM.precios} a ${primeraValorizacion - 1}) y valorización del pedido 2027 completo (láminas ${primeraValorizacion} a ${ultimaValorizacion}).`,
      { x: MX, y: 6.25, w: CW, h: 0.55, fontSize: 13, italic: true, color: C.accent3 });
  }

  // ================================================================ cierre
  {
    pres.addSection({ title: "Cierre" });
    const s = pres.addSlide({ masterName: "AZUL", sectionTitle: "Cierre" });
    const lw = 3.2, lh = lw * 0.26;
    s.addImage({ path: LOGO_B, x: (W - lw) / 2, y: 1.45, w: lw, h: lh, objectName: "Logo Playmaker" });
    texto(s, [{ text: "Vistamos juntos", options: { breakLine: true } }, { text: "a las selecciones UC" }], { x: MX, y: 2.75, w: CW, h: 1.9, fontFace: THEME.headFontFace, fontSize: 52, bold: true, italic: true, color: C.background1, align: "center", valign: "middle" });
    texto(s, [
      { text: "Sean Duarte, CEO Playmaker", options: { bold: true, fontSize: 17, breakLine: true } },
      { text: "+56 9 3928 3323  |  sduarte@playmaker.cl  |  playmaker.cl", options: { breakLine: true } },
      { text: "Playmaker SpA, RUT 78.333.711-8, Chiloé 1240, Santiago", options: { fontSize: 13 } },
    ], { x: MX, y: 5.1, w: CW, h: 1.2, fontSize: 15, color: C.background1, align: "center" });
  }

  await pres.writeFile({ fileName: SALIDA });
  await applyTheme(SALIDA, THEME);
  console.log(SALIDA);
}

main().catch((e) => { console.error(e); process.exit(1); });
