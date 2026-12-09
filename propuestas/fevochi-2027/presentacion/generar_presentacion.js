// Presentación comercial para la Federación de Vóleibol de Chile (FEVOCHI), 2027.
// Identidad y experiencia de Playmaker primero; la propuesta económica, breve y al final.
// Gráfica de la federación y de la selección: azul, rojo y blanco, escudo FEVOCHI y balón.
//
// Uso:
//   python3 propuestas/fevochi-2027/presentacion/preparar_recursos.py
//   NODE_PATH=<carpeta con pptxgenjs, react-icons, react, react-dom y sharp>/node_modules \
//     node propuestas/fevochi-2027/presentacion/generar_presentacion.js
// Crea propuestas/fevochi-2027/Presentacion_Comercial_FEVOCHI_2027.pptx.

const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa6");

const DIR = __dirname;
const IMG = path.join(DIR, "img");
const SALIDA = path.join(DIR, "..", "Presentacion_Comercial_FEVOCHI_2027.pptx");
const SKILL = process.env.PPTX_SKILL || "/root/.claude/skills/synced/bc307280-4611-44d6-aa94-f2bad7ad32ae_766667a6-21fa-41c9-a3ab-adb5c42c724e/pptx";
const { applyTheme } = require(path.join(SKILL, "scripts", "apply_theme.js"));

// Colores del escudo FEVOCHI y de la camiseta de la selección.
const HEX = {
  texto: "141938", blanco: "FFFFFF", noche: "121845", claro: "EEF1F7",
  azul: "263A8F", rojo: "D7192A", gris: "5A6080", celeste: "A9B8EC", rojoClaro: "FF5A66", profundo: "0C1035",
};
const THEME = {
  name: "FEVOCHI Playmaker 2027",
  headFontFace: "Arial",
  bodyFontFace: "Calibri",
  colors: {
    dk1: HEX.texto, lt1: HEX.blanco, dk2: HEX.noche, lt2: HEX.claro,
    accent1: HEX.azul, accent2: HEX.rojo, accent3: HEX.gris, accent4: HEX.celeste, accent5: HEX.rojoClaro, accent6: HEX.profundo,
    hlink: HEX.azul, folHlink: HEX.gris,
  },
};

// Cifras de la valorización FEVOCHI 2027 (Propuesta_Valorizacion_FEVOCHI_2027.pdf), con IVA.
const V = {
  prendas: 3114, personas: 310, canje: 25122800, federacion: 49028680, descuento: 0.15,
  selecciones: [
    ["Masculina de piso", 105, 1045, 8117500, 15918800],
    ["Femenina de piso", 105, 1045, 8492500, 16598800],
    ["Masculina de vóleibol playa", 36, 372, 4040400, 4938840],
    ["Femenina de vóleibol playa", 36, 372, 4472400, 5428440],
    ["Cuerpos técnicos", 28, 280, 0, 6143800],
  ],
};
V.publicoCompras = Math.round(V.federacion / (1 - V.descuento));
V.beneficio = V.canje + (V.publicoCompras - V.federacion);
V.valorTotal = V.canje + V.publicoCompras;

// Diseños de juego propuestos (preparar_recursos.py los deja sin fondo en img/disenos/).
const fs = require("fs");
const DIS = path.join(IMG, "disenos");
const disenos = {
  mangaCorta: "piso_camiseta_manga_corta", sinMangas: "piso_camiseta_sin_mangas", calza: "piso_calza",
  musculosa: "playa_musculosa", topFrente: "playa_top_frente", topEspalda: "playa_top_espalda",
};
const dis = (k, sufijo = "") => path.join(DIS, disenos[k] + sufijo + ".png");
const HAY_DISENOS = Object.keys(disenos).every((k) => fs.existsSync(dis(k)));
if (!HAY_DISENOS) console.warn("Faltan diseños en img/disenos: se usan las maquetas de respaldo.");

const miles = (n) => Math.round(n).toLocaleString("de-DE");
const pesos = (n) => "$" + miles(n);
const millones = (n) => "$" + (n / 1e6).toFixed(1).replace(".", ",") + " millones";

async function icono(Comp, color, px = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: px }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

// Balón del escudo como marca de agua: ícono de vóleibol con transparencia horneada.
async function balon(color, opacidad, px, recorte) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(fa.FaVolleyball, { color: "#" + color, size: px }));
  let img = sharp(Buffer.from(svg)).ensureAlpha();
  const { data, info } = await img.raw().toBuffer({ resolveWithObject: true });
  for (let i = 3; i < data.length; i += 4) data[i] = Math.round(data[i] * opacidad);
  let out = sharp(data, { raw: info });
  if (recorte) out = sharp(await out.png().toBuffer()).extract(recorte);
  return "image/png;base64," + (await out.png().toBuffer()).toString("base64");
}

