// Presentación comercial para la Federación de Vóleibol de Chile (FEVOCHI), 2027.
//
// Hilo: misión y visión de Playmaker, el desafío de identidad de la Federación, nuestra
// experiencia y cómo lo resolvemos, la primera propuesta gráfica (la que se lleva en físico),
// el equipo detrás de las prendas, y al final los datos: canje de los equipos adultos y
// compra de series menores y cuerpos técnicos.
// Gráfica de la selección y la federación: rojo con la cordillera, azul y blanco, escudo FEVOCHI.
//
// Uso:
//   python3 propuestas/fevochi-2027/presentacion/preparar_recursos.py
//   NODE_PATH=<carpeta con pptxgenjs, react-icons, react, react-dom y sharp>/node_modules \
//     node propuestas/fevochi-2027/presentacion/generar_presentacion.js
// Crea propuestas/fevochi-2027/Presentacion_Comercial_FEVOCHI_2027.pptx.
// Los diseños de juego van en img/disenos_originales/ con los nombres de `disenos` (abajo).

const fs = require("fs");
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
  prendas: 3114, personas: 310, canje: 22848800, federacion: 44928380, federacionNeto: 37754941, descuento: 0.15,
  publicoCompras: 53412800, // lo que se compra (series menores y cuerpos técnicos), a precio público
  canjeFilas: [ // selección adulta, jugadores, prendas, valor a precio público
    ["Masculina de piso", 25, 325, 7742500],
    ["Femenina de piso", 25, 325, 7817500],
    ["Masculina de vóleibol playa", 12, 156, 3644400],
    ["Femenina de vóleibol playa", 12, 156, 3644400],
  ],
  compraFilas: [ // grupo, categorías, personas, prendas, valor a precio federación
    ["Masculina de piso", "U15, U17, U19 y U21", 80, 720, 15087600],
    ["Femenina de piso", "U15, U17, U19 y U21", 80, 720, 15223600],
    ["Masculina de vóleibol playa", "Menores y juveniles", 24, 216, 4444680],
    ["Femenina de vóleibol playa", "Menores y juveniles", 24, 216, 4444680],
    ["Cuerpos técnicos", "Piso y playa", 28, 280, 5727820],
  ],
  precios: [ // prenda, precio público, descuento federación
    ["Camiseta de juego piso", 24900, 0.15], ["Short de juego piso", 17900, 0.15], ["Calza de juego piso", 18900, 0.15],
    ["Camiseta de juego playa", 21900, 0.15], ["Short de juego playa", 18900, 0.15], ["Top de juego playa", 23900, 0.15],
    ["Bikini de juego playa", 16900, 0.15], ["Buzo completo (polerón y pantalón)", 52900, 0.15],
    ["Polera de entrenamiento", 18900, 0.2], ["Polera de presentación", 23900, 0.15],
    ["Short de presentación", 20900, 0.15], ["Short o calza de presentación", 20900, 0.15],
  ],
};
V.beneficio = V.canje + (V.publicoCompras - V.federacion);
const suma = (filas, i) => filas.reduce((a, f) => a + f[i], 0);
if (suma(V.canjeFilas, 3) !== V.canje || suma(V.compraFilas, 4) !== V.federacion ||
    suma(V.canjeFilas, 2) + suma(V.compraFilas, 3) !== V.prendas) throw new Error("Las cifras de la valorización no cuadran");

