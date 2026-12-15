// Áreas › Corte: cortes que se pueden unir (mismo molde en la misma tela entre pedidos en Corte), «Cortar juntos»
// (asigna el cortador a esos moldes y los deja en proceso) y «Registrar kilos del corte unido» (reparte lo pesado del
// tendido entre los pedidos según sus prendas: costeo y stock de cada uno).
// Bases simuladas (Producción y Fichas), con estado.
const { chromium, contexto } = require('./comun_movil');
let fallas = 0; const ok = (c, m) => { console.log((c ? 'OK   ' : 'FALLA') + ' ' + m); if (!c) fallas++; };
const ahora = '2026-12-15T15:00:00.000Z';   // fecha fija: la prueba no depende del día en que se corre
const moldes = require('./datos_moldes_catalogo.json').map(m => Object.assign({}, m));
const T = (molde, tela, insumo_id, prendas, kg) => ({ molde, tela, insumo_id, proveedor: tela === 'Pro' ? 'Lafayette' : 'Textil Sur', prendas, kg_prenda: kg });
const P = (id, cliente, desglose, telas, limite) => ({ id, cot: 'COT-' + (7000 + id), cliente, prendas: Object.values(desglose).reduce((s, n) => s + n, 0), desglose, telas,
  fecha_ingreso_ficha: '2026-12-10', fecha_entrega_cliente: '2027-01-15', fecha_termino_interno: '2027-01-10', tipo: 'normal', requiere_sublimacion: true, requiere_estampado: false,
  estado_general: 'en_produccion', created_at: ahora, limite });
const proys = [
  P(1, 'Club Uno', { '18 · FUTHOMU02': 10, '46 · BK-SH': 10 }, [T('18 · FUTHOMU02', 'Pro', 1, 10, 0.3), T('46 · BK-SH', 'Nacional', 2, 10, 0.2)], '2026-12-18'),
  P(2, 'Club Dos', { '18 · FUTHOMU02': 6, '46 · BK-SH': 6 }, [T('18 · FUTHOMU02', 'Pro', 1, 6, 0.3), T('46 · BK-SH', 'Nacional', 2, 6, 0.2)], '2026-12-22'),
  P(3, 'Club Tres', { '18 · FUTHOMU02': 4 }, [T('18 · FUTHOMU02', 'Pro', 1, 4, 0.3)], '2026-12-17'),
  P(4, 'Club Cuatro', { '18 · FUTHOMU02': 5 }, [T('18 · FUTHOMU02', 'Dry fit', 9, 5, 0.3)], '2026-12-17'),     // otra tela: no se une
  P(5, 'Club Cinco', { '46 · BK-SH': 3 }, [], '2026-12-19'),                                                    // sin tela conocida: posible
  P(6, 'Club Seis', { '30 · BKHOMU03': 8 }, [T('30 · BKHOMU03', 'Pro', 1, 8, 0.3)], '2026-12-16'),             // molde que nadie más lleva
  P(7, 'Club Siete', { '18 · FUTHOMU02': 7 }, [T('18 · FUTHOMU02', 'Pro', 1, 7, 0.3)], '2026-12-16'),           // ya cortado (kilos registrados)
  P(8, 'Club Ocho', { '18 · FUTHOMU02 · ML': 5 }, [T('18 · FUTHOMU02 · ML', 'Pro', 1, 5, 0.3)], '2026-12-16')];  // manga larga: otro tizado
const ETS = ['ARMADO', 'CORTE', 'REVISION', 'PLOTEO', 'SUBL', 'CONFEC', 'ENTREGA'];
let eid = 1; const etapas = [];
proys.forEach(p => ETS.forEach(k => etapas.push({ id: eid++, planificacion_id: p.id, etapa: k, estado: 'pendiente', fecha_limite: k === 'CORTE' ? p.limite : '2027-01-08', fecha_inicio_real: null, fecha_termino_real: null })));
const asignaciones = [{ id: 1, planificacion_id: 1, cot: 'COT-7001', etapa: 'CORTE', ejecutante_id: 1, ejecutante: 'Pedro Corte', tipo_prenda: '46 · BK-SH', cantidad: 10, created_at: ahora }];
const insumos = [{ id: 1, nombre: 'Pro', categoria: 'Tela', unidad: 'kg', precio: 9000, rendimiento: 3, stock: 50, activo: true },
  { id: 2, nombre: 'Nacional', categoria: 'Tela', unidad: 'm', precio: 2500, rendimiento: 4, stock: 200, activo: true },
  { id: 9, nombre: 'Dry fit', categoria: 'Tela', unidad: 'kg', precio: 8000, rendimiento: 3, stock: 20, activo: true }];
