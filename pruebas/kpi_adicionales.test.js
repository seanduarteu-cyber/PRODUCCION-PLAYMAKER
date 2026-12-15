// Planificación · KPIs de producción (Gerencia), prendas adicionales (solo las nuevas parten desde el inicio) y pendientes
// de una prenda en un pedido ya terminado (sin reabrir el pedido completo).
// Base simulada con estado (lee, cambia, agrega y borra filas como Supabase). Fecha fija: 15-12-2026.
const { chromium, contexto } = require('./comun_movil');
let fallas = 0; const ok = (c, m) => { console.log((c ? 'OK   ' : 'FALLA') + ' ' + m); if (!c) fallas++; };
const ahora = '2026-12-15T15:00:00.000Z';
const T = s => s + 'T15:00:00.000Z';
const SUB = ['ARMADO', 'CORTE', 'REVISION', 'PLOTEO', 'SUBL', 'CONFEC', 'ENTREGA'];
const ped = (id, cot, extra) => ({ id, cot, cliente: 'Club ' + cot, prendas: 20, desglose: { '18 · FUTHOMU02': 20 }, moldes: [], fecha_ingreso_ficha: '2026-11-16',
  fecha_entrega_cliente: '2026-11-27', fecha_termino_interno: '2026-11-25', tipo: 'normal', requiere_estampado: false, requiere_sublimacion: true, observaciones: null,
  estado_general: 'entregado', responsable_ficha: 'Sean Duarte', resumido_at: null, terminado_at: null, created_at: T('2026-11-16'), ...extra });
const DB = { prod: { planificacion: [], planificacion_etapas: [], planificacion_log: [], plan_pendientes: [], plan_insumos_mov: [],
  plan_insumos_stock: [{ id: 1, nombre: 'Pro', categoria: 'Tela', unidad: 'kg', precio: 9000, rendimiento: 3, stock: 50, activo: true }],
  plan_kpi_etapas: [], plan_kpi_pendientes: [] }, fichas: {} };
let eid = 1;
const et = (pid, etapa, estado, ini, fin, limite, dias) => DB.prod.planificacion_etapas.push({ id: eid++, planificacion_id: pid, etapa, estado, fecha_inicio_plan: null, fecha_limite: limite,
  dias_asignados: dias || null, fecha_inicio_real: ini ? T(ini) : null, fecha_termino_real: fin ? T(fin) : null, responsable: estado === 'pendiente' ? null : 'Pedro', observaciones: null });
// COT-8001: entregado a tiempo (tiempos conocidos en cada área)
DB.prod.planificacion.push(ped(30, 'COT-8001'));
[['ARMADO', '2026-11-16', '2026-11-17', '2026-11-17', 2], ['CORTE', '2026-11-18', '2026-11-18', '2026-11-18', 2], ['REVISION', '2026-11-18', '2026-11-18', '2026-11-18', 1],
  ['PLOTEO', '2026-11-19', '2026-11-19', '2026-11-19', 1], ['SUBL', '2026-11-20', '2026-11-20', '2026-11-19', 1], ['CONFEC', '2026-11-23', '2026-11-25', '2026-11-25', 3],
  ['ENTREGA', null, '2026-11-26', '2026-11-27', 1]].forEach(([k, i, f, l, d]) => et(30, k, 'terminado', i, f, l, d));
// COT-8002: entregado tarde; su corte, atrasado
DB.prod.planificacion.push(ped(31, 'COT-8002', { prendas: 10, desglose: { '46 · BK-SH': 10 }, fecha_ingreso_ficha: '2026-11-23', fecha_entrega_cliente: '2026-12-02' }));
[['ARMADO', '2026-11-23', '2026-11-24', '2026-11-24'], ['CORTE', '2026-11-25', '2026-11-26', '2026-11-24'], ['REVISION', '2026-11-25', '2026-11-25', '2026-11-25'],
  ['PLOTEO', '2026-11-26', '2026-11-26', '2026-11-26'], ['SUBL', '2026-11-27', '2026-11-27', '2026-11-27'], ['CONFEC', '2026-11-30', '2026-12-03', '2026-12-01'],
  ['ENTREGA', null, '2026-12-04', '2026-12-02']].forEach(([k, i, f, l]) => et(31, k, 'terminado', i, f, l));