// Diseños de juego propuestos (preparar_recursos.py los deja sin fondo en img/disenos/).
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
  const { data, info } = await sharp(Buffer.from(svg)).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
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
    camiseta: fa.FaShirt, tecnico: fa.FaClipboardUser, capas: fa.FaLayerGroup, camara: fa.FaCamera,
    cordillera: fa.FaMountain, grupo: fa.FaPeopleGroup, mano: fa.FaHandshake, mision: fa.FaBullseye, vision: fa.FaEye,
    megafono: fa.FaBullhorn, regla: fa.FaPenRuler, fuego: fa.FaFire, check: fa.FaClipboardCheck, camion: fa.FaTruckFast,
    mapa: fa.FaMapLocationDot, bandera: fa.FaFlag,
  };
  for (const [k, comp] of Object.entries(usar)) ICON[k] = await icono(comp, HEX.blanco);
  const marcaOscura = await balon(HEX.blanco, 0.07, 1000, { left: 0, top: 500, width: 500, height: 500 });
  const marcaClara = await balon(HEX.azul, 0.06, 1000, { left: 0, top: 500, width: 500, height: 500 });

  const LOGO_B = path.join(IMG, "playmaker_logo_horizontal_blanco.png");
  const LOGO_N = path.join(IMG, "playmaker_logo_horizontal_navy.png");
  const ESCUDO = path.join(IMG, "escudo_fevochi_transparente.png");
  const ESC_R = 229 / 270;
  const FONDO_ROJO = path.join(IMG, "fondo_cordillera.jpg");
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
  pres.defineSlideMaster({ title: "ROJO", background: { color: C.accent2 }, objects: [{ image: { x: 0, y: 0, w: W, h: 7.5, path: FONDO_ROJO } }] });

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
  const numero = (s, x, y, d, fill, n, nombre, colorTexto, tam) => {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, objectName: nombre });
    texto(s, String(n), { x, y, w: d, h: d, align: "center", valign: "middle", fontFace: THEME.headFontFace, fontSize: tam || 18, bold: true, italic: true, color: colorTexto || C.background1, objectName: nombre + " número" });
  };
  const tarjeta = (s, x, y, w, h, fill, nombre, transp) =>
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: transp ? { color: fill, transparency: transp } : { color: fill }, line: { type: "none" }, objectName: nombre });
  const medidas = {};
  const encajar = async (s, archivo, x, y, w, h, nombre, alinear = "bottom") => {
    if (!medidas[archivo]) medidas[archivo] = await sharp(archivo).metadata();
    const { width, height } = medidas[archivo];
    const r = Math.min(w / width, h / height);
    const iw = width * r, ih = height * r;
    s.addImage({ path: archivo, x: x + (w - iw) / 2, y: alinear === "bottom" ? y + h - ih : y + (h - ih) / 2, w: iw, h: ih, objectName: nombre });
  };
  const maquetas = (s, x0, y0, escala) => {
    const w = 2.62 * escala, h = 4.13 * escala, w2 = 3.1 * escala, h2 = 4.89 * escala;
    s.addImage({ path: path.join(IMG, "maqueta_camiseta_blanca.png"), x: x0, y: y0 + 0.55 * escala, w, h, objectName: "Maqueta blanca" });
    s.addImage({ path: path.join(IMG, "maqueta_camiseta_azul.png"), x: x0 + 3.1 * escala, y: y0 + 0.55 * escala, w, h, objectName: "Maqueta azul" });
    s.addImage({ path: path.join(IMG, "maqueta_camiseta_roja.png"), x: x0 + 1.4 * escala, y: y0, w: w2, h: h2, objectName: "Maqueta roja" });
  };
  // Tabla con encabezado azul noche y fila de total.
  const tabla = (s, encabezado, filas, total, opts) => {
    const th = (t, i) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 }, align: i === 0 ? "left" : "right", fontSize: 13 } });
    const td = (t, i) => ({ text: t, options: { color: C.text1, align: i === 0 ? "left" : "right" } });
    const tt = (t, i) => ({ text: t, options: { bold: true, color: C.text1, fill: { color: C.background2 }, align: i === 0 ? "left" : "right" } });
    const rows = [encabezado.map(th), ...filas.map((f) => f.map(td))];
    if (total) rows.push(total.map(tt));
    s.addTable(rows, Object.assign({ fontSize: 14, fontFace: THEME.bodyFontFace, border: { type: "solid", pt: 0.75, color: "D5DAE8" }, valign: "middle", margin: [0.04, 0.12, 0.04, 0.12] }, opts));
  };

  // ================================================================ 1. portada
  pres.addSection({ title: "Apertura" });
  {
    const s = pres.addSlide({ masterName: "ROJO", sectionTitle: "Apertura" });
    if (HAY_DISENOS) {
      await encajar(s, dis("sinMangas", "_frente_sombra"), 6.85, 1.1, 3.7, 4.95, "Camiseta sin mangas");
      await encajar(s, dis("mangaCorta", "_frente_sombra"), 8.6, 1.45, 4.6, 5.45, "Camiseta manga corta");
    } else {
      maquetas(s, 7.05, 1.2, 1);
    }
    s.addImage({ path: LOGO_B, x: MX + 0.1, y: 0.62, w: 2.0, h: 0.52, objectName: "Logo Playmaker" });
    s.addShape(pres.shapes.LINE, { x: 2.95, y: 0.5, w: 0, h: 0.78, line: { color: HEX.blanco, width: 1 }, objectName: "Separador logos" });
    s.addImage({ path: ESCUDO, x: 3.25, y: 0.48, w: 0.95, h: 0.95 * ESC_R, objectName: "Escudo FEVOCHI" });
    texto(s, "SELECCIONES NACIONALES DE VÓLEIBOL 2027", { x: MX + 0.1, y: 2.05, w: 6.3, h: 0.36, fontSize: 14, bold: true, charSpacing: 3, color: C.background1 });
    texto(s, "Vestir a Chile en cada cancha", { x: MX + 0.1, y: 2.5, w: 6.2, h: 2.05, fontFace: THEME.headFontFace, fontSize: 50, bold: true, italic: true, color: C.background1 });
    texto(s, "Indumentaria de juego, salida y entrenamiento para las selecciones de piso y playa, diseñada y fabricada en Chile por Playmaker.", { x: MX + 0.1, y: 4.7, w: 5.8, h: 1.0, fontSize: 18, color: C.background1 });
    texto(s, "Reunión de trabajo con la Federación de Vóleibol de Chile  |  9 de diciembre de 2026", { x: MX + 0.1, y: 6.6, w: 7.5, h: 0.4, fontSize: 12, color: C.background1 });
    s.addNotes("Abrir con la idea central: Playmaker quiere vestir a Chile en cada cancha, con una colección propia de la selección, creada para este momento y fabricada en Chile. Propuesta de trabajo, no una alianza vigente.");
  }

  // ================================================================ 2. misión y visión
  pres.addSection({ title: "Quiénes somos" });
  {
    const s = nueva("CLARO", "Quiénes somos", "QUIÉNES SOMOS", "Una marca chilena hecha para el deporte");
    const bloques = [
      [C.accent2, ICON.mision, "Misión", "Diseñar y fabricar en Chile indumentaria deportiva con identidad, pensada para el deporte que cada equipo juega, y acompañarlo desde el primer diseño hasta la última entrega."],
      [C.accent1, ICON.vision, "Visión", "Ser la marca chilena que viste al deporte nacional: en cada rama, en cada región y en cada selección que represente a Chile."],
    ];
    const bw = (CW - 0.3) / 2;
    bloques.forEach(([col, ic, t, d], i) => {
      const x = MX + i * (bw + 0.3);
      tarjeta(s, x, 1.9, bw, 2.75, C.background2, t);
      circulo(s, x + 0.35, 2.2, 0.75, col, ic, "Ícono " + t);
      texto(s, t.toUpperCase(), { x: x + 1.3, y: 2.2, w: bw - 1.6, h: 0.75, fontSize: 20, bold: true, charSpacing: 3, color: col, valign: "middle" });
      texto(s, d, { x: x + 0.35, y: 3.15, w: bw - 0.7, h: 1.4, fontSize: 18, color: C.text1 });
    });
    const cifras = [["2014", "año de fundación"], ["+100", "instituciones vestidas"], ["104", "moldes en catálogo"], ["8", "líneas deportivas"]];
    const cw = CW / 4;
    cifras.forEach(([n, t], i) => {
      const x = MX + i * cw;
      texto(s, n, { x, y: 4.95, w: cw - 0.2, h: 0.85, fontFace: THEME.headFontFace, fontSize: 44, bold: true, italic: true, color: C.accent1, valign: "bottom" });
      texto(s, t, { x, y: 5.85, w: cw - 0.2, h: 0.4, fontSize: 15, color: C.accent3 });
    });
    texto(s, "Un club, una familia.", { x: MX, y: 6.3, w: 6, h: 0.4, fontSize: 16, bold: true, italic: true, color: C.accent2 });
    s.addNotes("Misión y visión redactadas para esta presentación: confirmar o reemplazar por las oficiales de Playmaker. Fundación 2014 según el perfil corporativo; más de 100 instituciones según playmaker.cl; 104 moldes y 8 líneas del catálogo vigente.");
  }

  // ================================================================ 3. el desafío
  pres.addSection({ title: "El desafío" });
  {
    const s = nueva("OSCURO", "El desafío", "EL DESAFÍO DE LA FEDERACIÓN", "Una selección que aún no viste su identidad");
    texto(s, "La camiseta es lo primero que se ve de una selección. Hoy la indumentaria no cuenta una misma historia entre jugadores, jugadoras y cuerpos técnicos.", { x: MX, y: 1.85, w: 11.2, h: 0.8, fontSize: 18, color: C.accent4 });
    const dolores = [
      [ICON.camiseta, "Jugadores y jugadoras", "Camisetas que no dicen quiénes son ni a quién representan."],
      [ICON.tecnico, "Cuerpos técnicos", "Entrenadores y staff vestidos distinto a su propio equipo."],
      [ICON.capas, "Disciplinas y categorías", "Piso, playa, adultos y menores sin una línea gráfica común."],
      [ICON.camara, "Imagen pública", "En torneos, fotos y redes, la selección no se reconoce a primera vista."],
    ];
    const cw = (CW - 3 * 0.25) / 4;
    dolores.forEach(([ic, t, d], i) => {
      const x = MX + i * (cw + 0.25), y = 2.95;
      tarjeta(s, x, y, cw, 3.4, C.background1, "Desafío " + t, 92);
      circulo(s, x + 0.3, y + 0.35, 0.75, C.accent2, ic, "Ícono " + t);
      texto(s, t, { x: x + 0.3, y: y + 1.35, w: cw - 0.6, h: 0.75, fontSize: 18, bold: true, color: C.background1 });
      texto(s, d, { x: x + 0.3, y: y + 2.1, w: cw - 0.6, h: 1.15, fontSize: 15, color: C.accent4 });
    });
    s.addNotes("Plantear el problema desde la identidad, no desde el precio. Validar con la Federación cómo viven hoy este tema: qué usan las selecciones, quién las viste y qué les gustaría proyectar.");
  }

  // ================================================================ 4. experiencia
  pres.addSection({ title: "Experiencia y solución" });
  {
    const s = nueva("CLARO", "Experiencia y solución", "NUESTRA EXPERIENCIA EN VÓLEIBOL", "Ya conocemos la cancha");
    const fotos = [
      ["foto_vina_del_mar.png", "Asociación de Vóleibol Viña del Mar", "Indumentaria en cancha para sus equipos."],
      ["foto_boston_college.png", "Boston College", "Alianza en series menores."],
      ["foto_rex_voley.png", "CD Rex Vóley", "Colección de juego y entrenamiento."],
    ];
    const fw = (CW - 2 * 0.3) / 3;
    fotos.forEach(([f, t, d], i) => {
      const x = MX + i * (fw + 0.3);
      s.addImage({ path: path.join(IMG, f), x, y: 1.95, w: fw, h: 3.1, sizing: { type: "cover", w: fw, h: 3.1 }, objectName: "Foto " + t });
      texto(s, t, { x, y: 5.17, w: fw, h: 0.4, fontSize: 16, bold: true, color: C.text1 });
      texto(s, d, { x, y: 5.55, w: fw, h: 0.4, fontSize: 14, color: C.accent3 });
    });
    texto(s, "También tenemos alianzas con instituciones como Club Manquehue y Stade Français Rugby.", { x: MX, y: 6.15, w: CW, h: 0.45, fontSize: 15, italic: true, color: C.accent1 });
    s.addNotes("Foto de la Asociación de Vóleibol Viña del Mar aportada por Playmaker. Boston College y CD Rex Vóley: imágenes y alianzas publicadas en playmaker.cl. Club Manquehue y Stade Français Rugby son alianzas institucionales, no clientes de vóleibol.");
  }

  // ================================================================ 5. caso Copa Boston
  {
    const s = nueva("OSCURO", "Experiencia y solución", "CASO COPA BOSTON 2026", "Creamos identidad, no solo camisetas");
    texto(s, "Para la Copa Boston 2026 diseñamos una camiseta exclusiva, estuvimos en la cancha y contamos el torneo en redes.", { x: MX, y: 1.95, w: 4.4, h: 1.3, fontSize: 18, color: C.background1 });
    const items = [
      [ICON.camiseta, "Diseño exclusivo", "La camiseta del torneo, creada para la ocasión."],
      [ICON.megafono, "Presencia en terreno", "Stand y atención durante todo el torneo."],
      [ICON.camara, "Contenido para redes", "Fotografía, video y entrevistas."],
    ];
    items.forEach(([ic, t, d], i) => {
      const y = 3.45 + i * 1.08;
      circulo(s, MX, y, 0.66, C.accent2, ic, "Ícono " + t);
      texto(s, t, { x: MX + 0.88, y: y - 0.02, w: 3.6, h: 0.36, fontSize: 16, bold: true, color: C.background1 });
      texto(s, d, { x: MX + 0.88, y: y + 0.34, w: 3.6, h: 0.36, fontSize: 14, color: C.accent4 });
    });
    s.addImage({ path: path.join(IMG, "copa_boston_camiseta.jpg"), x: 5.35, y: 1.95, w: 3.55, h: 4.65, sizing: { type: "cover", w: 3.55, h: 4.65 }, objectName: "Camiseta Copa Boston" });
    s.addImage({ path: path.join(IMG, "copa_boston_cancha.jpg"), x: 9.15, y: 1.95, w: 3.58, h: 2.2, sizing: { type: "cover", w: 3.58, h: 2.2 }, objectName: "Copa Boston en cancha" });
    s.addImage({ path: path.join(IMG, "copa_boston_redes.jpg"), x: 9.15, y: 4.4, w: 3.58, h: 2.2, sizing: { type: "cover", w: 3.58, h: 2.2 }, objectName: "Copa Boston en redes" });
    s.addNotes("Material de archivo de Playmaker y pieza de campaña de la Copa Boston. Es el mismo enfoque que proponemos para la selección: una identidad propia, en la cancha y en redes. Las activaciones futuras quedan sujetas a coordinación, autorización y derechos de imagen.");
  }

  // ================================================================ 6. cómo lo resolvemos
  {
    const s = nueva("CLARO", "Experiencia y solución", "CÓMO LO RESOLVEMOS", "Una identidad para toda la selección");
    const sol = [
      [ICON.cordillera, C.accent2, "Una línea gráfica propia", "La cordillera, la bandera y los colores de Chile en cada prenda."],
      [ICON.grupo, C.accent1, "Todas las selecciones", "Piso y playa, adultos y menores: el mismo diseño, adaptado a cada molde y calce."],
      [ICON.tecnico, C.accent1, "El cuerpo técnico, parte del equipo", "Buzo, poleras y shorts con la misma identidad que sus jugadores."],
      [ICON.mano, C.accent2, "Un solo partner", "Diseño, muestras, producción y reposición con una sola contraparte."],
    ];
    const cw = (CW - 3 * 0.25) / 4;
    sol.forEach(([ic, col, t, d], i) => {
      const x = MX + i * (cw + 0.25), y = 1.9;
      tarjeta(s, x, y, cw, 3.25, C.background2, "Solución " + t);
      circulo(s, x + 0.3, y + 0.32, 0.75, col, ic, "Ícono " + t);
      texto(s, t, { x: x + 0.3, y: y + 1.27, w: cw - 0.6, h: 0.75, fontSize: 17, bold: true, color: C.text1 });
      texto(s, d, { x: x + 0.3, y: y + 2.02, w: cw - 0.6, h: 1.1, fontSize: 14, color: C.accent3 });
    });
    const comp = [["100%", "de los diseños con muestra física aprobada por la Federación antes de producir"], ["30", "días hábiles como máximo, desde la aprobación de tallas hasta la entrega"], ["5 a 15", "días hábiles para reposiciones, según la cantidad de prendas"]];
    const kw = CW / 3;
    comp.forEach(([n, t], i) => {
      const x = MX + i * kw;
      texto(s, n, { x, y: 5.4, w: 1.75, h: 0.75, fontFace: THEME.headFontFace, fontSize: 32, bold: true, italic: true, color: C.accent2, valign: "middle" });
      texto(s, t, { x: x + 1.8, y: 5.4, w: kw - 2.0, h: 0.75, fontSize: 13, color: C.text1, valign: "middle" });
    });
    s.addNotes("Cada solución responde a uno de los cuatro desafíos. Plazos de referencia de Playmaker: 30 días hábiles de producción y reposiciones de 5 días hasta 10 prendas, 10 días entre 11 y 20 y 15 días sobre 20; confirmar según temporada y carga de producción.");
  }

  // ================================================================ 7. propuesta gráfica: portada
  pres.addSection({ title: "Propuesta gráfica" });
  {
    const s = pres.addSlide({ masterName: "ROJO", sectionTitle: "Propuesta gráfica" });
    if (HAY_DISENOS) {
      await encajar(s, dis("topFrente", "_sombra"), 6.85, 1.55, 3.1, 4.5, "Top de playa");
      await encajar(s, dis("musculosa", "_frente_sombra"), 9.2, 0.85, 3.95, 5.75, "Musculosa de playa");
    } else {
      maquetas(s, 7.05, 1.2, 1);
    }
    texto(s, "PRIMERA PROPUESTA GRÁFICA", { x: MX + 0.1, y: 1.6, w: 6.0, h: 0.36, fontSize: 14, bold: true, charSpacing: 3, color: C.background1 });
    texto(s, "Camisetas con identidad chilena, creadas para este momento", { x: MX + 0.1, y: 2.05, w: 6.1, h: 2.5, fontFace: THEME.headFontFace, fontSize: 36, bold: true, italic: true, color: C.background1 });
    texto(s, "La cordillera en el pecho, la bandera y el rojo de Chile. Hoy traemos las muestras para verlas y tocarlas.", { x: MX + 0.1, y: 4.8, w: 5.6, h: 1.0, fontSize: 18, color: C.background1 });
    s.addImage({ path: LOGO_B, x: MX + 0.1, y: 6.55, w: 1.5, h: 0.39, objectName: "Logo Playmaker" });
    s.addNotes("Momento de mostrar las muestras físicas. Es una primera propuesta: la gráfica, los colores y los detalles se ajustan con la Federación antes de producir.");
  }

  // ================================================================ 8-9. propuesta gráfica: piso y playa
  const tarjetasDiseno = async (s, items, anchos) => {
    const gap = 0.25, y = 1.85, h = 3.3;
    let x = MX;
    for (let i = 0; i < items.length; i++) {
      const [k, t, d] = items[i], w = anchos[i];
      tarjeta(s, x, y, w, h, C.background2, "Fondo " + t);
      await encajar(s, dis(k), x + 0.2, y + 0.2, w - 0.4, h - 0.4, "Diseño " + t, "middle");
      texto(s, t, { x, y: y + h + 0.12, w, h: 0.36, fontSize: 16, bold: true, color: C.text1 });
      texto(s, d, { x, y: y + h + 0.48, w, h: 0.62, fontSize: 13, color: C.accent3 });
      x += w + gap;
    }
  };
  if (HAY_DISENOS) {
    {
      const s = nueva("CLARO", "Propuesta gráfica", "PRIMERA PROPUESTA GRÁFICA", "Selecciones de piso: la cordillera en el pecho");
      const a = CW - 2 * 0.25;
      await tarjetasDiseno(s, [
        ["mangaCorta", "Masculina de piso", "Camiseta manga corta, roja con la cordillera, bandera y detalles azules."],
        ["sinMangas", "Femenina de piso", "Camiseta sin mangas, cuello V y diagonal azul sobre el hombro."],
        ["calza", "Calza de juego", "Roja con paneles laterales azules y número en la pierna."],
      ], [a * 0.37, a * 0.37, a * 0.26]);
      texto(s, "Estas son las muestras que traemos hoy. Frente y espalda con nombre y número; el diseño final se ajusta con la Federación antes de producir.", { x: MX, y: 6.4, w: CW, h: 0.35, fontSize: 12, italic: true, color: C.accent3 });
      s.addNotes("Primera propuesta de juego para las selecciones de piso. La gráfica es la misma en todas las prendas: base roja, la cordillera en el pecho, la bandera con CHI y detalles azules. Son las muestras físicas que llevamos a la reunión: pasarlas de mano en mano mientras se muestra la lámina.");
    }
    {
      const s = nueva("CLARO", "Propuesta gráfica", "PRIMERA PROPUESTA GRÁFICA", "Vóleibol playa: la misma identidad en la arena");
      const a = CW - 2 * 0.25;
      await tarjetasDiseno(s, [
        ["musculosa", "Masculina de vóleibol playa", "Musculosa con espalda olímpica, nombre y número."],
        ["topFrente", "Femenina de vóleibol playa", "Top deportivo con número y bandera al frente."],
        ["topEspalda", "Espalda del top", "Espalda olímpica con la cordillera y la marca."],
      ], [a * 0.44, a * 0.28, a * 0.28]);
      texto(s, "La misma gráfica de piso llevada a la arena: el rojo, la cordillera y la bandera de Chile en cada prenda.", { x: MX, y: 6.4, w: CW, h: 0.35, fontSize: 12, italic: true, color: C.accent3 });
      s.addNotes("Primera propuesta para vóleibol playa. El short masculino y el bikini femenino siguen la misma gráfica y se terminan de definir con la Federación.");
    }
  } else {
    const s = nueva("CLARO", "Propuesta gráfica", "PRIMERA PROPUESTA GRÁFICA", "Con la gráfica y los colores de Chile");
    const pz = [["maqueta_camiseta_roja.png", "Juego, roja", 1.85], ["maqueta_camiseta_blanca.png", "Juego, blanca", 1.85], ["maqueta_camiseta_azul.png", "Juego, azul", 1.85], ["maqueta_buzo_azul.png", "Buzo de salida", 2.66]];
    let x = MX;
    pz.forEach(([f, t, w], i) => {
      tarjeta(s, x, 1.95, w, 3.55, C.background2, "Fondo " + t);
      s.addImage({ path: path.join(IMG, f), x: x + 0.12, y: 2.1, w: w - 0.24, h: (w - 0.24) * (i < 3 ? 694 / 440 : 790 / 719), objectName: "Maqueta " + t });
      texto(s, t, { x, y: 5.6, w, h: 0.36, align: "center", fontSize: 14, bold: true, color: C.text1 });
      x += w + 0.22;
    });
    texto(s, "Maquetas referenciales, a reemplazar por los diseños de la propuesta.", { x: MX, y: 6.2, w: CW, h: 0.4, fontSize: 12, italic: true, color: C.accent3 });
    s.addNotes("Lámina de respaldo: se reemplaza por los diseños de juego cuando estén en img/disenos_originales.");
  }

  // ================================================================ 10. el equipo
  pres.addSection({ title: "El equipo" });
  {
    const s = nueva("OSCURO", "El equipo", "EL EQUIPO DETRÁS DE CADA PRENDA", "Hechas en Chile, por quienes las diseñan");
    texto(s, "Somos una empresa chilena de fabricación. Diseñamos, cortamos, imprimimos, sublimamos y estampamos en nuestro taller de Santiago, y coordinamos la confección hasta entregar cada prenda.", { x: MX, y: 1.85, w: 11.6, h: 0.8, fontSize: 17, color: C.accent4 });
    const pasos = ["Diseño", "Corte", "Impresión", "Sublimación", "Confección", "Estampado", "Entrega"];
    const paso = CW / pasos.length, d = 0.7, yc = 2.9;
    s.addShape(pres.shapes.LINE, { x: MX + paso / 2, y: yc + d / 2, w: paso * (pasos.length - 1), h: 0, line: { color: HEX.celeste, width: 1.25 }, objectName: "Línea del proceso" });
    pasos.forEach((p, i) => {
      const cx = MX + paso * i + paso / 2;
      numero(s, cx - d / 2, yc, d, C.accent2, i + 1, "Paso " + p, null, 16);
      texto(s, p, { x: cx - paso / 2, y: yc + d + 0.1, w: paso, h: 0.4, align: "center", fontSize: 15, bold: true, color: C.background1 });
    });
    const areas = [
      [ICON.regla, "Diseño y moldería", "Diseño gráfico y moldes propios para cada deporte y calce."],
      [ICON.fuego, "Producción", "Impresión, sublimación y estampado en nuestro taller."],
      [ICON.check, "Calidad", "Revisión en cada etapa y metas mensuales de reprocesos."],
      [ICON.camion, "Atención y despacho", "Una contraparte, fechas comprometidas y despacho a todo Chile."],
    ];
    const cw = (CW - 3 * 0.25) / 4;
    areas.forEach(([ic, t, dd], i) => {
      const x = MX + i * (cw + 0.25), y = 4.4;
      tarjeta(s, x, y, cw, 2.15, C.background1, "Área " + t, 92);
      circulo(s, x + 0.25, y + 0.28, 0.6, C.accent1, ic, "Ícono " + t);
      texto(s, t, { x: x + 1.0, y: y + 0.28, w: cw - 1.15, h: 0.6, fontSize: 16, bold: true, color: C.background1, valign: "middle" });
      texto(s, dd, { x: x + 0.25, y: y + 1.05, w: cw - 0.5, h: 1.0, fontSize: 14, color: C.accent4 });
    });
    s.addNotes("Corte, impresión, sublimación y estampado se hacen en nuestro taller; la confección la hacen talleres que coordinamos. El sistema de planificación registra cada etapa de cada pedido.");
  }

  // ================================================================ 11. presencia nacional
  {
    const s = nueva("CLARO", "El equipo", "PRESENCIA NACIONAL", "Presentes en todo Chile, en distintas ramas");
    const lineas = [["Fútbol", 36], ["Básquetbol", 26], ["Rugby", 15], ["Hockey", 7], ["Entrenamiento", 7], ["Vóleibol", 6], ["Multideporte", 4], ["Running", 3]];
    const tw = 1.72, th = 1.32, gx = 0.18, gy = 0.2;
    lineas.forEach(([t, n], i) => {
      const x = MX + (i % 4) * (tw + gx), y = 1.95 + Math.floor(i / 4) * (th + gy);
      const vol = t === "Vóleibol";
      tarjeta(s, x, y, tw, th, vol ? C.accent2 : C.background2, "Línea " + t);
      texto(s, String(n), { x: x + 0.2, y: y + 0.15, w: tw - 0.4, h: 0.6, fontFace: THEME.headFontFace, fontSize: 28, bold: true, italic: true, color: vol ? C.background1 : C.accent1, valign: "middle" });
      texto(s, t, { x: x + 0.2, y: y + 0.78, w: tw - 0.4, h: 0.4, fontSize: 14, bold: true, color: vol ? C.background1 : C.text1 });
    });
    texto(s, "Moldes por línea deportiva en nuestro catálogo vigente.", { x: MX, y: 4.9, w: 7.4, h: 0.35, fontSize: 12, italic: true, color: C.accent3 });
    const dx = 8.25, dw = W - MX - dx;
    tarjeta(s, dx, 1.95, dw, 4.65, C.text2, "Presencia");
    circulo(s, dx + 0.35, 2.25, 0.7, C.accent2, ICON.mapa, "Ícono presencia");
    texto(s, "+100", { x: dx + 1.25, y: 2.2, w: dw - 1.5, h: 0.8, fontFace: THEME.headFontFace, fontSize: 40, bold: true, italic: true, color: C.background1, valign: "middle" });
    texto(s, "clubes, colegios, asociaciones y equipos vestidos, con despacho a todo Chile.", { x: dx + 0.35, y: 3.15, w: dw - 0.7, h: 0.9, fontSize: 15, color: C.accent4 });
    texto(s, [
      { text: "Club Manquehue", options: { breakLine: true } },
      { text: "Stade Français Rugby", options: { breakLine: true } },
      { text: "Asociación de Vóleibol Viña del Mar", options: { breakLine: true } },
      { text: "Boston College", options: { breakLine: true } },
      { text: "CD Rex Vóley" },
    ], { x: dx + 0.35, y: 4.15, w: dw - 0.7, h: 2.2, fontSize: 15, bold: true, color: C.background1, paraSpaceAfter: 5 });
    s.addNotes("Los moldes por línea salen del catálogo vigente (104 en total). Las instituciones son las que ya aparecen en la presentación; sumar otras con presencia regional si conviene.");
  }

  // ================================================================ 12. canje
  pres.addSection({ title: "Propuesta 2027" });
  {
    const s = nueva("CLARO", "Propuesta 2027", "PROPUESTA 2027: CANJE", "Los equipos adultos, vestidos en canje");
    texto(s, "CADA JUGADOR Y JUGADORA ADULTA RECIBE", { x: MX, y: 1.9, w: 4.6, h: 0.3, fontSize: 12, bold: true, charSpacing: 2, color: C.accent2 });
    const kit = [[3, "camisetas o tops de juego"], [3, "shorts, calzas o bikinis de juego"], [1, "buzo completo"], [3, "poleras de entrenamiento"], [3, "poleras de presentación"]];
    kit.forEach(([n, t], i) => {
      const y = 2.35 + i * 0.62;
      numero(s, MX, y, 0.48, C.accent1, n, "Kit adulto " + t, null, 15);
      texto(s, t, { x: MX + 0.65, y, w: 3.9, h: 0.48, fontSize: 16, color: C.text1, valign: "middle" });
    });
    texto(s, [{ text: "13 prendas", options: { bold: true, color: C.accent2 } }, { text: " por deportista", options: { color: C.text1 } }], { x: MX, y: 5.5, w: 4.6, h: 0.45, fontSize: 18 });
    const filas = V.canjeFilas.map(([n, j, p, v]) => [n, miles(j), miles(p), pesos(v)]);
    tabla(s, ["Selección adulta", "Deportistas", "Prendas", "Valor a precio público"], filas,
      ["Total en canje", miles(suma(V.canjeFilas, 1)), miles(suma(V.canjeFilas, 2)), pesos(V.canje)],
      { x: 5.55, y: 1.9, w: W - MX - 5.55, colW: [2.9, 1.25, 1.0, 2.03], rowH: 0.5, objectName: "Tabla canje" });
    texto(s, [
      { text: miles(suma(V.canjeFilas, 2)) + " prendas en canje", options: { bold: true, color: C.accent2, breakLine: true } },
      { text: "Sin costo para la Federación. Valorizadas a precio público, con IVA incluido.", options: { color: C.accent3, fontSize: 13 } },
    ], { x: 5.55, y: 5.25, w: W - MX - 5.55, h: 0.9, fontSize: 20 });
    s.addNotes("Canje para los equipos adultos de las cuatro selecciones: 25 deportistas por selección de piso y 12 por selección de playa. Cantidades según la proyección de la Federación; se confirman antes de producir.");
  }

  // ================================================================ 13. series menores y cuerpos técnicos
  {
    const s = nueva("CLARO", "Propuesta 2027", "PROPUESTA 2027: SERIES MENORES Y CUERPOS TÉCNICOS", "A precio federación, desde 15% de descuento");
    const kits = [
      ["Cada deportista de series menores", "9 prendas", "2 camisetas o tops y 2 shorts, calzas o bikinis de juego, 1 buzo completo, 2 poleras de entrenamiento y 2 de presentación."],
      ["Cada integrante del cuerpo técnico", "10 prendas", "1 buzo completo, 3 poleras de presentación, 3 poleras de entrenamiento y 3 shorts o calzas de presentación."],
    ];
    kits.forEach(([t, n, d], i) => {
      const y = 1.9 + i * 2.2;
      tarjeta(s, MX, y, 4.55, 2.0, C.background2, t);
      texto(s, t, { x: MX + 0.3, y: y + 0.22, w: 3.95, h: 0.35, fontSize: 14, bold: true, color: C.text1 });
      texto(s, n, { x: MX + 0.3, y: y + 0.55, w: 3.95, h: 0.55, fontFace: THEME.headFontFace, fontSize: 26, bold: true, italic: true, color: i ? C.accent1 : C.accent2, valign: "middle" });
      texto(s, d, { x: MX + 0.3, y: y + 1.12, w: 3.95, h: 0.8, fontSize: 13, color: C.accent3 });
    });
    const rows = V.compraFilas.map(([g, c, p, u, v]) => [
      [{ text: g, options: { bold: true, breakLine: true } }, { text: c, options: { fontSize: 11, color: C.accent3 } }],
      miles(p), miles(u), pesos(v),
    ]);
    const th = (t, i) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 }, align: i === 0 ? "left" : "right", fontSize: 13 } });
    const td = (t, i) => ({ text: t, options: { color: C.text1, align: i === 0 ? "left" : "right" } });
    const tt = (t, i) => ({ text: t, options: { bold: true, color: C.text1, fill: { color: C.background2 }, align: i === 0 ? "left" : "right" } });
    s.addTable([
      ["Grupo", "Personas", "Prendas", "Precio federación"].map(th),
      ...rows.map((r) => r.map(td)),
      ["Total", miles(suma(V.compraFilas, 2)), miles(suma(V.compraFilas, 3)), pesos(V.federacion)].map(tt),
    ], { x: 5.45, y: 1.9, w: W - MX - 5.45, colW: [3.05, 1.15, 1.05, 2.03], rowH: [0.42, 0.6, 0.6, 0.6, 0.6, 0.6, 0.45], fontSize: 14, fontFace: THEME.bodyFontFace, border: { type: "solid", pt: 0.75, color: "D5DAE8" }, valign: "middle", margin: [0.03, 0.12, 0.03, 0.12], objectName: "Tabla series menores y cuerpos técnicos" });
    texto(s, "Valores con IVA incluido (" + pesos(V.federacionNeto) + " neto). En total, el convenio viste a " + V.personas + " deportistas y técnicos con " + miles(V.prendas) + " prendas, y Playmaker aporta " + millones(V.beneficio) + " entre canje y descuento.", { x: MX, y: 6.15, w: CW, h: 0.55, fontSize: 13, italic: true, color: C.accent3 });
    s.addNotes("Las series menores y los cuerpos técnicos se facturan a precio federación: 15% de descuento sobre el precio público general, y 20% en la polera de entrenamiento. Precio por prenda en el anexo. Cantidades, colores y diseños se confirman con la Federación antes de producir y el valor final se ajusta a lo confirmado.");
  }

  // ================================================================ 14. cierre
  {
    const s = pres.addSlide({ masterName: "ROJO", sectionTitle: "Propuesta 2027" });
    texto(s, "PRÓXIMOS PASOS", { x: MX + 0.1, y: 0.75, w: 6.0, h: 0.36, fontSize: 14, bold: true, charSpacing: 3, color: C.background1 });
    texto(s, "Juguemos juntos por Chile", { x: MX + 0.1, y: 1.2, w: 7.0, h: 1.75, fontFace: THEME.headFontFace, fontSize: 50, bold: true, italic: true, color: C.background1 });
    const pasos = [
      "Validar cantidades, colores y calendario 2027 de cada selección.",
      "Ajustar la propuesta gráfica con la Federación y aprobar las muestras.",
      "Firmar el acuerdo y producir para el primer torneo de 2027.",
    ];
    pasos.forEach((t, i) => {
      const y = 3.3 + i * 0.92;
      numero(s, MX + 0.1, y, 0.62, C.background1, i + 1, "Próximo paso " + (i + 1), C.accent2);
      texto(s, t, { x: MX + 0.95, y, w: 6.0, h: 0.62, fontSize: 17, color: C.background1, valign: "middle" });
    });
    s.addImage({ path: ESCUDO, x: 8.95, y: 1.35, w: 2.75, h: 2.75 * ESC_R, objectName: "Escudo FEVOCHI" });
    s.addImage({ path: LOGO_B, x: 9.18, y: 4.15, w: 2.3, h: 0.6, objectName: "Logo Playmaker" });
    texto(s, [
      { text: "Sean Duarte, CEO Playmaker", options: { bold: true, breakLine: true } },
      { text: "+56 9 3928 3323  |  sduarte@playmaker.cl  |  playmaker.cl" },
    ], { x: MX + 0.1, y: 6.35, w: 8.0, h: 0.75, fontSize: 13, color: C.background1 });
    s.addNotes("Cerrar pidiendo el siguiente paso concreto: una reunión de trabajo para validar cantidades, colores y calendario de cada selección, compatible con los convenios vigentes de la Federación.");
  }

  // ================================================================ 15. anexo
  pres.addSection({ title: "Anexo" });
  {
    const s = nueva("CLARO", "Anexo", "ANEXO", "Precios por prenda");
    const filas = V.precios.map(([p, v, d]) => [p, pesos(v), Math.round(d * 100) + "%", pesos(Math.round(v * (1 - d)))]);
    tabla(s, ["Prenda", "Precio público", "Descuento", "Precio federación"], filas, null,
      { x: MX, y: 1.85, w: CW, colW: [5.53, 2.2, 2.2, 2.2], rowH: 0.34, fontSize: 13, objectName: "Tabla de precios" });
    texto(s, "Precios unitarios en pesos chilenos con IVA incluido. El canje se valoriza a precio público; las series menores y los cuerpos técnicos pagan precio federación.", { x: MX, y: 6.4, w: CW, h: 0.4, fontSize: 12, italic: true, color: C.accent3 });
    s.addNotes("Lámina de respaldo para preguntas. Detalle por categoría en Propuesta_Valorizacion_FEVOCHI_2027.pdf.");
  }

  await pres.writeFile({ fileName: SALIDA });
  await applyTheme(SALIDA, THEME);
  console.log(SALIDA);
}

main().catch((e) => { console.error(e); process.exit(1); });