let costeo = [{ id: 1, planificacion_id: 7, cot: 'COT-7007', etapa: 'CORTE', molde: '18 · FUTHOMU02', tela: 'Pro', kg_cortado: 2.1, kg_merma: 0.2, prendas: 7 }], cid = 2;
let movs = [], mid = 1;
// Fichas: tallas de COT-7001 y COT-7002 (COT-7003 no tiene ficha)
const spec = { camiseta: { tela: 'Pro', moldes: { Masculino: 'FUTHOMU02|18' } }, short: { tela: 'Nacional', moldes: { Masculino: 'BK-SH|46' } } };
const fichasF = [{ id: 1, ref: 'COT-7001', proyecto: 'Uno', cliente: 'Club Uno', estado: 'abierto', created_at: ahora, items: [{ prenda: 'camiseta', cant: 10 }, { prenda: 'short', cant: 10 }], specs: spec, imagenes: [] },
  { id: 2, ref: 'COT-7002', proyecto: 'Dos', cliente: 'Club Dos', estado: 'abierto', created_at: ahora, items: [{ prenda: 'camiseta', cant: 6 }, { prenda: 'short', cant: 6 }], specs: spec, imagenes: [] }];
const dets = Array.from({ length: 10 }, (_, i) => ({ id: 'a' + i, ref: 'COT-7001', calce: 'Masculino', manga: 'Corta', tallas: { camiseta: i < 4 ? 'S' : 'M', short: i < 4 ? 'S' : 'M' }, created_at: ahora }))
  .concat(Array.from({ length: 6 }, (_, i) => ({ id: 'b' + i, ref: 'COT-7002', calce: 'Masculino', manga: 'Corta', tallas: { camiseta: 'L', short: 'L' }, created_at: ahora })));
const datos = { tablas: { planificacion: () => proys,
  plan_usuarios: [{ usuario: 'sean.duarte', nombre: 'Sean Duarte', rol: 'admin', roles: ['admin'], activo: true }],
  plan_ejecutantes: [{ id: 1, nombre: 'Pedro Corte', area: 'Corte', activo: true }, { id: 91, nombre: 'Ana Corte', area: 'Corte', activo: true }],
  plan_insumos_stock: insumos, moldes, fichas_tallas: fichasF, fichas_detalle: dets, catalogo_tecnico: [], pedidos: [] } };