async function main() {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13,333 x 7,5 pulgadas
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.author = "Playmaker SpA";
  pres.company = "Playmaker SpA";
  pres.title = "Playmaker para la Federación de Vóleibol de Chile 2027";
  const C = pres.SchemeColor;
  const W = 13.333, MX = 0.6, CW = W - 2 * MX;

  const ICON = {};
  const usar = {
    volleyBlanco: [fa.FaVolleyball, HEX.blanco], persona: [fa.FaPersonDress, HEX.blanco], playa: [fa.FaUmbrellaBeach, HEX.blanco],
    gota: [fa.FaDroplet, HEX.blanco], numero: [fa.FaHashtag, HEX.blanco], megafono: [fa.FaBullhorn, HEX.blanco],
    camara: [fa.FaCamera, HEX.blanco], bolsa: [fa.FaBagShopping, HEX.blanco], mano: [fa.FaHandshake, HEX.blanco],
    camiseta: [fa.FaShirt, HEX.blanco], check: [fa.FaClipboardCheck, HEX.blanco], camion: [fa.FaTruckFast, HEX.blanco],
    industria: [fa.FaIndustry, HEX.blanco], medalla: [fa.FaMedal, HEX.blanco],
  };
  for (const [k, [comp, col]] of Object.entries(usar)) ICON[k] = await icono(comp, col);
  const marcaOscura = await balon(HEX.blanco, 0.07, 1000, { left: 0, top: 500, width: 500, height: 500 });
  const marcaClara = await balon(HEX.azul, 0.06, 1000, { left: 0, top: 500, width: 500, height: 500 });

  const LOGO_B = path.join(IMG, "playmaker_logo_horizontal_blanco.png");
  const LOGO_N = path.join(IMG, "playmaker_logo_horizontal_navy.png");
  const ESCUDO = path.join(IMG, "escudo_fevochi_transparente.png");
  const ESC_R = 229 / 270;
  const PIE = "Playmaker para la Federación de Vóleibol de Chile  |  Propuesta 2027";

  // ---------------------------------------------------------------- layouts
  const marco = (oscuro) => [
    { image: { x: W - 2.5, y: 0, w: 2.5, h: 2.5, data: oscuro ? marcaOscura : marcaClara } },
    { image: { x: MX, y: 6.93, w: 1.0, h: 0.26, path: oscuro ? LOGO_B : LOGO_N } },
    { text: { text: PIE, options: { x: 1.85, y: 6.9, w: 8.5, h: 0.32, fontSize: 10, color: oscuro ? C.accent4 : C.accent3, margin: 0, valign: "middle" } } },
    { placeholder: { options: { name: "kicker", type: "body", x: MX, y: 0.5, w: 10.0, h: 0.34, fontSize: 13, bold: true, charSpacing: 3, color: oscuro ? C.accent5 : C.accent2, margin: 0, valign: "top" }, text: "" } },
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
  pres.defineSlideMaster({ title: "PORTADA", background: { color: C.text2 }, objects: [] });

  const nueva = (master, seccion, kicker, titulo) => {
    const s = pres.addSlide({ masterName: master, sectionTitle: seccion });
    if (kicker) s.addText(kicker, { placeholder: "kicker" });
    if (titulo) s.addText(titulo, { placeholder: "title" });
    return s;
  };
  const circulo = (s, x, y, d, fill, iconData, nombre) => {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, objectName: nombre });
    if (iconData) s.addImage({ data: iconData, x: x + d * 0.27, y: y + d * 0.27, w: d * 0.46, h: d * 0.46, objectName: nombre + " icono" });
  };
  const numero = (s, x, y, d, fill, n, nombre, colorTexto) => {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, objectName: nombre });
    s.addText(String(n), { x, y, w: d, h: d, align: "center", valign: "middle", fontFace: THEME.headFontFace, fontSize: 18, bold: true, italic: true, color: colorTexto || C.background1, margin: 0, isTextBox: true, objectName: nombre + " número" });
  };
  // Imagen contenida en una caja, centrada abajo, sin deformar.
  const medidas = {};
  const encajar = async (s, archivo, x, y, w, h, nombre, alinear = "bottom") => {
    if (!medidas[archivo]) medidas[archivo] = await sharp(archivo).metadata();
    const { width, height } = medidas[archivo];
    const r = Math.min(w / width, h / height);
    const iw = width * r, ih = height * r;
    s.addImage({ path: archivo, x: x + (w - iw) / 2, y: alinear === "bottom" ? y + h - ih : y + (h - ih) / 2, w: iw, h: ih, objectName: nombre });
  };
  const FONDO_ROJO = path.join(IMG, "fondo_cordillera.jpg");

  // ---------------------------------------------------------------- 1. portada
  pres.addSection({ title: "Apertura" });
  {
    const s = pres.addSlide({ masterName: "PORTADA", sectionTitle: "Apertura" });
    s.addImage({ path: FONDO_ROJO, x: 0, y: 0, w: W, h: 7.5, objectName: "Fondo cordillera" });
    if (HAY_DISENOS) {
      await encajar(s, dis("sinMangas", "_frente"), 6.95, 1.25, 3.4, 4.6, "Camiseta sin mangas");
      await encajar(s, dis("mangaCorta", "_frente"), 8.75, 1.55, 4.3, 5.1, "Camiseta manga corta");
    } else {
      s.addImage({ path: path.join(IMG, "maqueta_camiseta_blanca.png"), x: 7.05, y: 1.75, w: 2.62, h: 4.13, objectName: "Camiseta blanca" });
      s.addImage({ path: path.join(IMG, "maqueta_camiseta_azul.png"), x: 10.15, y: 1.75, w: 2.62, h: 4.13, objectName: "Camiseta azul" });
      s.addImage({ path: path.join(IMG, "maqueta_camiseta_roja.png"), x: 8.45, y: 1.2, w: 3.1, h: 4.89, objectName: "Camiseta roja" });
    }
    s.addImage({ path: LOGO_B, x: MX + 0.1, y: 0.62, w: 2.0, h: 0.52, objectName: "Logo Playmaker" });
    s.addShape(pres.shapes.LINE, { x: 2.95, y: 0.5, w: 0, h: 0.78, line: { color: HEX.blanco, width: 1 }, objectName: "Separador logos" });
    s.addImage({ path: ESCUDO, x: 3.25, y: 0.48, w: 0.95, h: 0.95 * ESC_R, objectName: "Escudo FEVOCHI" });
    s.addText("SELECCIONES NACIONALES DE VÓLEIBOL 2027", { x: MX + 0.1, y: 2.05, w: 6.3, h: 0.36, fontSize: 14, bold: true, charSpacing: 3, color: C.background1, margin: 0, isTextBox: true });
    s.addText("Vestir a Chile en cada cancha", { x: MX + 0.1, y: 2.5, w: 6.2, h: 2.05, fontFace: THEME.headFontFace, fontSize: 50, bold: true, italic: true, color: C.background1, margin: 0, valign: "top", isTextBox: true });
    s.addText("Indumentaria de juego, salida y entrenamiento para las selecciones de piso y playa, diseñada y fabricada en Chile por Playmaker.", { x: MX + 0.1, y: 4.7, w: 5.8, h: 1.0, fontSize: 18, color: C.background1, margin: 0, valign: "top", isTextBox: true });
    s.addText("Reunión de trabajo con la Federación de Vóleibol de Chile  |  9 de diciembre de 2026", { x: MX + 0.1, y: 6.6, w: 7.5, h: 0.4, fontSize: 12, color: C.background1, margin: 0, isTextBox: true });
    s.addNotes("Abrir con la idea central: Playmaker quiere vestir a Chile en cada cancha, con una colección propia de la selección y fabricada en Chile. El fondo y las camisetas usan la gráfica de la propuesta de juego: rojo, la cordillera, la bandera y detalles azules. Propuesta de trabajo, no una alianza vigente.");
  }

  // ---------------------------------------------------------------- 2. quiénes somos
  pres.addSection({ title: "Quiénes somos" });
  {
    const s = nueva("CLARO", "Quiénes somos", "QUIÉNES SOMOS", "Una marca chilena que vive el deporte");
    s.addText([
      { text: "Desde 2014 diseñamos y fabricamos indumentaria deportiva para clubes, colegios, asociaciones y equipos de todo Chile.", options: { fontSize: 20, color: C.text1, bold: true, breakLine: true } },
      { text: " ", options: { fontSize: 10, breakLine: true } },
      { text: "Cada prenda nace del deporte que se juega: su molde, su tela y su calce. Una camiseta de vóleibol no es una de fútbol con otro escudo.", options: { fontSize: 16, color: C.accent3, breakLine: true } },
      { text: " ", options: { fontSize: 10, breakLine: true } },
      { text: "Un club, una familia.", options: { fontSize: 20, italic: true, bold: true, color: C.accent2 } },
    ], { x: MX, y: 2.05, w: 5.6, h: 4.4, valign: "top", margin: 0, isTextBox: true, objectName: "Manifiesto" });
    const tiles = [
      ["2014", "Año de fundación", true], ["+100", "Instituciones vestidas", false],
      ["104", "Moldes en nuestro catálogo", false], ["8", "Líneas deportivas, del vóleibol al rugby", false],
    ];
    tiles.forEach(([n, t, oscuro], i) => {
      const x = 6.75 + (i % 2) * 3.05, y = 2.05 + Math.floor(i / 2) * 2.3;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 2.9, h: 2.1, rectRadius: 0.08, fill: { color: oscuro ? C.text2 : C.background2 }, line: { type: "none" }, objectName: "Cifra " + n });
      s.addText(n, { x: x + 0.3, y: y + 0.3, w: 2.4, h: 0.95, fontFace: THEME.headFontFace, fontSize: 54, bold: true, italic: true, color: oscuro ? C.background1 : C.accent1, margin: 0, valign: "middle", isTextBox: true });
      s.addText(t, { x: x + 0.3, y: y + 1.3, w: 2.4, h: 0.6, fontSize: 14, color: oscuro ? C.accent4 : C.text1, margin: 0, valign: "top", isTextBox: true });
    });
    s.addNotes("Fundación 2014 según el perfil corporativo de Playmaker; más de 100 instituciones según playmaker.cl. Los 104 moldes y las 8 líneas salen del catálogo vigente. Las cifras son de toda la marca, no solo de vóleibol.");
  }

  // ---------------------------------------------------------------- 3. taller
  {
    const s = nueva("OSCURO", "Quiénes somos", "HECHO EN CHILE", "Del diseño a la entrega, en nuestras manos");
    s.addText("Diseñamos, cortamos, imprimimos, sublimamos y estampamos en nuestro taller de Santiago, y coordinamos la confección hasta entregar cada prenda.", { x: MX, y: 1.85, w: 11.0, h: 0.75, fontSize: 18, color: C.accent4, margin: 0, valign: "top", isTextBox: true });
    const pasos = ["Diseño", "Corte", "Impresión", "Sublimación", "Confección", "Estampado", "Entrega"];
    const paso = CW / pasos.length, d = 0.78, yc = 2.95;
    s.addShape(pres.shapes.LINE, { x: MX + paso / 2, y: yc + d / 2, w: paso * (pasos.length - 1), h: 0, line: { color: HEX.celeste, width: 1.25 }, objectName: "Línea del proceso" });
    pasos.forEach((p, i) => {
      const cx = MX + paso * i + paso / 2;
      numero(s, cx - d / 2, yc, d, C.accent2, i + 1, "Paso " + p);
      s.addText(p, { x: cx - paso / 2, y: yc + d + 0.12, w: paso, h: 0.4, align: "center", fontSize: 15, bold: true, color: C.background1, margin: 0, isTextBox: true });
    });
    const cards = [
      [ICON.check, "Calidad controlada", "Revisamos cada etapa y medimos cada mes reprocesos y defectos, con metas para bajarlos."],
      [ICON.industria, "Producción local", "Plazos que dependen de nosotros, sin esperar importaciones ni contenedores."],
      [ICON.camion, "Respuesta rápida", "Reposiciones y pedidos adicionales con plazo definido en días hábiles."],
    ];
    const cw = (CW - 2 * 0.3) / 3;
    cards.forEach(([ic, t, d2], i) => {
      const x = MX + i * (cw + 0.3), y = 4.6;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: cw, h: 1.95, rectRadius: 0.08, fill: { color: C.background1, transparency: 92 }, line: { type: "none" }, objectName: "Beneficio " + t });
      circulo(s, x + 0.3, y + 0.3, 0.62, C.accent1, ic, "Ícono " + t);
      s.addText(t, { x: x + 1.1, y: y + 0.32, w: cw - 1.35, h: 0.55, fontSize: 18, bold: true, color: C.background1, margin: 0, valign: "middle", isTextBox: true });
      s.addText(d2, { x: x + 0.3, y: y + 1.05, w: cw - 0.6, h: 0.8, fontSize: 14, color: C.accent4, margin: 0, valign: "top", isTextBox: true });
    });
    s.addNotes("Corte, impresión, sublimación y estampado se hacen en nuestro taller; la confección la hacen talleres que coordinamos. El sistema de planificación registra cada etapa de cada pedido. Mensaje: la Federación trata con quien fabrica, no con un intermediario.");
  }

  // ---------------------------------------------------------------- 4. experiencia en vóleibol
  {
    const s = nueva("CLARO", "Quiénes somos", "EXPERIENCIA EN VÓLEIBOL", "Ya conocemos la cancha");
    const fotos = [
      ["foto_vina_del_mar.png", "Asociación de Vóleibol Viña del Mar", "Indumentaria en cancha para sus equipos."],
      ["foto_boston_college.png", "Boston College", "Alianza en series menores."],
      ["foto_rex_voley.png", "CD Rex Vóley", "Colección de juego y entrenamiento."],
    ];
    const fw = (CW - 2 * 0.3) / 3;
    fotos.forEach(([f, t, d2], i) => {
      const x = MX + i * (fw + 0.3);
      s.addImage({ path: path.join(IMG, f), x, y: 1.95, w: fw, h: 3.1, sizing: { type: "cover", w: fw, h: 3.1 }, objectName: "Foto " + t });
      s.addText(t, { x, y: 5.17, w: fw, h: 0.4, fontSize: 16, bold: true, color: C.text1, margin: 0, isTextBox: true });
      s.addText(d2, { x, y: 5.55, w: fw, h: 0.4, fontSize: 14, color: C.accent3, margin: 0, isTextBox: true });
    });
    s.addText("También tenemos alianzas con instituciones como Club Manquehue y Stade Français Rugby.", { x: MX, y: 6.15, w: CW, h: 0.45, fontSize: 15, italic: true, color: C.accent1, margin: 0, isTextBox: true });
    s.addNotes("Foto de la Asociación de Vóleibol Viña del Mar aportada por Playmaker. Boston College y CD Rex Vóley: imágenes y alianzas publicadas en playmaker.cl. Club Manquehue y Stade Français Rugby son alianzas institucionales, no clientes de vóleibol.");
  }

  // ---------------------------------------------------------------- 5. caso Copa Boston
  {
    const s = nueva("OSCURO", "Quiénes somos", "CASO COPA BOSTON 2026", "Un torneo con identidad propia");
    s.addText("Para la Copa Boston 2026 creamos una camiseta exclusiva, estuvimos en la cancha y contamos el torneo en redes.", { x: MX, y: 1.95, w: 4.4, h: 1.3, fontSize: 18, color: C.background1, margin: 0, valign: "top", isTextBox: true });
    const items = [
      [ICON.camiseta, "Diseño exclusivo", "La camiseta del torneo, creada para la ocasión."],
      [ICON.megafono, "Presencia en terreno", "Stand y atención durante todo el torneo."],
      [ICON.camara, "Contenido para redes", "Fotografía, video y entrevistas."],
    ];
    items.forEach(([ic, t, d2], i) => {
      const y = 3.45 + i * 1.08;
      circulo(s, MX, y, 0.66, C.accent2, ic, "Ícono " + t);
      s.addText(t, { x: MX + 0.88, y: y - 0.02, w: 3.6, h: 0.36, fontSize: 16, bold: true, color: C.background1, margin: 0, isTextBox: true });
      s.addText(d2, { x: MX + 0.88, y: y + 0.34, w: 3.6, h: 0.36, fontSize: 14, color: C.accent4, margin: 0, isTextBox: true });
    });
    s.addImage({ path: path.join(IMG, "copa_boston_camiseta.jpg"), x: 5.35, y: 1.95, w: 3.55, h: 4.65, sizing: { type: "cover", w: 3.55, h: 4.65 }, objectName: "Camiseta Copa Boston" });
    s.addImage({ path: path.join(IMG, "copa_boston_cancha.jpg"), x: 9.15, y: 1.95, w: 3.58, h: 2.2, sizing: { type: "cover", w: 3.58, h: 2.2 }, objectName: "Copa Boston en cancha" });
    s.addImage({ path: path.join(IMG, "copa_boston_redes.jpg"), x: 9.15, y: 4.4, w: 3.58, h: 2.2, sizing: { type: "cover", w: 3.58, h: 2.2 }, objectName: "Copa Boston en redes" });
    s.addNotes("Material de archivo de Playmaker y pieza de campaña de la Copa Boston. Es el modelo que proponemos para los torneos de la Federación: diseño propio, presencia en terreno y contenido. Las activaciones futuras quedan sujetas a coordinación, autorización y derechos de imagen.");
  }

  // ---------------------------------------------------------------- 6. la colección
  pres.addSection({ title: "La colección" });
  const tarjetasDiseno = async (s, items, anchos) => {
    const gap = 0.25, y = 1.9, h = 3.55;
    let x = MX;
    for (let i = 0; i < items.length; i++) {
      const [k, t, d2] = items[i], w = anchos[i];
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.06, fill: { color: C.background2 }, line: { type: "none" }, objectName: "Fondo " + t });
      await encajar(s, dis(k), x + 0.2, y + 0.2, w - 0.4, h - 0.4, "Diseño " + t, "middle");
      s.addText(t, { x, y: y + h + 0.12, w, h: 0.36, fontSize: 16, bold: true, color: C.text1, margin: 0, isTextBox: true });
      s.addText(d2, { x, y: y + h + 0.48, w, h: 0.62, fontSize: 13, color: C.accent3, margin: 0, valign: "top", isTextBox: true });
      x += w + gap;
    }
  };
  if (HAY_DISENOS) {
    {
      const s = nueva("CLARO", "La colección", "INDUMENTARIA DE JUEGO, PROPUESTA INICIAL", "Selecciones de piso: la cordillera en el pecho");
      const a = (CW - 2 * 0.25);
      await tarjetasDiseno(s, [
        ["mangaCorta", "Masculina de piso", "Camiseta manga corta, roja con la cordillera, bandera y detalles azules."],
        ["sinMangas", "Femenina de piso", "Camiseta sin mangas, cuello V y diagonal azul sobre el hombro."],
        ["calza", "Calza de juego", "Roja con paneles laterales azules y número en la pierna."],
      ], [a * 0.37, a * 0.37, a * 0.26]);
      s.addText("Frente y espalda con nombre y número. Propuesta inicial: el diseño final se ajusta con la Federación.", { x: MX, y: 6.3, w: CW, h: 0.35, fontSize: 12, italic: true, color: C.accent3, margin: 0, isTextBox: true });
      s.addNotes("Propuesta inicial de indumentaria de juego para las selecciones de piso. La gráfica es la misma en todas las prendas: base roja, la cordillera en el pecho, la bandera con CHI y detalles azules. Colores alternativos (azul y blanco) se desarrollan con la misma gráfica.");
    }
    {
      const s = nueva("CLARO", "La colección", "INDUMENTARIA DE JUEGO, PROPUESTA INICIAL", "Vóleibol playa: la misma identidad en la arena");
      const a = (CW - 2 * 0.25);
      await tarjetasDiseno(s, [
        ["musculosa", "Masculina de vóleibol playa", "Musculosa con espalda olímpica, nombre y número."],
        ["topFrente", "Femenina de vóleibol playa", "Top deportivo con número y bandera al frente."],
        ["topEspalda", "Espalda del top", "Espalda olímpica con la cordillera y la marca."],
      ], [a * 0.44, a * 0.28, a * 0.28]);
      s.addText("Rojo, azul y blanco, la cordillera y la bandera: la identidad de Chile en cada prenda.", { x: MX, y: 6.3, w: CW, h: 0.35, fontSize: 12, italic: true, color: C.accent3, margin: 0, isTextBox: true });
      s.addNotes("Propuesta inicial para vóleibol playa. El short masculino y el bikini femenino siguen la misma gráfica y se presentan en la etapa de diseño con la Federación.");
    }
  } else {
    const s = nueva("CLARO", "La colección", "LA COLECCIÓN DE LA SELECCIÓN", "Con la gráfica y los colores de Chile");
    const pz = [
      ["maqueta_camiseta_roja.png", "Juego, roja", 1.85],
      ["maqueta_camiseta_blanca.png", "Juego, blanca", 1.85],
      ["maqueta_camiseta_azul.png", "Juego, azul", 1.85],
      ["maqueta_buzo_azul.png", "Buzo de salida", 2.66],
    ];
    let x = MX;
    pz.forEach(([f, t, w], i) => {
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.95, w: w + 0.0, h: 3.55, rectRadius: 0.06, fill: { color: C.background2 }, line: { type: "none" }, objectName: "Fondo " + t });
      s.addImage({ path: path.join(IMG, f), x: x + 0.12, y: 2.1, w: w - 0.24, h: (w - 0.24) * (i < 3 ? 694 / 440 : 790 / 719), objectName: "Maqueta " + t });
      s.addText(t, { x, y: 5.6, w, h: 0.36, align: "center", fontSize: 14, bold: true, color: C.text1, margin: 0, isTextBox: true });
      x += w + 0.22;
    });
    const lineas = [
      ["Piso", "Camiseta, short y calza de juego."],
      ["Playa", "Camiseta, short y bikini de juego."],
      ["Salida", "Buzo completo, polera y short de presentación."],
      ["Entrenamiento", "Polera para todas las categorías."],
    ];
    const tx = 9.55, tw = W - MX - tx;
    lineas.forEach(([t, d2], i) => {
      const y = 1.95 + i * 0.92;
      s.addText(t.toUpperCase(), { x: tx, y, w: tw, h: 0.32, fontSize: 13, bold: true, charSpacing: 2, color: C.accent2, margin: 0, isTextBox: true });
      s.addText(d2, { x: tx, y: y + 0.32, w: tw, h: 0.55, fontSize: 15, color: C.text1, margin: 0, valign: "top", isTextBox: true });
    });
    s.addText("Maquetas referenciales. El diseño final se desarrolla con la Federación y se aprueba antes de producir.", { x: MX, y: 6.2, w: CW, h: 0.4, fontSize: 12, italic: true, color: C.accent3, margin: 0, isTextBox: true });
    s.addNotes("Las prendas y colores salen de la proyección de la Federación: camisetas rojas, azules y blancas para los adultos; roja y azul para las menores. El escudo va en el pecho y la marca Playmaker al otro lado. Diseño de la línea de piso y de playa sujeto a especificaciones y aprobación técnica.");
  }

  // ---------------------------------------------------------------- 7. rendimiento
  {
    const s = nueva("OSCURO", "La colección", "RENDIMIENTO", "Hecha para el deporte que juegas");
    const items = [
      [ICON.persona, "Calce femenino y masculino", "Moldes propios para cada calce, en tallas de XXS a XXXXL según el molde."],
      [ICON.playa, "Piso y playa", "Cortes y telas pensados para cada superficie y cada disciplina."],
      [ICON.gota, "Sublimación duradera", "El diseño no se despega, no se agrieta ni pierde color con el lavado."],
      [ICON.numero, "Nombre y número", "Cada jugadora y jugador registra su talla, nombre y número en línea."],
    ];
    const colW = 3.85;
    items.forEach(([ic, t, d2], i) => {
      const x = MX + (i % 2) * (colW + 0.35), y = 2.0 + Math.floor(i / 2) * 2.3;
      circulo(s, x, y, 0.8, C.accent2, ic, "Ícono " + t);
      s.addText(t, { x, y: y + 0.98, w: colW, h: 0.4, fontSize: 18, bold: true, color: C.background1, margin: 0, isTextBox: true });
      s.addText(d2, { x, y: y + 1.4, w: colW, h: 0.75, fontSize: 14, color: C.accent4, margin: 0, valign: "top", isTextBox: true });
    });
    s.addImage({ path: path.join(IMG, "foto_boston_college.png"), x: 8.95, y: 1.95, w: 3.78, h: 4.65, sizing: { type: "cover", w: 3.78, h: 4.65 }, objectName: "Foto en juego" });
    s.addNotes("Vóleibol femenino parte en XXS; las tallas exactas dependen de cada molde. La ficha de tallas en línea evita planillas y cadenas de mensajes: el pedido pasa a producción cuando todas las tallas están completas.");
  }

  // ---------------------------------------------------------------- 8. cómo trabajamos
  pres.addSection({ title: "Cómo trabajamos" });
  {
    const s = nueva("CLARO", "Cómo trabajamos", "CÓMO TRABAJAMOS", "Un partner que se hace cargo");
    const pasos = [
      ["Calendario", "Cada selección informa categorías, plantel y torneos 2027."],
      ["Diseño y muestra", "La Federación aprueba el diseño y la muestra física antes de producir."],
      ["Tallas en línea", "Cada selección carga tallas, nombres y números en su propio enlace."],
      ["Producción", "Fecha de entrega comprometida y seguimiento etapa por etapa."],
      ["Entrega", "Cada selección recibe su ropa antes de su torneo."],
    ];
    const pw = CW / pasos.length, d = 0.78, yc = 2.05;
    s.addShape(pres.shapes.LINE, { x: MX + d / 2, y: yc + d / 2, w: pw * (pasos.length - 1), h: 0, line: { color: HEX.celeste, width: 1.25 }, objectName: "Línea de pasos" });
    pasos.forEach(([t, d2], i) => {
      const x = MX + i * pw;
      numero(s, x, yc, d, C.accent1, i + 1, "Paso " + t);
      s.addText(t, { x, y: yc + d + 0.2, w: pw - 0.3, h: 0.4, fontSize: 17, bold: true, color: C.text1, margin: 0, isTextBox: true });
      s.addText(d2, { x, y: yc + d + 0.62, w: pw - 0.3, h: 1.2, fontSize: 14, color: C.accent3, margin: 0, valign: "top", isTextBox: true });
    });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MX, y: 5.25, w: CW, h: 1.2, rectRadius: 0.08, fill: { color: C.background2 }, line: { type: "none" }, objectName: "Una contraparte" });
    circulo(s, MX + 0.35, 5.5, 0.7, C.accent2, ICON.mano, "Ícono contraparte");
    s.addText([
      { text: "Una sola contraparte ", options: { bold: true, color: C.text1 } },
      { text: "para las cuatro selecciones y sus cuerpos técnicos: diseño, pedidos, entregas y postventa.", options: { color: C.text1 } },
    ], { x: MX + 1.35, y: 5.25, w: CW - 1.7, h: 1.2, fontSize: 17, margin: 0, valign: "middle", isTextBox: true });
    s.addNotes("Cinco pasos, iguales para cada selección. La Federación dirige: fija calendario y prioridades y aprueba imagen y alcance. Playmaker ejecuta: diseño, muestras, producción, distribución, reposición y postventa.");
  }

  // ---------------------------------------------------------------- 9. compromisos
  {
    const s = nueva("OSCURO", "Cómo trabajamos", "COMPROMISOS DE SERVICIO", "Plazos y calidad que se pueden medir");
    const stats = [
      ["30", "días hábiles como máximo, desde la aprobación de tallas hasta la entrega"],
      ["5 a 15", "días hábiles para reposiciones, según la cantidad de prendas"],
      ["100%", "de los diseños con muestra física aprobada antes de producir"],
    ];
    const sw = (CW - 2 * 0.4) / 3;
    stats.forEach(([n, t], i) => {
      const x = MX + i * (sw + 0.4);
      s.addText(n, { x, y: 2.0, w: sw, h: 1.3, fontFace: THEME.headFontFace, fontSize: 66, bold: true, italic: true, color: C.background1, margin: 0, valign: "bottom", isTextBox: true });
      s.addText(t, { x, y: 3.45, w: sw - 0.3, h: 0.95, fontSize: 16, color: C.accent4, margin: 0, valign: "top", isTextBox: true });
    });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MX, y: 4.85, w: CW, h: 1.6, rectRadius: 0.08, fill: { color: C.background1, transparency: 92 }, line: { type: "none" }, objectName: "Garantía e indicadores" });
    circulo(s, MX + 0.35, 5.3, 0.7, C.accent2, ICON.medalla, "Ícono garantía");
    s.addText([
      { text: "Garantía de fabricación: ", options: { bold: true, color: C.background1 } },
      { text: "reponemos sin costo las prendas con defectos de fabricación.", options: { color: C.background1, breakLine: true } },
      { text: "Indicadores para la Federación: entregas a tiempo, reposiciones, incidencias y satisfacción.", options: { color: C.accent4 } },
    ], { x: MX + 1.35, y: 4.85, w: CW - 1.7, h: 1.6, fontSize: 16, margin: 0, valign: "middle", paraSpaceAfter: 6, isTextBox: true });
    s.addNotes("El plazo de 30 días hábiles es la referencia de Playmaker y se confirma según la temporada y la carga de producción. Reposiciones: 5 días hábiles hasta 10 prendas, 10 días entre 11 y 20, y 15 días sobre 20. La garantía cubre defectos informados dentro de 30 días desde la entrega. Capacidad, plazos y niveles de servicio se validan antes del acuerdo.");
  }

  // ---------------------------------------------------------------- 10. alianza
  {
    const s = nueva("CLARO", "Cómo trabajamos", "MÁS QUE INDUMENTARIA", "Una alianza que suma visibilidad y recursos");
    const cards = [
      [ICON.megafono, "Activación en torneos", "Stand, fotografía, video y entrevistas en los torneos que defina la Federación."],
      [ICON.camara, "Comunidad y redes", "Lanzamiento de la camiseta y contenidos de las selecciones para redes sociales."],
      [ICON.bolsa, "Línea oficial para hinchas", "Venta autorizada de la colección, con un royalty para la Federación sobre cada venta."],
    ];
    const cw = (CW - 2 * 0.3) / 3;
    cards.forEach(([ic, t, d2], i) => {
      const x = MX + i * (cw + 0.3), y = 2.0;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: cw, h: 3.35, rectRadius: 0.08, fill: { color: C.background2 }, line: { type: "none" }, objectName: "Tarjeta " + t });
      circulo(s, x + 0.35, y + 0.4, 0.85, i === 2 ? C.accent2 : C.accent1, ic, "Ícono " + t);
      s.addText(t, { x: x + 0.35, y: y + 1.45, w: cw - 0.7, h: 0.45, fontSize: 19, bold: true, color: C.text1, margin: 0, isTextBox: true });
      s.addText(d2, { x: x + 0.35, y: y + 1.95, w: cw - 0.7, h: 1.2, fontSize: 15, color: C.accent3, margin: 0, valign: "top", isTextBox: true });
    });
    s.addText([
      { text: "Royalty: ", options: { bold: true, color: C.accent2 } },
      { text: "un porcentaje acordado sobre las ventas autorizadas de la línea oficial, con reportes de venta y liquidación periódica.", options: { color: C.text1 } },
    ], { x: MX, y: 5.65, w: CW, h: 0.7, fontSize: 16, margin: 0, valign: "middle", isTextBox: true });
    s.addNotes("Modelo de servicio propuesto. Tasa, base de cálculo, derechos, frecuencia de pago y alcance de las activaciones se acuerdan con la Federación, respetando sus convenios vigentes. No se propone un porcentaje ni exclusividad en esta reunión.");
  }

  // ---------------------------------------------------------------- 11. propuesta económica
  pres.addSection({ title: "Propuesta" });
  {
    const s = nueva("CLARO", "Propuesta", "PROPUESTA 2027", "Las cuatro selecciones vestidas en 2027");
    const cifras = [[miles(V.prendas), "prendas"], ["4", "selecciones y 3 cuerpos técnicos"], [String(V.personas), "deportistas y técnicos"]];
    cifras.forEach(([n, t], i) => {
      const x = MX + i * 2.35;
      s.addText(n, { x, y: 1.9, w: 2.2, h: 0.65, fontFace: THEME.headFontFace, fontSize: 32, bold: true, italic: true, color: C.accent1, margin: 0, valign: "bottom", isTextBox: true });
      s.addText(t, { x, y: 2.55, w: 2.2, h: 0.55, fontSize: 13, color: C.accent3, margin: 0, valign: "top", isTextBox: true });
    });
    const bloques = [
      [C.accent2, "Equipos adultos en canje", "Las cuatro selecciones adultas se visten sin costo para la Federación.", millones(V.canje) + " a precio público"],
      [C.accent1, "Menores y cuerpos técnicos a precio federación", "15% de descuento sobre el precio público general.", millones(V.federacion) + " con IVA"],
    ];
    bloques.forEach(([col, t, d2, v], i) => {
      const y = 3.35 + i * 1.6;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MX, y, w: 6.7, h: 1.4, rectRadius: 0.08, fill: { color: C.background2 }, line: { type: "none" }, objectName: "Modelo " + t });
      s.addShape(pres.shapes.OVAL, { x: MX + 0.3, y: y + 0.3, w: 0.32, h: 0.32, fill: { color: col }, line: { type: "none" }, objectName: "Marca " + t });
      s.addText(t, { x: MX + 0.8, y: y + 0.2, w: 5.7, h: 0.45, fontSize: 17, bold: true, color: C.text1, margin: 0, valign: "middle", isTextBox: true });
      s.addText(d2, { x: MX + 0.8, y: y + 0.62, w: 3.6, h: 0.65, fontSize: 14, color: C.accent3, margin: 0, valign: "top", isTextBox: true });
      s.addText(v, { x: MX + 4.4, y: y + 0.62, w: 2.1, h: 0.65, fontSize: 15, bold: true, color: col, margin: 0, valign: "top", align: "right", isTextBox: true });
    });
    s.addText("Valor de la indumentaria 2027: " + millones(V.valorTotal), { x: 7.75, y: 1.95, w: 4.98, h: 0.45, fontSize: 16, bold: true, color: C.text1, margin: 0, align: "center", isTextBox: true });
    s.addChart(pres.charts.DOUGHNUT, [{
      name: "Valor 2027",
      labels: ["Aporte Playmaker", "Pago de la Federación"],
      values: [Math.round(V.beneficio / 1e5) / 10, Math.round(V.federacion / 1e5) / 10],
    }], {
      x: 7.75, y: 2.4, w: 4.98, h: 3.95, holeSize: 62, chartColors: [HEX.rojo, HEX.azul],
      showPercent: true, showValue: false, showLegend: true, legendPos: "b", legendFontSize: 13, legendFontFace: "+mn-lt", legendColor: HEX.texto,
      dataLabelColor: HEX.blanco, dataLabelFontSize: 14, dataLabelFontFace: "+mn-lt", dataLabelFontBold: true, showTitle: false,
      objectName: "Gráfico aporte y pago",
    });
    s.addText([
      { text: millones(V.beneficio), options: { fontSize: 18, bold: true, color: C.accent2, breakLine: true } },
      { text: "de aporte Playmaker", options: { fontSize: 12, color: C.accent3 } },
    ], { x: 8.95, y: 3.65, w: 2.58, h: 0.85, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "Centro del gráfico" });
    s.addText("Valores en pesos con IVA incluido, según la proyección de cantidades de la Federación. El aporte suma el canje y el descuento. Detalle por selección en el anexo.", { x: MX, y: 6.4, w: CW, h: 0.4, fontSize: 11, italic: true, color: C.accent3, margin: 0, isTextBox: true });
    s.addNotes("Modelo mixto de la valorización del 23 de noviembre: canje para los adultos de las cuatro selecciones y compra a precio federación, con 15% de descuento, para menores y cuerpos técnicos. Compra federación: " + pesos(V.federacion) + " con IVA (" + pesos(41200571) + " neto). Canje a precio público: " + pesos(V.canje) + ". Aporte total: " + pesos(V.beneficio) + ". Las cantidades, colores y diseños se confirman con la Federación antes de producir y el valor final se ajusta a lo confirmado.");
  }

  // ---------------------------------------------------------------- 12. cierre
  {
    const s = pres.addSlide({ masterName: "PORTADA", sectionTitle: "Propuesta" });
    s.addImage({ path: FONDO_ROJO, x: 0, y: 0, w: W, h: 7.5, objectName: "Fondo cordillera" });
    s.addText("PRÓXIMOS PASOS", { x: MX + 0.1, y: 0.75, w: 6.0, h: 0.36, fontSize: 14, bold: true, charSpacing: 3, color: C.background1, margin: 0, isTextBox: true });
    s.addText("Juguemos juntos por Chile", { x: MX + 0.1, y: 1.2, w: 7.0, h: 1.75, fontFace: THEME.headFontFace, fontSize: 50, bold: true, italic: true, color: C.background1, margin: 0, valign: "top", isTextBox: true });
    const pasos = [
      "Validar cantidades, colores y calendario 2027 de cada selección.",
      "Desarrollar el diseño de la colección y sus muestras.",
      "Firmar el acuerdo y producir para el primer torneo de 2027.",
    ];
    pasos.forEach((t, i) => {
      const y = 3.3 + i * 0.92;
      numero(s, MX + 0.1, y, 0.62, C.background1, i + 1, "Próximo paso " + (i + 1), C.accent2);
      s.addText(t, { x: MX + 0.95, y, w: 5.9, h: 0.62, fontSize: 17, color: C.background1, margin: 0, valign: "middle", isTextBox: true });
    });
    s.addImage({ path: ESCUDO, x: 8.95, y: 1.35, w: 2.75, h: 2.75 * ESC_R, objectName: "Escudo FEVOCHI" });
    s.addImage({ path: LOGO_B, x: 9.18, y: 4.15, w: 2.3, h: 0.6, objectName: "Logo Playmaker" });
    s.addText([
      { text: "Sean Duarte, CEO Playmaker", options: { bold: true, color: C.background1, breakLine: true } },
      { text: "+56 9 3928 3323  |  sduarte@playmaker.cl  |  playmaker.cl", options: { color: C.background1 } },
    ], { x: MX + 0.1, y: 6.35, w: 8.0, h: 0.75, fontSize: 13, margin: 0, valign: "top", isTextBox: true });
    s.addNotes("Cerrar pidiendo el siguiente paso concreto: una reunión de trabajo para validar cantidades, colores y calendario de cada selección, compatible con los convenios vigentes de la Federación.");
  }

  // ---------------------------------------------------------------- 13. anexo
  pres.addSection({ title: "Anexo" });
  {
    const s = nueva("CLARO", "Anexo", "ANEXO", "Valorización por selección");
    const th = (t, al) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 }, align: al || "left", fontSize: 13 } });
    const filas = [[th("Selección"), th("Personas", "right"), th("Prendas", "right"), th("Canje, a precio público", "right"), th("Compra a precio federación", "right")]];
    V.selecciones.forEach(([n, p, u, c, f]) => {
      filas.push([
        { text: n, options: { color: C.text1 } },
        { text: miles(p), options: { align: "right", color: C.text1 } },
        { text: miles(u), options: { align: "right", color: C.text1 } },
        { text: c ? pesos(c) : "-", options: { align: "right", color: C.text1 } },
        { text: pesos(f), options: { align: "right", color: C.text1 } },
      ]);
    });
    const tot = (t, al) => ({ text: t, options: { bold: true, color: C.text1, fill: { color: C.background2 }, align: al || "right" } });
    filas.push([tot("Total", "left"), tot(miles(V.personas)), tot(miles(V.prendas)), tot(pesos(V.canje)), tot(pesos(V.federacion))]);
    s.addTable(filas, {
      x: MX, y: 1.95, w: CW, colW: [4.13, 1.5, 1.5, 2.5, 2.5], rowH: 0.5, fontSize: 14, fontFace: THEME.bodyFontFace,
      border: { type: "solid", pt: 0.75, color: "D5DAE8" }, valign: "middle", margin: [0.04, 0.12, 0.04, 0.12], objectName: "Tabla por selección",
    });
    s.addText([
      { text: "Valores en pesos chilenos con IVA incluido. El canje cubre a los equipos adultos y se valoriza a precio público general; las categorías menores y los cuerpos técnicos se facturan a precio federación, con 15% de descuento.", options: { breakLine: true } },
      { text: "Las cantidades corresponden a la proyección de la Federación. Cantidades, colores y diseños se confirman antes de producir y el valor final se ajusta a lo confirmado." },
    ], { x: MX, y: 5.65, w: CW, h: 0.95, fontSize: 12, color: C.accent3, margin: 0, valign: "top", paraSpaceAfter: 4, isTextBox: true });
    s.addNotes("Lámina de respaldo para preguntas. Precio por prenda y detalle por categoría en Propuesta_Valorizacion_FEVOCHI_2027.pdf.");
  }

  await pres.writeFile({ fileName: SALIDA });
  await applyTheme(SALIDA, THEME);
  console.log(SALIDA);
}

main().catch((e) => { console.error(e); process.exit(1); });
