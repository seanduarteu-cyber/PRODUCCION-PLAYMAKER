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
const md = require("react-icons/md");

const DIR = __dirname;
const IMG = path.join(DIR, "img");
// ENVIO=1 genera la versión para enviar por correo: sin notas del orador, en la carpeta envio/.
const ENVIO = process.env.ENVIO === "1";
const SALIDA = ENVIO
  ? path.join(DIR, "..", "envio", "Playmaker_FEVOCHI_Presentacion_2027-2028.pptx")
  : path.join(DIR, "..", "Presentacion_Comercial_FEVOCHI_2027.pptx");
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
  publicoCompras: 53412800, // lo que se compra (series menores y cuerpos técnicos), a precio general
  canjeFilas: [ // selección adulta, jugadores, prendas, valor a precio general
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
  precios: [ // prenda, precio general, descuento federación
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
  if (ENVIO) {
    fs.mkdirSync(path.dirname(SALIDA), { recursive: true });
    const agregar = pres.addSlide.bind(pres);
    pres.addSlide = (o) => { const s = agregar(o); s.addNotes = () => s; return s; };
  }
  pres.layout = "LAYOUT_WIDE"; // 13,333 x 7,5 pulgadas
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.author = "Playmaker SpA";
  pres.company = "Playmaker SpA";
  pres.title = "Playmaker para la Federación de Vóleibol de Chile 2027-2028";
  const C = pres.SchemeColor;
  const W = 13.333, MX = 0.6, CW = W - 2 * MX;

  const ICON = {};
  const usar = {
    camiseta: fa.FaShirt, tecnico: fa.FaClipboardUser, capas: fa.FaLayerGroup, camara: fa.FaCamera,
    cordillera: fa.FaMountain, grupo: fa.FaPeopleGroup, mano: fa.FaHandshake, mision: fa.FaBullseye, vision: fa.FaEye,
    megafono: fa.FaBullhorn, regla: fa.FaPenRuler, fuego: fa.FaFire, check: fa.FaClipboardCheck, camion: fa.FaTruckFast,
    mapa: fa.FaMapLocationDot, bandera: fa.FaFlag, calendario: fa.FaCalendarCheck, rugby: md.MdSportsRugby,
  };
  for (const [k, comp] of Object.entries(usar)) ICON[k] = await icono(comp, HEX.blanco);
  const marcaOscura = await balon(HEX.blanco, 0.07, 1000, { left: 0, top: 500, width: 500, height: 500 });
  const marcaClara = await balon(HEX.azul, 0.06, 1000, { left: 0, top: 500, width: 500, height: 500 });

  const LOGO_B = path.join(IMG, "playmaker_logo_horizontal_blanco.png");
  const LOGO_N = path.join(IMG, "playmaker_logo_horizontal_navy.png");
  const ESCUDO = path.join(IMG, "escudo_fevochi_transparente.png");
  const ESC_R = 229 / 270;
  const FONDO_ROJO = path.join(IMG, "fondo_cordillera.jpg");
  const FONDO_AZUL = path.join(IMG, "fondo_cordillera_azul.jpg");
  const PIE = "Playmaker para la Federación de Vóleibol de Chile  |  Propuesta 2027-2028";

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
  // Azul noche para las láminas con camisetas rojas, que así contrastan con el fondo.
  pres.defineSlideMaster({ title: "AZUL", background: { color: C.text2 }, objects: [{ image: { x: 0, y: 0, w: W, h: 7.5, path: FONDO_AZUL } }] });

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
    const s = pres.addSlide({ masterName: "AZUL", sectionTitle: "Apertura" });
    if (HAY_DISENOS) {
      // Atrás, a los costados: masculina de piso y masculina de playa. Al frente: femenina de piso.
      await encajar(s, dis("mangaCorta", "_frente_sombra"), 6.95, 0.75, 3.7, 4.45, "Camiseta selección masculina de piso");
      await encajar(s, dis("musculosa", "_frente_sombra"), 10.5, 0.75, 2.5, 4.45, "Camiseta selección masculina de vóleibol playa");
      await encajar(s, dis("sinMangas", "_frente_sombra"), 8.25, 1.45, 3.4, 5.6, "Camiseta selección femenina de piso");
    } else {
      maquetas(s, 7.05, 1.2, 1);
    }
    s.addImage({ path: LOGO_B, x: MX + 0.1, y: 0.62, w: 2.0, h: 0.52, objectName: "Logo Playmaker" });
    s.addShape(pres.shapes.LINE, { x: 2.95, y: 0.5, w: 0, h: 0.78, line: { color: HEX.blanco, width: 1 }, objectName: "Separador logos" });
    s.addImage({ path: ESCUDO, x: 3.25, y: 0.48, w: 0.95, h: 0.95 * ESC_R, objectName: "Escudo FEVOCHI" });
    texto(s, "SELECCIONES NACIONALES DE VÓLEIBOL 2027-2028", { x: MX + 0.1, y: 2.05, w: 6.3, h: 0.36, fontSize: 14, bold: true, charSpacing: 3, color: C.background1 });
    texto(s, "Vestir a Chile en cada cancha", { x: MX + 0.1, y: 2.5, w: 6.2, h: 2.05, fontFace: THEME.headFontFace, fontSize: 50, bold: true, italic: true, color: C.background1 });
    texto(s, "Indumentaria de juego, salida y entrenamiento para las selecciones de piso y playa, diseñada y fabricada en Chile por Playmaker.", { x: MX + 0.1, y: 4.7, w: 5.8, h: 1.0, fontSize: 18, color: C.background1 });
    texto(s, "Reunión de trabajo con la Federación de Vóleibol de Chile  |  9 de diciembre de 2026", { x: MX + 0.1, y: 6.6, w: 7.5, h: 0.4, fontSize: 12, color: C.background1 });
    s.addNotes("Abrir con la idea central: Playmaker quiere vestir a Chile en cada cancha, con una colección propia de la selección, creada para este momento y fabricada en Chile. Propuesta de trabajo, no una alianza vigente.");
  }

  // ================================================================ 2. quiénes somos: misión y visión
  pres.addSection({ title: "Quiénes somos" });
  {
    const s = nueva("CLARO", "Quiénes somos", "QUIÉNES SOMOS", "Una marca chilena hecha para el deporte");
    const bloques = [
      [C.accent2, ICON.mision, "Misión", "Diseñar y fabricar indumentaria deportiva con dedicación en cada detalle, con la calidad del producto y la experiencia del cliente al centro, y entregas en los plazos acordados.",
        [[ICON.check, "Calidad en cada prenda"], [ICON.mano, "Atención cercana"], [ICON.calendario, "Entregas a tiempo"]]],
      [C.accent1, ICON.vision, "Visión", "Ser la marca chilena cercana a todas las ramas y disciplinas deportivas, vestir a nuestras selecciones nacionales y llegar a cada rincón de Chile.",
        [[ICON.capas, "Todas las disciplinas"], [ICON.bandera, "Nuestras selecciones"], [ICON.mapa, "Cada rincón de Chile"]]],
    ];
    const bw = (CW - 0.3) / 2;
    bloques.forEach(([col, ic, t, d, pilares], i) => {
      const x = MX + i * (bw + 0.3), y = 1.85;
      tarjeta(s, x, y, bw, 3.75, C.background2, t);
      circulo(s, x + 0.35, y + 0.3, 0.75, col, ic, "Ícono " + t);
      texto(s, t.toUpperCase(), { x: x + 1.3, y: y + 0.3, w: bw - 1.6, h: 0.75, fontSize: 20, bold: true, charSpacing: 3, color: col, valign: "middle" });
      texto(s, d, { x: x + 0.35, y: y + 1.2, w: bw - 0.7, h: 1.4, fontSize: 17, color: C.text1 });
      const pw = (bw - 0.7) / 3;
      pilares.forEach(([pic, pt], k) => {
        const px = x + 0.35 + k * pw;
        circulo(s, px, y + 2.83, 0.5, col, pic, "Ícono " + pt);
        texto(s, pt, { x: px + 0.6, y: y + 2.78, w: pw - 0.7, h: 0.6, fontSize: 13, bold: true, color: C.text1, valign: "middle" });
      });
    });
    texto(s, "2014", { x: MX, y: 5.78, w: 1.75, h: 0.8, fontFace: THEME.headFontFace, fontSize: 44, bold: true, italic: true, color: C.accent1, valign: "middle" });
    texto(s, "Año en que nace Playmaker", { x: MX + 1.85, y: 5.78, w: 3.6, h: 0.8, fontSize: 16, color: C.accent3, valign: "middle" });
    texto(s, "Un club, una familia.", { x: W - MX - 4.0, y: 5.78, w: 4.0, h: 0.8, fontSize: 18, bold: true, italic: true, color: C.accent2, align: "right", valign: "middle" });
    s.addNotes("Misión: trabajo hecho con dedicación, enfocado en la calidad del producto, en la atención y la experiencia del cliente, y en entregar en los plazos acordados. Visión: una marca chilena cercana a todas las ramas y disciplinas, que llegue a vestir a nuestras selecciones y esté presente en cada rincón de Chile. Playmaker nace en 2014.");
  }

  // ================================================================ 3. trayectoria
  {
    const s = nueva("CLARO", "Quiénes somos", "NUESTRA TRAYECTORIA", "Vestimos a clubes de primer nivel");
    texto(s, "Somos una marca multidisciplinaria, con alta presencia en ligas profesionales.", { x: MX, y: 1.8, w: CW, h: 0.45, fontSize: 18, color: C.accent3 });
    const clubes = [
      ["colo_colo.png", "CSD Colo-Colo", "Todas sus ramas deportivas entre 2022 y 2024, con básquetbol en primera división."],
      ["universidad_catolica.png", "Universidad Católica", "Hockey, rugby en el Top 10, básquetbol en primera y sus escuelas formativas por tres años."],
      ["boston_college.jpg", "Boston College", "Vóleibol por varias temporadas, con todas sus series formativas."],
      ["stade_francais.png", "Stade Français", "Rugby en la Primera Nacional Top 10."],
      [null, "Old Mackayans", "Rugby en la Primera Nacional Top 10."],
      ["leones_quilpue.png", "Leones de Quilpué", "Básquetbol en primera división."],
      ["rangers_talca.png", "Rangers de Talca", "Fútbol profesional."],
      ["deportes_colina.png", "Deportes Colina", "Fútbol profesional."],
    ];
    const gap = 0.25, cw = (CW - 3 * gap) / 4, ch = 2.08, img = 0.82;
    for (let i = 0; i < clubes.length; i++) {
      const [f, t, d] = clubes[i];
      const x = MX + (i % 4) * (cw + gap), y = 2.38 + Math.floor(i / 4) * (ch + 0.2);
      tarjeta(s, x, y, cw, ch, C.background2, "Club " + t);
      if (f && f.endsWith(".jpg")) {
        s.addImage({ path: path.join(IMG, "clubes", f), x: x + 0.22, y: y + 0.2, w: img, h: img, sizing: { type: "cover", w: img, h: img }, rounding: true, objectName: "Foto " + t });
      } else if (f) {
        await encajar(s, path.join(IMG, "clubes", f), x + 0.22, y + 0.2, img, img, "Escudo " + t, "middle");
      } else {
        circulo(s, x + 0.22, y + 0.2, img, C.accent1, ICON.rugby, "Ícono " + t);
      }
      texto(s, t, { x: x + 0.22 + img + 0.18, y: y + 0.2, w: cw - img - 0.6, h: img, fontSize: 15, bold: true, color: C.text1, valign: "middle" });
      texto(s, d, { x: x + 0.22, y: y + 1.12, w: cw - 0.44, h: 0.9, fontSize: 13, color: C.accent3 });
    }
    s.addNotes("Clientes publicados en playmaker.cl. Colo-Colo: todas sus ramas deportivas entre 2022 y 2024. Universidad Católica: hockey, rugby y básquetbol, y todas sus escuelas formativas por tres años consecutivos. Boston College: vóleibol por varias temporadas, con todas sus series formativas. Rugby en la Primera Nacional Top 10: Universidad Católica, Stade Français y Old Mackayans. Básquetbol en primera división: Colo-Colo, Universidad Católica y Leones de Quilpué. Fútbol profesional: Rangers de Talca y Deportes Colina. Falta el escudo de Old Mackayans.");
  }

  // ================================================================ 4. el desafío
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

  // ================================================================ 5. cómo lo resolvemos
  pres.addSection({ title: "Solución" });
  {
    const s = nueva("CLARO", "Solución", "CÓMO LO RESOLVEMOS", "Una identidad para toda la selección");
    const sol = [
      [ICON.cordillera, C.accent2, "Una línea gráfica propia", "La cordillera, la bandera y los colores de Chile en cada prenda."],
      [ICON.grupo, C.accent1, "Todas las selecciones", "Piso y playa, adultos y menores: el mismo diseño, adaptado a cada molde y calce."],
      [ICON.tecnico, C.accent2, "El cuerpo técnico, parte del equipo", "Buzo, poleras y shorts con la misma identidad que sus jugadores."],
    ];
    const gap = 0.3, cw = (CW - 2 * gap) / 3;
    sol.forEach(([ic, col, t, d], i) => {
      const x = MX + i * (cw + gap), y = 1.9;
      tarjeta(s, x, y, cw, 3.2, C.background2, "Solución " + t);
      circulo(s, x + 0.35, y + 0.35, 0.8, col, ic, "Ícono " + t);
      texto(s, t, { x: x + 0.35, y: y + 1.35, w: cw - 0.7, h: 0.66, fontSize: 19, bold: true, color: C.text1 });
      texto(s, d, { x: x + 0.35, y: y + 2.1, w: cw - 0.7, h: 0.95, fontSize: 16, color: C.accent3 });
    });
    tarjeta(s, MX, 5.38, CW, 1.25, C.text2, "Muestras aprobadas");
    circulo(s, MX + 0.35, 5.63, 0.75, C.accent2, ICON.check, "Ícono muestras");
    texto(s, "100%", { x: MX + 1.35, y: 5.48, w: 2.0, h: 1.05, fontFace: THEME.headFontFace, fontSize: 40, bold: true, italic: true, color: C.background1, valign: "middle" });
    texto(s, "de los diseños con muestra física aprobada por la Federación antes de producir.", { x: MX + 3.4, y: 5.48, w: CW - 3.7, h: 1.05, fontSize: 18, color: C.background1, valign: "middle" });
    s.addNotes("Cada solución responde a los desafíos de la lámina anterior. Antes de producir, cada diseño tiene su muestra física aprobada por la Federación; es lo que veremos en la lámina siguiente.");
  }

  // ================================================================ 6. primera propuesta gráfica
  pres.addSection({ title: "Propuesta gráfica" });
  {
    const s = pres.addSlide({ masterName: "AZUL", sectionTitle: "Propuesta gráfica" });
    texto(s, "PRIMERA PROPUESTA GRÁFICA", { x: MX + 0.1, y: 1.0, w: 4.8, h: 0.36, fontSize: 14, bold: true, charSpacing: 3, color: C.background1 });
    texto(s, "Camisetas con identidad chilena, creadas para este momento", { x: MX + 0.1, y: 1.45, w: 4.75, h: 2.6, fontFace: THEME.headFontFace, fontSize: 32, bold: true, italic: true, color: C.background1 });
    texto(s, "La cordillera en el pecho, la bandera y el rojo de Chile, en piso y en playa. Hoy traemos las muestras para verlas y tocarlas.", { x: MX + 0.1, y: 4.2, w: 4.6, h: 1.4, fontSize: 16, color: C.background1 });
    s.addImage({ path: LOGO_B, x: MX + 0.1, y: 6.55, w: 1.5, h: 0.39, objectName: "Logo Playmaker" });
    if (HAY_DISENOS) {
      const piezas = [
        [dis("mangaCorta", "_frente_sombra"), "Masculina de piso"],
        [dis("sinMangas", "_frente_sombra"), "Femenina de piso"],
        [dis("calza", "_frente_sombra"), "Calza de piso"],
        [dis("musculosa", "_frente_sombra"), "Masculina de playa"],
        [dis("topFrente", "_sombra"), "Top de playa"],
        [dis("topEspalda", "_sombra"), "Espalda del top"],
      ];
      const x0 = 5.75, colW = (W - 0.35 - x0) / 3, filas = [0.45, 3.75], boxH = 2.75;
      for (let i = 0; i < piezas.length; i++) {
        const [archivo, t] = piezas[i], x = x0 + (i % 3) * colW, y = filas[Math.floor(i / 3)];
        await encajar(s, archivo, x + 0.05, y, colW - 0.1, boxH, "Diseño " + t);
        texto(s, t, { x, y: y + boxH + 0.02, w: colW, h: 0.32, align: "center", fontSize: 13, bold: true, color: C.background1 });
      }
    } else {
      maquetas(s, 6.6, 1.2, 1);
    }
    s.addNotes("Momento de mostrar las muestras físicas: pasarlas de mano en mano mientras se muestra la lámina. Arriba, la línea de piso (camiseta manga corta, sin mangas con cuello V y diagonal azul, y calza con paneles azules); abajo, la de playa (musculosa con espalda olímpica y top con número y bandera). Es una primera propuesta: la gráfica, los colores y los detalles se ajustan con la Federación antes de producir.");
  }

  // ================================================================ 7. el equipo y la presencia nacional
  pres.addSection({ title: "El equipo" });
  {
    const s = nueva("OSCURO", "El equipo", "EL EQUIPO DETRÁS DE CADA PRENDA", "Fabricación chilena, presente en todo el territorio nacional");
    texto(s, "En Playmaker diseñamos, cortamos, imprimimos, sublimamos, confeccionamos y estampamos tus prendas.", { x: MX, y: 2.2, w: CW, h: 0.4, fontSize: 16, color: C.accent4 });
    const pasos = ["Diseño", "Corte", "Impresión", "Sublimación", "Confección", "Estampado", "Entrega"];
    const paso = CW / pasos.length, d = 0.6, yc = 2.86;
    s.addShape(pres.shapes.LINE, { x: MX + paso / 2, y: yc + d / 2, w: paso * (pasos.length - 1), h: 0, line: { color: HEX.celeste, width: 1.25 }, objectName: "Línea del proceso" });
    pasos.forEach((p, i) => {
      const cx = MX + paso * i + paso / 2;
      numero(s, cx - d / 2, yc, d, C.accent2, i + 1, "Paso " + p, null, 15);
      texto(s, p, { x: cx - paso / 2, y: yc + d + 0.08, w: paso, h: 0.36, align: "center", fontSize: 14, bold: true, color: C.background1 });
    });
    const izq = 7.3;
    texto(s, "MOLDES PROPIOS POR LÍNEA DEPORTIVA", { x: MX, y: 4.2, w: izq, h: 0.3, fontSize: 12, bold: true, charSpacing: 2, color: C.accent5 });
    const lineas = [["Fútbol", 36], ["Básquetbol", 26], ["Rugby", 15], ["Hockey", 7], ["Entrenamiento", 7], ["Vóleibol", 6], ["Multideporte", 4], ["Running", 3]];
    const tw = (izq - 3 * 0.15) / 4, th = 0.95;
    lineas.forEach(([t, n], i) => {
      const x = MX + (i % 4) * (tw + 0.15), y = 4.57 + Math.floor(i / 4) * (th + 0.13);
      const vol = t === "Vóleibol";
      tarjeta(s, x, y, tw, th, vol ? C.accent2 : C.background1, "Línea " + t, vol ? 0 : 90);
      texto(s, String(n), { x: x + 0.18, y: y + 0.06, w: tw - 0.36, h: 0.48, fontFace: THEME.headFontFace, fontSize: 24, bold: true, italic: true, color: vol ? C.background1 : C.accent4, valign: "middle" });
      texto(s, t, { x: x + 0.18, y: y + 0.55, w: tw - 0.36, h: 0.32, fontSize: 13, bold: true, color: C.background1 });
    });
    const dx = MX + izq + 0.35, dw = W - MX - dx;
    tarjeta(s, dx, 4.2, dw, 2.4, C.accent1, "Presencia");
    circulo(s, dx + 0.3, 4.5, 0.62, C.accent2, ICON.mapa, "Ícono presencia");
    texto(s, "+100", { x: dx + 1.1, y: 4.45, w: dw - 1.3, h: 0.72, fontFace: THEME.headFontFace, fontSize: 36, bold: true, italic: true, color: C.background1, valign: "middle" });
    texto(s, "clubes, colegios, asociaciones y equipos vestidos en distintas ramas, con despacho a todo Chile.", { x: dx + 0.3, y: 5.35, w: dw - 0.6, h: 1.2, fontSize: 15, color: C.background1 });
    s.addNotes("Diseño y moldería propios para cada deporte y calce, revisión de calidad en cada etapa con metas mensuales de reprocesos, una sola contraparte y fechas comprometidas. Los moldes por línea salen del catálogo vigente (104 en total).");
  }

  // ================================================================ 8. canje
  pres.addSection({ title: "Propuesta 2027-2028" });
  {
    const s = nueva("CLARO", "Propuesta 2027-2028", "PROPUESTA 2027-2028: CANJE", "Los equipos adultos, vestidos en canje");
    texto(s, "CADA JUGADOR Y JUGADORA ADULTA RECIBE", { x: MX, y: 1.9, w: 4.6, h: 0.3, fontSize: 12, bold: true, charSpacing: 2, color: C.accent2 });
    const kit = [[3, "camisetas o tops de juego"], [3, "shorts, calzas o bikinis de juego"], [1, "buzo completo"], [3, "poleras de entrenamiento"], [3, "poleras de presentación"]];
    kit.forEach(([n, t], i) => {
      const y = 2.35 + i * 0.62;
      numero(s, MX, y, 0.48, C.accent1, n, "Kit adulto " + t, null, 15);
      texto(s, t, { x: MX + 0.65, y, w: 3.9, h: 0.48, fontSize: 16, color: C.text1, valign: "middle" });
    });
    texto(s, [{ text: "13 prendas", options: { bold: true, color: C.accent2 } }, { text: " por deportista", options: { color: C.text1 } }], { x: MX, y: 5.5, w: 4.6, h: 0.45, fontSize: 18 });
    const filas = V.canjeFilas.map(([n, j, p, v]) => [n, miles(j), miles(p), pesos(v)]);
    tabla(s, ["Selección adulta", "Deportistas", "Prendas", "Valor a precio general"], filas,
      ["Total en canje", miles(suma(V.canjeFilas, 1)), miles(suma(V.canjeFilas, 2)), pesos(V.canje)],
      { x: 5.55, y: 1.9, w: W - MX - 5.55, colW: [2.9, 1.25, 1.0, 2.03], rowH: 0.5, objectName: "Tabla canje" });
    texto(s, [
      { text: miles(suma(V.canjeFilas, 2)) + " prendas en canje", options: { bold: true, color: C.accent2, breakLine: true } },
      { text: "Cada temporada, sin costo para la Federación. Valorizadas a precio general, con IVA incluido.", options: { color: C.accent3, fontSize: 13 } },
    ], { x: 5.55, y: 5.25, w: W - MX - 5.55, h: 0.9, fontSize: 20 });
    s.addNotes("Canje para los equipos adultos de las cuatro selecciones: 25 deportistas por selección de piso y 12 por selección de playa. Cantidades según la proyección de la Federación; se confirman antes de producir. Valores por temporada: el convenio es por al menos dos años, 2027 y 2028.");
  }

  // ================================================================ 9. series menores y cuerpos técnicos
  {
    const s = nueva("CLARO", "Propuesta 2027-2028", "PROPUESTA 2027-2028: SERIES MENORES Y CUERPOS TÉCNICOS", "A precio federación, desde 15% de descuento");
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
    texto(s, "Valores con IVA incluido (" + pesos(V.federacionNeto) + " neto). En total, cada temporada el convenio viste a " + V.personas + " deportistas y técnicos con " + miles(V.prendas) + " prendas, y Playmaker aporta " + millones(V.beneficio) + " entre canje y descuento.", { x: MX, y: 6.15, w: CW, h: 0.55, fontSize: 13, italic: true, color: C.accent3 });
    s.addNotes("Las series menores y los cuerpos técnicos se facturan a precio federación: 15% de descuento sobre el precio general, y 20% en la polera de entrenamiento. Precio por prenda en la valorización (Propuesta_Valorizacion_FEVOCHI_2027.pdf). Cantidades, colores y diseños se confirman con la Federación antes de producir y el valor final se ajusta a lo confirmado.");
  }

  // ================================================================ 10. cierre
  {
    const s = pres.addSlide({ masterName: "ROJO", sectionTitle: "Propuesta 2027-2028" });
    const eh = 1.75, ew = eh / ESC_R, lw = 3.0, lh = lw * 0.26, sep = 0.55;
    const x0 = (W - (lw + 2 * sep + ew)) / 2;
    s.addImage({ path: LOGO_B, x: x0, y: 1.25 + (eh - lh) / 2, w: lw, h: lh, objectName: "Logo Playmaker" });
    s.addShape(pres.shapes.LINE, { x: x0 + lw + sep, y: 1.25, w: 0, h: eh, line: { color: HEX.blanco, width: 1.25 }, objectName: "Separador logos" });
    s.addImage({ path: ESCUDO, x: x0 + lw + 2 * sep, y: 1.25, w: ew, h: eh, objectName: "Escudo FEVOCHI" });
    texto(s, "Juguemos juntos por Chile", { x: MX, y: 3.55, w: CW, h: 1.2, fontFace: THEME.headFontFace, fontSize: 60, bold: true, italic: true, color: C.background1, align: "center", valign: "middle" });
    texto(s, [
      { text: "Sean Duarte, CEO Playmaker", options: { bold: true, fontSize: 17, breakLine: true } },
      { text: "+56 9 3928 3323  |  sduarte@playmaker.cl  |  playmaker.cl" },
    ], { x: MX, y: 5.55, w: CW, h: 0.85, fontSize: 15, color: C.background1, align: "center" });
    s.addNotes("Cerrar pidiendo el siguiente paso concreto: validar cantidades, colores y calendario 2027-2028 de cada selección, ajustar la propuesta gráfica y aprobar las muestras, para firmar y producir para el primer torneo de 2027.");
  }

  await pres.writeFile({ fileName: SALIDA });
  await applyTheme(SALIDA, THEME);
  console.log(SALIDA);
}

main().catch((e) => { console.error(e); process.exit(1); });