(async () => {
  const b = await chromium.launch();
  const ctx = await contexto(b, datos, { viewport: { width: 1280, height: 900 }, isMobile: false, hasTouch: false, userAgent: undefined, deviceScaleFactor: 1 });
  const filtro = (u, filas) => { let r = filas; for (const [k, v] of u.searchParams) {
    if (['select', 'order', 'limit', 'offset', 'on_conflict'].includes(k)) continue;
    const m = v.match(/^(eq|in|neq)\.(.*)$/); if (!m) continue;
    const vals = m[1] === 'in' ? m[2].replace(/^\(|\)$/g, '').split(',').map(x => x.replace(/^"|"$/g, '')) : [m[2]];
    r = r.filter(x => m[1] === 'neq' ? !vals.includes(String(x[k])) : vals.includes(String(x[k]))); } return r; };
  const tablaViva = { plan_costeo: () => costeo, plan_insumos_mov: () => movs, planificacion_etapas: () => etapas, plan_asignaciones: () => asignaciones, plan_insumos: () => insumos };
  await ctx.route(/ygcsqrylpibhofvetdyh\.supabase\.co\/rest\/v1\/(plan_costeo|plan_insumos_mov|planificacion_etapas|plan_asignaciones|plan_insumos(?=\?|$))/, r => {
    const q = r.request(), u = new URL(q.url()), t = u.pathname.split('/').pop(), filas = tablaViva[t]();
    const d = q.postData() ? JSON.parse(q.postData()) : null;
    if (q.method() === 'GET') return r.fulfill({ contentType: 'application/json', body: JSON.stringify(filtro(u, filas)) });
    if (q.method() === 'DELETE') { filtro(u, filas).forEach(x => filas.splice(filas.indexOf(x), 1)); return r.fulfill({ contentType: 'application/json', body: '[]' }); }
    if (q.method() === 'PATCH') { filtro(u, filas).forEach(x => Object.assign(x, d)); return r.fulfill({ contentType: 'application/json', body: '[]' }); }
    const claves = (u.searchParams.get('on_conflict') || '').split(',').filter(Boolean);
    [].concat(d).forEach(x => { const ya = claves.length && filas.find(y => claves.every(k => String(y[k] ?? '') === String(x[k] ?? '')));
      if (ya) Object.assign(ya, x); else filas.push(Object.assign({ id: t === 'plan_costeo' ? cid++ : t === 'plan_asignaciones' ? 100 + mid++ : mid++, created_at: ahora }, x)); });
    return r.fulfill({ contentType: 'application/json', body: '[]' });
  });
  const p = await ctx.newPage(); await p.clock.setFixedTime(new Date(ahora)); const errores = [], dialogos = [];
  p.on('pageerror', e => errores.push(e.message)); p.on('dialog', x => { dialogos.push(x.message()); x.accept(); });
  await p.goto('https://planificacion-playmaker.netlify.app/#pmk_acceso=tok1'); await p.waitForTimeout(3000);
  await p.evaluate(() => { AREA_SEL = 'CORTE'; irTab('area'); }); await p.waitForTimeout(1500);
  const sug = async () => (await p.$$eval('#corte-unir .cu-sug', ds => ds.map(d => d.innerText.replace(/\s+/g, ' '))));

  // 1 · sugerencias: mismo molde en la misma tela; los mismos pedidos con otro molde en común, aparte y avisado
  let S = await sug();
  ok(S.length === 2 && /Cortes que se pueden unir/.test(await p.innerText('#corte-unir')), 'dos cortes que se pueden unir (' + S.length + ')');
  ok(/^COT-7003 \+ COT-7001 \+ COT-7002 · 3 pedidos · 20 prendas · cortar antes del 17\/12/.test(S[0]), 'la primera, la del límite más próximo: COT-7003, 7001 y 7002, 20 prendas, antes del 17/12: ' + S[0].slice(0, 90));
  ok(/18 · FUTHOMU02 · Camiseta · tela Pro — 20 prendas en un tendido/.test(S[0]) && /COT-7003: 4 · COT-7001: 10 \(S 4 · M 6\) · COT-7002: 6 \(L 6\)/.test(S[0]) && /Tallas del tendido: S 4 · M 6 · L 6/.test(S[0]),
    'camiseta 18 en Pro: las prendas de cada pedido con sus tallas (de la ficha) y las tallas del tendido');
  ok(/COT-7001 · Club Uno · límite 18\/12 \(se adelanta 1 día hábil\)/.test(S[0]) && /COT-7002 · Club Dos · límite 22\/12 \(se adelanta 3 días hábiles\)/.test(S[0]), 'cada pedido con su límite y cuántos días se adelanta');
  ok(/COT-7001 y COT-7002 también van juntos en 46 · BK-SH \(Nacional\)/.test(S[0]), 'avisa que 7001 y 7002 también comparten el short');
  ok(/^COT-7001 \+ COT-7002 · 2 pedidos · 16 prendas · cortar antes del 18\/12/.test(S[1]) && /46 · BK-SH · Short.* · tela Nacional — 16 prendas en un tendido/.test(S[1])
    && /También llevan este molde, sin tela confirmada: COT-7005/.test(S[1]), 'el short 46 en Nacional de 7001 y 7002 (16 prendas); el 7005 lleva el 46 sin tela confirmada: ' + S[1].slice(0, 160));
  const todo = S.join(' ');
  ok(!/COT-7004|COT-7006|COT-7007|COT-7008/.test(todo.replace(/sin tela confirmada: COT-7005/, '')), 'no se unen: otra tela (7004, Dry fit), un molde que nadie más lleva (7006), uno ya cortado (7007) ni la manga larga (7008)');

  if (process.env.FOTOS) await p.locator('#corte-unir').screenshot({ path: require('path').join(process.env.FOTOS, 'corte_unido_inicio.png') });
  // 2 · Cortar juntos: el cortador queda asignado a esos moldes en cada pedido y su corte en proceso
  await p.click('#corte-unir .cu-sug[data-cu="0"] button:has-text("Cortar juntos")'); await p.waitForTimeout(600);
  ok(/Cortar juntos · COT-7003 \+ COT-7001 \+ COT-7002/.test(await p.innerText('#modal')), 'se abre «Cortar juntos» con los tres pedidos');
  await p.selectOption('#cu-cort', '91'); await p.click('#modal .btn.pri'); await p.waitForTimeout(2000);
  const a18 = asignaciones.filter(a => a.etapa === 'CORTE' && a.tipo_prenda === '18 · FUTHOMU02');
  ok(a18.length === 3 && a18.every(a => a.ejecutante === 'Ana Corte') && a18.map(a => a.planificacion_id + ':' + a.cantidad).sort().join() === '1:10,2:6,3:4', 'Ana queda asignada a la camiseta 18 en los tres pedidos, con sus prendas');
  ok(asignaciones.some(a => a.planificacion_id === 1 && a.tipo_prenda === '46 · BK-SH' && a.ejecutante === 'Pedro Corte'), 'la asignación del short del 7001 (Pedro) no se toca');
  const ec = id => etapas.find(e => e.planificacion_id === id && e.etapa === 'CORTE');
  ok([1, 2, 3].every(id => ec(id).estado === 'en_proceso' && ec(id).responsable === 'Ana Corte') && ec(5).estado === 'pendiente', 'el corte de los tres queda en proceso con Ana; los demás siguen pendientes');
  S = await sug();
  ok(/En corte: Ana Corte/.test(S[0]) && /COT-7003 · Club Tres · límite 17\/12 · en proceso/.test(S[0]), 'la sugerencia muestra quién la está cortando');

  // 3 · kilos del corte unido: el tendido de Pro (6 kg + 0,6 de merma) se reparte por prendas
  await p.click('#corte-unir .cu-sug[data-cu="0"] button:has-text("Registrar kilos")'); await p.waitForTimeout(800);
  await p.fill('#cuk-c-0', '6'); await p.fill('#cuk-m-0', '0.6'); await p.waitForTimeout(200);
  const rep = (await p.innerText('#cuk-rep')).replace(/\s+/g, ' ');
  ok(/COT-7003 1,2 kg \+ 0,12 merma \(4 de 20 prendas\) · COT-7001 3 kg \+ 0,3 merma \(10 de 20 prendas\) · COT-7002 1,8 kg \+ 0,18 merma \(6 de 20 prendas\)/.test(rep)
    && await p.textContent('#cuk-p-0') === '9,1%', 'reparto en pantalla: 1,2 / 3 / 1,8 kg y la merma igual, según 4, 10 y 6 prendas (9,1% de merma): ' + rep);
  await p.click('#modal .btn.pri'); await p.waitForTimeout(3000);
  const cr = id => costeo.find(x => x.planificacion_id === id && x.etapa === 'CORTE' && x.molde === '18 · FUTHOMU02' && x.tela === 'Pro');
  ok(cr(3) && +cr(3).kg_cortado === 1.2 && +cr(3).kg_merma === 0.12 && cr(3).prendas === 4 && +cr(1).kg_cortado === 3 && cr(1).prendas === 10 && +cr(2).kg_cortado === 1.8 && +cr(2).kg_merma === 0.18,
    'cada pedido queda con su parte en el costeo (kilos, merma y prendas cortadas)');
  const mv = (id, ins) => movs.filter(m => m.planificacion_id === id && m.insumo_id === ins && m.tipo === 'consumo');
  ok(mv(1, 1).length === 1 && mv(1, 1)[0].cantidad === -3.3 && /Corte pesado/.test(mv(1, 1)[0].nota) && mv(1, 2).length === 1 && mv(1, 2)[0].cantidad === -8,
    'stock del 7001: Pro con lo pesado (−3,3 kg) y el short, aún sin pesar, con su estimado (2 kg = −8 m de Nacional)');
  ok(dialogos.some(d => /COT-7003 ya tiene todos sus moldes pesados/.test(d)) && ec(3).estado === 'terminado' && ec(1).estado === 'en_proceso', 'ofrece terminar el corte del 7003 (ya pesó todo) y lo termina; el 7001 sigue (le falta el short)');
  S = await sug();
  ok(S.length === 1 && /^COT-7001 \+ COT-7002/.test(S[0]) && !/también van juntos/.test(S[0]), 'queda solo el short de 7001 y 7002 (la camiseta ya está cortada)');

  // 4 · la búsqueda del plan no cambia las sugerencias
  await p.fill('#q-ar', '7006'); await p.waitForTimeout(1200);
  ok((await sug()).length === 1, 'buscar un pedido no esconde las sugerencias');
  await p.fill('#q-ar', ''); await p.waitForTimeout(600);
  if (process.env.FOTOS) await p.locator('#view-area').screenshot({ path: require('path').join(process.env.FOTOS, 'corte_unido.png') });

  ok(!errores.length, 'sin errores JS ' + errores.join(' | '));
  await b.close();
  console.log(fallas ? fallas + ' FALLAS' : 'TODO OK'); process.exit(fallas ? 1 : 0);
})();