// COT-8100: en Sublimación (para los adicionales)
DB.prod.planificacion.push(ped(50, 'COT-8100', { estado_general: 'en_produccion', fecha_ingreso_ficha: '2026-12-07', fecha_entrega_cliente: '2026-12-30', fecha_termino_interno: '2026-12-28',
  desglose: { '18 · FUTHOMU02': 20, VINILO: true }, telas: [{ molde: '18 · FUTHOMU02', tela: 'Pro', insumo_id: 1, proveedor: 'Lafayette', prendas: 20, kg_prenda: 0.3, cortes: 3 }] }));
SUB.forEach(k => et(50, k, ['SUBL'].includes(k) ? 'en_proceso' : ['CONFEC', 'ENTREGA'].includes(k) ? 'pendiente' : 'terminado', ['CONFEC', 'ENTREGA'].includes(k) ? null : '2026-12-09',
  ['SUBL', 'CONFEC', 'ENTREGA'].includes(k) ? null : '2026-12-11', '2026-12-22'));
// COT-8200: entregado (para el pendiente de una prenda)
DB.prod.planificacion.push(ped(60, 'COT-8200', { fecha_ingreso_ficha: '2026-12-01', fecha_entrega_cliente: '2026-12-11' }));
SUB.forEach(k => et(60, k, 'terminado', '2026-12-02', k === 'ENTREGA' ? '2026-12-11' : '2026-12-09', '2026-12-11'));
// pendientes del período: uno por error de corte y otro sin área responsable
DB.prod.plan_pendientes.push({ id: 1, planificacion_id: 31, cot: 'COT-8002', etapa: 'CORTE', estado: 'resuelto', tipo_pendiente: 'Error de corte', cantidad: 3, tipo_prenda: '46 · BK-SH', pieza: 'Prenda completa', created_at: T('2026-11-26') },
  { id: 2, planificacion_id: 30, cot: 'COT-8001', etapa: 'ARMADO', estado: 'resuelto', tipo_pendiente: 'Talla equivocada', cantidad: 1, tipo_prenda: '18 · FUTHOMU02', pieza: 'Prenda completa', created_at: T('2026-11-24') });
// pedido ya archivado (su detalle se borró): sus etapas quedaron en plan_kpi_etapas (SQL 29A)
const arch = (k, i, f, l) => ({ id: DB.prod.plan_kpi_etapas.length + 1, planificacion_id: 90, cot: 'COT-7901', cliente: 'Club Archivo', prendas: 12, tipo: 'normal', requiere_sublimacion: true,
  requiere_estampado: false, fecha_ingreso: '2026-11-02', fecha_entrega_cliente: '2026-11-13', etapa: k, estado: 'terminado', fecha_limite: l, dias_asignados: null, fecha_inicio_real: i ? T(i) : null, fecha_termino_real: T(f), responsable: 'Ana' });
DB.prod.plan_kpi_etapas.push(arch('ARMADO', '2026-11-02', '2026-11-03', '2026-11-03'), arch('CORTE', '2026-11-04', '2026-11-04', '2026-11-05'));

function calza(fila, k, v) {
  const val = fila[k], txt = val == null ? null : String(val);
  if (v.startsWith('eq.')) return txt === decodeURIComponent(v.slice(3));
  if (v.startsWith('neq.')) return txt !== decodeURIComponent(v.slice(4));
  if (v.startsWith('is.null')) return val == null;
  if (v.startsWith('in.(')) return v.slice(4, -1).split(',').map(x => decodeURIComponent(x).replace(/^"|"$/g, '')).includes(txt);
  if (v.startsWith('like.')) { const re = new RegExp('^' + decodeURIComponent(v.slice(5)).split('*').map(x => x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('.*') + '$'); return re.test(txt || ''); }
  for (const [op, f] of [['lte.', (a, b) => a <= b], ['gte.', (a, b) => a >= b], ['lt.', (a, b) => a < b], ['gt.', (a, b) => a > b]])
    if (v.startsWith(op)) return txt != null && f(txt, decodeURIComponent(v.slice(op.length)));
  return true;
}
function filtrar(filas, u) {
  const porClave = {}; [...u.searchParams.entries()].filter(([k]) => !['select', 'order', 'limit', 'offset', 'or', 'and', 'on_conflict'].includes(k)).forEach(([k, v]) => (porClave[k] = porClave[k] || []).push(v));
  let out = filas.filter(f => Object.entries(porClave).every(([k, vs]) => vs.every(v => calza(f, k, v))));
  const ord = u.searchParams.get('order');
  if (ord) { const [c, dir] = ord.split(',')[0].split('.'); out = out.slice().sort((a, b) => String(a[c] ?? '').localeCompare(String(b[c] ?? '')) * (dir === 'desc' ? -1 : 1)); }
  if (+u.searchParams.get('offset') > 0) out = [];
  return out;
}
let conKpi = false;   // ¿la base tiene el SQL 29A?
async function rutaBase(r, tablas) {
  const req = r.request(), u = new URL(req.url());
  if (/\/rpc\//.test(u.pathname)) return r.fallback();
  const t = u.pathname.split('/').pop(), m = req.method();
  if (/^plan_kpi/.test(t) && !conKpi) return r.fulfill({ status: 404, contentType: 'application/json', body: '{"code":"PGRST205","message":"Could not find the table public.' + t + '"}' });
  if (!tablas[t]) { if (m === 'GET') return r.fulfill({ contentType: 'application/json', body: '[]' }); return r.fulfill({ status: 201, body: '' }); }
  if (m === 'GET') return r.fulfill({ contentType: 'application/json', body: JSON.stringify(filtrar(tablas[t], u)) });
  const body = req.postData() ? JSON.parse(req.postData()) : null;
  if (m === 'POST') {
    const nuevas = (Array.isArray(body) ? body : [body]).map(x => ({ created_at: new Date(ahora).toISOString(), ...x }));
    nuevas.forEach(x => { x.id = Math.max(0, ...tablas[t].map(y => y.id || 0)) + 1; tablas[t].push(x); });
    return /return=representation/.test(req.headers()['prefer'] || '') ? r.fulfill({ status: 201, contentType: 'application/json', body: JSON.stringify(nuevas) }) : r.fulfill({ status: 201, body: '' });
  }
  if (m === 'PATCH') { filtrar(tablas[t], u).forEach(f => Object.assign(f, body)); return r.fulfill({ status: 204, body: '' }); }
  if (m === 'DELETE') { const fuera = new Set(filtrar(tablas[t], u)); tablas[t] = tablas[t].filter(f => !fuera.has(f)); return r.fulfill({ status: 204, body: '' }); }
  return r.fulfill({ status: 405, body: '' });
}
const etapa = (pid, k) => DB.prod.planificacion_etapas.find(e => e.planificacion_id === pid && e.etapa === k);
const pedido = cot => DB.prod.planificacion.find(p => p.cot === cot);

(async () => {
  const b = await chromium.launch(); const errores = [];
  const ctx = await contexto(b, { tablas: { moldes: require('./datos_moldes_catalogo.json') } }, { viewport: { width: 1366, height: 900 }, isMobile: false, hasTouch: false, deviceScaleFactor: 1, userAgent: undefined });
  await ctx.route(/ygcsqrylpibhofvetdyh\.supabase\.co\/rest\/v1\//, r => rutaBase(r, DB.prod));
  await ctx.route(/jvgifibnoigpicwklasw\.supabase\.co\/rest\/v1\/(?!moldes)/, r => rutaBase(r, DB.fichas));
  const p = await ctx.newPage(); await p.clock.setFixedTime(new Date(ahora)); p.on('pageerror', e => errores.push(e.message));
  const dialogos = []; p.on('dialog', x => { dialogos.push(x.message()); x.accept(); });
  await p.goto('https://planificacion-playmaker.netlify.app/#pmk_acceso=tok1'); await p.waitForTimeout(2500);
  const fila = async k => (await p.innerText(`#kp-areas tr[data-area="${k}"]`)).replace(/\s+/g, ' ').trim();

  // 1 · KPIs de producción, sin el SQL 29A: solo lo que aún tiene su detalle
  await p.evaluate(() => { GER_MODO = 'kpi'; irTab('gerencia'); }); await p.waitForTimeout(2000);
  const txt = (await p.innerText('#view-gerencia')).replace(/\s+/g, ' ');
  ok(/KPIs de producción/.test(txt) && /corre el SQL 29A/.test(txt) && await p.inputValue('#kp-desde') === '2026-10-01' && await p.inputValue('#kp-hasta') === '2026-12-15',
    'Gerencia › KPIs de producción: período por defecto de 3 meses (01-10 al 15-12) y aviso del SQL 29A');
  let c = await fila('CORTE');
  ok(/^Corte más espera 4 70 2,8 días 1,5 días 4,3 días 2 días 75% 2 días /.test(c), 'Corte: 4 cortes terminados (70 prendas), 2,8 días en el área, 1,5 de espera y 4,3 en total (el 8-12 es feriado), plan 2 días, 75% dentro de plazo y 2 días de atraso: ' + c);
  ok(/3 prendas · 1 pend\./.test(c), 'Corte: 3 prendas a rehacer por «Error de corte»');
  const r0 = (await p.innerText('#kp-resumen')).replace(/\s+/g, ' ');
  ok(/9 días Tiempo total del pedido hábiles, del ingreso a la entrega · plan 8,7 días · 3 pedidos/.test(r0), 'resumen: el pedido demora 9 días hábiles del ingreso a la entrega, contra 8,7 comprometidos: ' + r0.slice(0, 120));
  ok(/67% Entregas a tiempo 2 de 3/.test(r0) && /4 Prendas a rehacer 2 pendientes · 8% de las entregadas/.test(r0), 'resumen: entregas a tiempo (2 de 3) y prendas a rehacer (4: 8% de las 50 entregadas): ' + r0);
  ok(/1 prenda en 1 pendiente sin un área responsable/.test(txt), 'el pendiente por talla equivocada queda aparte, sin área responsable');
  const sub = await fila('SUBL');
  ok(/^Sublimación 3 50 /.test(sub) && / 67% 1 día /.test(sub), 'Sublimación: 3 terminadas, 67% dentro de plazo (8001 terminó un día después de su límite): ' + sub);
  ok(await p.isVisible('#kp-meses') && /nov 26/.test(await p.innerText('#kp-meses')), 'tabla mes a mes (noviembre y diciembre)');
  const [dl] = await Promise.all([p.waitForEvent('download'), p.click('#view-gerencia button:has-text("Excel")')]);
  const csv = require('fs').readFileSync(await dl.path(), 'utf8');
  ok(/^﻿Área;Etapas terminadas;Prendas;En el área/.test(csv) && /\nCorte;4;70;2,8;1,5;4,3;2;75;2;/.test(csv) && dl.suggestedFilename() === 'KPIs_produccion_PMK_2026-10-01_a_2026-12-15.csv', 'Excel de los KPIs (una fila por área)');

  // 2 · con el SQL 29A: también cuentan los pedidos ya archivados
  conKpi = true;
  await p.evaluate(() => { KPI = null; renderKpi(); }); await p.waitForTimeout(1800);
  c = await fila('CORTE');
  ok(!/corre el SQL 29A/.test(await p.innerText('#view-gerencia')) && /^Corte más espera 5 82 /.test(c), 'con el SQL 29A cuenta el corte del pedido archivado (5 cortes, 82 prendas): ' + c);

  if (process.env.FOTOS) await p.locator('#view-gerencia').screenshot({ path: require('path').join(process.env.FOTOS, 'kpi_produccion.png') });
  // 3 · la limpieza de los 90 días guarda antes las etapas y pendientes del pedido
  const okArch = await p.evaluate(async () => archivarKpi(31));
  ok(okArch === true, 'archivarKpi guarda el pedido para los KPIs');
  const kE = DB.prod.plan_kpi_etapas.filter(x => x.planificacion_id === 31), kP = DB.prod.plan_kpi_pendientes.filter(x => x.planificacion_id === 31);
  ok(kE.length === 7 && kE.find(x => x.etapa === 'CORTE').fecha_termino_real === T('2026-11-26') && kE[0].cot === 'COT-8002' && kE[0].fecha_ingreso === '2026-11-23' && kP.length === 1 && kP[0].tipo_pendiente === 'Error de corte',
    'antes de borrar el detalle quedan sus 7 etapas y su pendiente en el historial de KPIs');

  // 4 · prendas adicionales: solo las nuevas parten desde Armado de mesa y Corte; COT-8100 sigue en Sublimación
  await p.evaluate(() => verProyecto(50)); await p.waitForTimeout(800);
  ok(await p.isVisible('#modal button:has-text("Agregar prendas adicionales")'), 'el pedido tiene «Agregar prendas adicionales»');
  await p.click('#modal button:has-text("Agregar prendas adicionales")'); await p.waitForTimeout(500);
  ok(/COT-8100 sigue en Sublimación: no vuelve atrás/.test(await p.innerText('#modal')), 'el formulario dice que el pedido sigue en Sublimación');
  await p.fill('#ad-n-0', '2'); await p.fill('#ad-det', '2 camisetas M, N° 23 y N° 7'); await p.waitForTimeout(200);
  ok(/Recorrido: Armado de mesa → Revisión de mesa → Ploteo → Sublimación → Confección; a la vez Corte, que se junta en Sublimación → Listo para entrega\. 2 prendas: 2 18 · FUTHOMU02/.test(await p.innerText('#ad-ruta')),
    'muestra el recorrido de las adicionales: ' + await p.innerText('#ad-ruta'));
  await p.click('#ad-ok'); await p.waitForTimeout(3500);
  const a1 = pedido('COT-8100-1');
  ok(a1 && a1.prendas === 2 && JSON.stringify(a1.desglose) === '{"VINILO":true,"18 · FUTHOMU02":2}' && /^Adicional de COT-8100: 2 18 · FUTHOMU02, agregadas el 15\/12 \(el pedido iba en Sublimación\)\. 2 camisetas M/.test(a1.observaciones)
    && a1.estado_general === 'en_produccion' && a1.telas[0].prendas === 2, 'se crea COT-8100-1 con las 2 camisetas (y el vinilo), su detalle y su tela: ' + (a1 && a1.observaciones));
  const e1 = SUB.map(k => etapa(a1.id, k));
  ok(e1.every(e => e && e.estado === 'pendiente' && !e.fecha_inicio_real && e.fecha_limite >= '2026-12-15'), 'el adicional tiene todas sus etapas por hacer, con fechas desde hoy: ' + e1.map(e => e && e.etapa + ' ' + e.fecha_limite).join(', '));
  ok(etapa(50, 'SUBL').estado === 'en_proceso' && etapa(50, 'ARMADO').estado === 'terminado' && etapa(50, 'CORTE').estado === 'terminado' && pedido('COT-8100').prendas === 20, 'COT-8100 no se mueve: sigue en Sublimación, con sus 20 prendas');
  ok(DB.prod.planificacion_log.some(l => l.planificacion_id === 50 && l.accion === 'adicional' && /COT-8100-1: 2 18 · FUTHOMU02/.test(l.valor_nuevo)) && DB.prod.planificacion_log.some(l => l.planificacion_id === a1.id && l.accion === 'adicional_creado'),
    'queda en el historial de los dos pedidos');
  const mv = DB.prod.plan_insumos_mov.filter(m => m.cot === 'COT-8100-1');
  ok(mv.length === 1 && mv[0].cantidad === -0.6 && mv[0].insumo_id === 1, 'se descuenta del stock el estimado de tela de las 2 camisetas (0,6 kg de Pro)');
  await p.evaluate(() => { AREA_SEL = 'ARMADO'; irTab('area'); }); await p.waitForTimeout(900);
  ok(/COT-8100-1[\s\S]*＋ Adicional de COT-8100: 2 18 · FUTHOMU02/.test(await p.innerText('#view-area')), 'Armado de mesa: aparece COT-8100-1 marcado «Adicional de COT-8100»');
  await p.evaluate(() => { AREA_SEL = 'SUBL'; renderArea(); }); await p.waitForTimeout(600);
  ok(/＋ Tiene adicionales: COT-8100-1 \(2, en Armado de mesa y Corte\)/.test(await p.innerText('#view-area')), 'Sublimación: la tarjeta de COT-8100 avisa que tiene un adicional en Armado de mesa y Corte');
  // otro adicional que solo necesita confección
  await p.evaluate(() => abrirAdicional(50)); await p.waitForTimeout(500);
  await p.fill('#ad-n-0', '1'); await p.selectOption('#ad-etapa', 'CONFEC'); await p.click('#ad-ok'); await p.waitForTimeout(3000);
  const a2 = pedido('COT-8100-2');
  ok(a2 && ['ARMADO', 'CORTE', 'REVISION', 'PLOTEO', 'SUBL'].every(k => etapa(a2.id, k).estado === 'terminado' && etapa(a2.id, k).responsable === 'No aplica (adicional)') && etapa(a2.id, 'CONFEC').estado === 'pendiente' && etapa(a2.id, 'ENTREGA').estado === 'pendiente',
    'un adicional que parte en Confección: las etapas anteriores quedan «No aplica»');

  // 5 · pendiente de una prenda en un pedido ya entregado: vuelve solo esa prenda
  await p.evaluate(async () => { TAB = 'area'; AREA_SEL = 'TERMINADOS'; renderTabs(); await renderArea(); }); await p.waitForTimeout(900);
  await p.evaluate(() => verTerminado(60)); await p.waitForTimeout(900);
  ok(await p.isVisible('#modal button:has-text("Registrar pendiente (solo esas prendas)")'), 'Terminados: el pedido entregado tiene «Registrar pendiente (solo esas prendas)»');
  await p.click('#modal button:has-text("Reabrir")'); await p.waitForTimeout(900);
  ok(/Esto devuelve el pedido completo\. Si son solo algunas prendas o piezas por rehacer, usa Registrar pendiente/.test((await p.innerText('#modal')).replace(/\s+/g, ' ')), '«Devolver a una etapa» avisa que devuelve el pedido completo y ofrece el pendiente');
  await p.click('#modal a:has-text("Registrar pendiente")'); await p.waitForTimeout(1200);
  ok(/Registrar pendiente · COT-8200/.test(await p.innerText('#modal')), 'se abre el pendiente del pedido terminado');
  await p.selectOption('#pe-tipo', 'Error de sublimación'); await p.fill('#pe-motivo', 'camiseta N° 10 corrida'); await p.selectOption('#pe-etapa', 'SUBL'); await p.waitForTimeout(300);
  await p.click('#modal .btn.pri'); await p.waitForTimeout(2000);
  const pe = DB.prod.plan_pendientes.find(x => x.planificacion_id === 60);
  ok(pe && pe.etapa === 'SUBL' && pe.ruta === 'SUBL>CONFEC' && pe.cantidad === 1 && pedido('COT-8200').estado_general === 'entregado' && etapa(60, 'SUBL').estado === 'terminado',
    'queda un pendiente de 1 prenda en Sublimación (luego Confección); el pedido sigue terminado: ' + JSON.stringify(pe && { e: pe.etapa, r: pe.ruta }));
  await p.evaluate(() => { AREA_SEL = 'SUBL'; irTab('area'); }); await p.waitForTimeout(900);
  const vs = await p.innerText('#view-area');
  ok(/Pendientes por rehacer[\s\S]*COT-8200/.test(vs) && await p.isVisible('#view-area button:has-text("Listo, pasa a Confec")'), 'Sublimación lo ve como pendiente y al terminarlo pasa a Confección');
  await p.click('#view-area button:has-text("Listo, pasa a Confec")'); await p.waitForTimeout(1500);
  ok(DB.prod.plan_pendientes.find(x => x.planificacion_id === 60).etapa === 'CONFEC', 'el pendiente pasa a Confección');

  ok(!errores.length, 'sin errores JS ' + errores.join(' | '));
  await b.close();
  console.log(fallas ? fallas + ' FALLAS' : 'TODO OK'); process.exit(fallas ? 1 : 0);
})();
