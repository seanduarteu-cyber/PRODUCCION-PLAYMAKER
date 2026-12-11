// Prospección de clientes (SQL 27A + Ventas › Prospección): de punta a punta contra un Postgres de verdad.
// La página habla con una base local que corre el SQL 27A tal cual, así se prueban juntos la pantalla, los
// disparadores del historial de etapas, los permisos de la llave pública y el enlace con las ventas.
// Requiere Postgres local (PGHOST/PGPORT; por defecto el socket /home/postgres, puerto 5499) con los roles anon y authenticated.
const { chromium } = require('/opt/node22/lib/node_modules/playwright');
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const HTML = fs.readFileSync(path.resolve(__dirname, '../sistemas/ventas/index.html'));
const SQL27 = fs.readFileSync(path.resolve(__dirname, '../sql/SQL_27A_VENTAS_prospeccion_crm.sql'), 'utf8');
const PSQL = process.env.PSQL || '/usr/lib/postgresql/16/bin/psql';
const PG = ['-h', process.env.PGHOST || '/home/postgres', '-p', process.env.PGPORT || '5499', '-U', 'postgres'];
const BASE = 'ventas_prueba_27a', OTRA = 'otra_prueba_27a';
const FOTOS = process.env.FOTOS || '';   // carpeta para guardar capturas (opcional)
let fallas = 0; const ok = (c, m) => { console.log((c ? 'OK   ' : 'FALLA') + ' ' + m); if (!c) fallas++; };
const psql = (sql, db = BASE) => execFileSync(PSQL, [...PG, '-d', db, '-q', '-At', '-v', 'ON_ERROR_STOP=1'], { input: sql, encoding: 'utf8', stdio: ['pipe', 'pipe', 'pipe'] }).trim();
const uno = sql => { const t = psql(sql).split('\n').pop(); return t ? JSON.parse(t) : null; };
const lit = v => '$J$' + String(v).replace(/\$J\$/g, '') + '$J$';
const error = sql => { try { psql(sql); return ''; } catch (e) { return String(e.stderr || e.message); } };
const op = club => uno(`select row_to_json(o) from crm_oportunidades o where club = ${lit(club)}`);
const hist = id => psql(`select string_agg(tipo || ':' || coalesce(etapa_de, '-') || '>' || coalesce(etapa_a, '-') || ':' || usuario || ':' || detalle, ' | ' order by id) from crm_actividades where oportunidad_id = ${id}`);
const ymd = d => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
const dia = n => { const d = new Date(); d.setDate(d.getDate() + n); return ymd(d); };

// ── Base de prueba: tablas de Ventas que usa la página ──
for (const db of [BASE, OTRA]) { psql(`drop database if exists ${db}`, 'postgres'); psql(`create database ${db}`, 'postgres'); }
psql(`create table pedidos (id bigint primary key, fecha date, cot text, cliente text, descripcion text, cantidad int, total numeric, neto numeric, saldo numeric, estado text,
    tipo_doc text, n_doc text, vendedor text, canal text, disenador text, abonos jsonb, docs jsonb, observaciones text, tipo_venta text, descuento_pct numeric, total_cotizacion numeric);
  create table gastos (id bigint primary key, fecha date, monto numeric, descripcion text, categoria text, proveedor text, metodo_pago text, observaciones text);
  create table proveedores (id bigint primary key, nombre text, centro_costo text, rut text, telefono text, email text, direccion text);
  grant all on pedidos, gastos, proveedores to anon;
  insert into pedidos (id, fecha, cot, cliente, descripcion, cantidad, total, neto, saldo, estado, vendedor, canal, abonos, docs) values
    (1, '2026-11-20', '1500', 'CLUB DEPORTIVO LOS ANDES', 'KIT DIAMANTE', 40, 2380000, 2000000, 0, 'Pagado', 'Sean Duarte', 'Referido', '[]', '[]'),
    (2, '2026-11-25', '1501', 'COLEGIO SAN JORGE', 'POLERONES', 60, 1190000, 1000000, 1190000, 'Sin abono', 'Javiera D''Orival', 'Cliente', '[]', '[]');`);

// ── SQL 27A ──
const enOtra = (() => { try { execFileSync(PSQL, [...PG, '-d', OTRA, '-q', '-At', '-v', 'ON_ERROR_STOP=1'], { input: SQL27, encoding: 'utf8', stdio: ['pipe', 'pipe', 'pipe'] }); return ''; } catch (e) { return String(e.stderr || e.message); } })();
ok(/No es la base de VENTAS/.test(enOtra) && psql(`select to_regclass('public.crm_oportunidades') is null`, OTRA) === 't', 'SQL 27A: en otra base se detiene sin crear nada');
ok(psql(SQL27).split('\n').pop() === 'SQL 27A listo', 'SQL 27A: corre en la base de Ventas');
ok(psql(SQL27).split('\n').pop() === 'SQL 27A listo', 'SQL 27A: se puede volver a correr');
ok(/permission denied/.test(error(`set role anon; delete from crm_oportunidades`)) && /permission denied/.test(error(`set role anon; update crm_actividades set detalle = 'x'`)) && /permission denied/.test(error(`set role anon; delete from crm_actividades`)),
  'la llave pública no borra oportunidades ni toca el historial');
ok(/violates check constraint/.test(error(`set role anon; insert into crm_oportunidades (club, etapa) values ('X', 'Ganadísima')`)), 'solo acepta las etapas del embudo');

// ── Supabase de mentira atendido por Postgres: lo justo de PostgREST que usa la página ──
const PK = { pedidos: 'id', gastos: 'id', proveedores: 'id', crm_oportunidades: 'id', crm_actividades: 'id' };
let sin27 = true; const llamadas = [];
function filtros(u) {
  const w = [];
  for (const [c, v] of u.searchParams) { if (['select', 'order', 'limit', 'offset', 'on_conflict'].includes(c)) continue; const m = v.match(/^eq\.(.*)$/); if (m) w.push(`"${c}" = ${lit(m[1])}`); }
  return w.length ? ' where ' + w.join(' and ') : '';
}
function atender(req, u) {
  const m = u.pathname.match(/^\/rest\/v1\/(rpc\/)?([a-z_0-9]+)$/); if (!m) return [404, { message: 'ruta' }];
  const t = m[2], met = req.method();
  llamadas.push(met + ' ' + t);
  if (m[1]) return [404, { code: 'PGRST202', message: 'no existe la función ' + t }];
  if ((sin27 && /^crm_/.test(t)) || psql(`select to_regclass(${lit('public.' + t)}) is null`) === 't') return [404, { code: 'PGRST205', message: 'Could not find the table public.' + t }];
  if (met === 'GET') {
    const orden = (u.searchParams.get('order') || '').split(',').filter(Boolean).map(o => { const [c, d] = o.split('.'); return `"${c}" ${d === 'desc' ? 'desc' : 'asc'}`; }).join(', ');
    let lim = ''; const r = req.headers()['range']; if (r) { const [a, z] = r.split('-').map(Number); lim = ` limit ${z - a + 1} offset ${a}`; }
    return [200, uno(`set role anon; select coalesce(jsonb_agg(x), '[]') from (select * from public.${t}${filtros(u)}${orden ? ' order by ' + orden : ''}${lim}) x`)];
  }
  if (met === 'POST') {
    const body = JSON.parse(req.postData()); const filas = Array.isArray(body) ? body : [body]; const cols = Object.keys(filas[0]).map(c => `"${c}"`);
    const conflicto = /merge-duplicates/.test(req.headers()['prefer'] || '') ? ` on conflict ("${PK[t]}") do update set ${cols.filter(c => c !== `"${PK[t]}"`).map(c => `${c} = excluded.${c}`).join(', ')}` : '';
    const res = uno(`set role anon; with x as (insert into public.${t} (${cols}) select ${cols} from json_populate_recordset(null::public.${t}, ${lit(JSON.stringify(filas))})${conflicto} returning *) select coalesce(jsonb_agg(x), '[]') from x`);
    return [201, /return=representation/.test(req.headers()['prefer'] || '') ? res : null];
  }
  if (met === 'PATCH') {
    const body = JSON.parse(req.postData()); const cols = Object.keys(body).map(c => `"${c}"`);
    psql(`set role anon; update public.${t} set (${cols}) = (select ${cols} from json_populate_record(null::public.${t}, ${lit(JSON.stringify(body))}))${filtros(u)}`);
    return [204, null];
  }
  if (met === 'DELETE') { psql(`set role anon; delete from public.${t}${filtros(u)}`); return [204, null]; }
  return [405, null];
}

(async () => {
  const b = await chromium.launch();
  async function abrir(viewport, sesion) {
    const ctx = await b.newContext({ viewport: viewport || { width: 1360, height: 900 }, serviceWorkers: 'block', acceptDownloads: true });
    await ctx.route('**/*', async r => {
      const req = r.request(), u = new URL(req.url());
      if (u.host === 'ventas-playmaker.netlify.app') return r.fulfill({ body: HTML, contentType: 'text/html' });
      if (u.host === 'ygcsqrylpibhofvetdyh.supabase.co') {
        // usuarios de Planificación: solo los activos (los pide así) y con su perfil
        if (/plan_usuarios/.test(u.pathname)) return r.fulfill({ contentType: 'application/json', body: JSON.stringify(u.searchParams.get('activo') === 'eq.true' ? [
          { nombre: 'Ana Fichas', rol: 'fichas', roles: ['fichas'] }, { nombre: 'Pía Dos Perfiles', rol: 'fichas', roles: ['fichas', 'ventas'] },
          { nombre: 'Sebastián Lazo', rol: 'ventas', roles: ['ventas'] }, { nombre: 'Sean Duarte', rol: 'admin', roles: ['admin'] }] : []) });
        return r.fulfill({ contentType: 'application/json', body: JSON.stringify(/plan_sesion/.test(u.pathname) ? (sesion || { usuario: 'sean.duarte', nombre: 'Sean Duarte', rol: 'admin', roles: ['admin'] }) : []) });
      }
      if (u.host === 'nnisdusdujcpkrbjqnhe.supabase.co') {
        let st, body;
        try { [st, body] = atender(req, u); } catch (e) { st = 400; body = { message: String(e.stderr || e.message).slice(0, 300) }; }
        return r.fulfill({ status: st, contentType: 'application/json', body: body == null ? '' : JSON.stringify(body) });
      }
      if (/fonts/.test(u.host)) return r.fulfill({ body: '' });
      return r.abort();
    });
    const p = await ctx.newPage(); p.errores = []; p.dialogos = [];
    p.on('pageerror', e => p.errores.push(e.message)); p.on('dialog', d => { p.dialogos.push(d.message()); d.accept(); });
    await p.goto('https://ventas-playmaker.netlify.app/#pmk_acceso=tok1');
    await p.waitForFunction(() => typeof DB !== 'undefined' && DB.length >= 2, null, { timeout: 30000 });
    return p;
  }
  const p = await abrir();
  const texto = async sel => (await p.textContent(sel)).replace(/\s+/g, ' ');
  const esperar = ms => p.waitForTimeout(ms || 400);

  // ── Vendedores con usuario Playmaker (perfil «Vendedor (Ventas)» en Planificación): aparecen solos ──
  await p.waitForFunction(() => VENDEDORES_PLAN.length > 0, null, { timeout: 10000 });
  const vendOpts = await p.$$eval('#f-vendedor option', os => os.map(o => o.value));
  ok(vendOpts.includes('Sebastián Lazo') && vendOpts.includes('Pía Dos Perfiles') && !vendOpts.includes('Ana Fichas') && vendOpts.includes("Javiera D'Orival") && vendOpts.filter(v => v === 'Sean Duarte').length === 1,
    'la lista de vendedores suma a los usuarios con perfil «Vendedor (Ventas)» (Sebastián Lazo, Pía con dos perfiles), no a los de otros perfiles, sin repetir: ' + vendOpts.join(', '));
  ok(!(await p.$$eval('#login-user option', os => os.map(o => o.value))).includes('Sebastián Lazo'), 'la entrada con clave anterior de Ventas no lo lista (no tiene esa clave)');
  await p.evaluate(() => abrirGestorVendedores());
  const gestor = (await p.innerText('#modal-vend-body')).replace(/\s+/g, ' ');
  ok(/Sebastián Lazo Usuario Playmaker en Planificación/.test(gestor) && await p.$$eval('#modal-vend-body .btn-danger', b => b.length) === 4,
    '«+ Gestionar» lo muestra como usuario Playmaker, sin botón para borrarlo (se quita desde Planificación): ' + gestor.slice(0, 160));
  await p.evaluate(() => closeGestorVend());
  ok(await p.evaluate(() => JSON.parse(localStorage.getItem('pmk_vendedores') || '[]').includes('Sebastián Lazo')) === false, 'no se copia a la lista de este navegador');

  // ── Sin el SQL 27A la pestaña avisa qué correr ──
  ok(await p.evaluate(() => [...document.querySelectorAll('nav button')].map(b => b.textContent.trim()).indexOf('Prospección')) === 2, 'la pestaña Prospección está en el menú, después de Pedidos');
  await p.click('nav button:has-text("Prospección")'); await esperar();
  ok(await p.isVisible('#view-prospeccion') && /Falta preparar la base de Ventas/.test(await texto('#crm-cuerpo')) && /SQL_27A_VENTAS_prospeccion_crm\.sql/.test(await texto('#crm-cuerpo')), 'sin el SQL 27A avisa qué archivo correr');
  sin27 = false;
  await p.click('#crm-cuerpo button:has-text("Reintentar")'); await esperar();
  ok(/Sin oportunidades/.test(await texto('#crm-cuerpo')) && /Oportunidades abiertas\s*0/.test(await texto('#crm-kpis')), 'con el SQL 27A parte vacío: embudo y KPIs en cero');

  // ── Nueva oportunidad desde el formulario ──
  await p.click('button:has-text("+ Nueva oportunidad")');
  ok(await p.inputValue('#crm-vendedor') === 'Sean Duarte', 'el vendedor parte con quien está conectado');
  await p.click('#crm-guardar'); await esperar(200);
  ok(/Indica el club/.test(await texto('#crm-form-alerta')), 'el club es obligatorio');
  await p.fill('#crm-club', 'Club Deportivo Los Andes'); await p.fill('#crm-pedido', '40 kits de fútbol temporada 2027');
  await p.fill('#crm-monto', '2000000'); await p.fill('#crm-prendas', '40'); await p.selectOption('#crm-origen', 'Referido');
  await p.fill('#crm-campana', 'Temporada 2027'); await p.fill('#crm-contacto', 'Pedro Soto, presidente'); await p.fill('#crm-telefono', '9 1234 5678');
  await p.fill('#crm-prox', 'Enviar cotización'); await p.fill('#crm-proxf', dia(2));
  await p.click('#crm-guardar'); await esperar(700);
  const andes = op('Club Deportivo Los Andes');
  ok(andes && andes.etapa === 'Nueva' && +andes.monto === 2000000 && andes.prendas === 40 && andes.creado_por === 'Sean Duarte' && andes.proxima_fecha === dia(2) && andes.campana === 'Temporada 2027',
    'guardada en la base con quién la creó (' + JSON.stringify(andes && { etapa: andes.etapa, monto: andes.monto, creado_por: andes.creado_por }) + ')');
  ok(hist(andes.id) === 'etapa:->Nueva:Sean Duarte:Oportunidad creada', 'el historial anota la creación (' + hist(andes.id) + ')');
  ok(await p.isVisible('#crm-capa-ficha') && /Historial/.test(await texto('#crm-capa-ficha')) && /Oportunidad creada/.test(await texto('#crm-historial')) && /wa\.me\/56912345678/.test(await p.innerHTML('#crm-capa-ficha')),
    'la ficha queda abierta con su historial y el enlace a WhatsApp');
  if (FOTOS) await p.locator('#crm-capa-ficha .capa-caja').screenshot({ path: path.join(FOTOS, 'prospeccion_ficha.png') });
  await p.click('#crm-capa-ficha .close-btn');

  // otras oportunidades (como si las hubiera ingresado el equipo)
  psql(`set role anon; insert into crm_oportunidades (club, pedido, etapa, vendedor, monto, prendas, origen, proxima_accion, proxima_fecha, creado_por, actualizado_por) values
    ('Colegio San Jorge', 'Polerones generación 2027', 'Nueva', 'Javiera D''Orival', 1000000, 60, 'Heat / Instagram', 'Llamar para ver tallas', '${dia(-1)}', 'Javiera D''Orival', 'Javiera D''Orival'),
    ('Club Atlético Norte', 'Camisetas de arquero', 'Nueva', 'Sean Duarte', 500000, 12, 'Evento / torneo', '', null, 'Sean Duarte', 'Sean Duarte'),
    ('Academia Estancada', 'Buzos', 'En negociación', 'Sean Duarte', 800000, 30, 'Referido', 'Esperar respuesta', '${dia(5)}', 'Sean Duarte', 'Sean Duarte');
    reset role; update crm_oportunidades set etapa_at = now() - interval '20 days', created_at = now() - interval '120 days' where club = 'Academia Estancada';`);
  await p.click('button:has-text("Actualizar")'); await esperar(600);
  const kpis = await texto('#crm-kpis');
  ok(/Oportunidades abiertas\s*4\s*\$4\.300\.000 neto en gestión/.test(kpis) && /Pipeline ponderado\s*\$910\.000/.test(kpis) && /Seguimientos vencidos\s*1\s*hoy: 0 · sin próxima acción: 1/.test(kpis),
    'KPIs: 4 abiertas, $4,3 MM en gestión, ponderado $910.000 (10 % de 3,5 MM + 70 % de 0,8 MM), 1 vencido (' + kpis + ')');
  const col = et => texto(`.crm-col[data-etapa="${et}"]`);
  ok(/Nueva\s*3/.test(await col('Nueva')) && /En negociación\s*1/.test(await col('En negociación')) && /20 días en la etapa/.test(await col('En negociación')), 'embudo: 3 nuevas y la estancada avisa sus 20 días');
  ok(/Vencida: Llamar para ver tallas/.test(await col('Nueva')) && /Sin próxima acción/.test(await col('Nueva')), 'las tarjetas muestran el seguimiento vencido y la que no tiene próxima acción');
  if (FOTOS) await p.screenshot({ path: path.join(FOTOS, 'prospeccion_embudo.png'), fullPage: true });

  // ── Mover de etapa: con «Mover a…» y arrastrando ──
  await p.selectOption(`.crm-card[data-id="${andes.id}"] select`, 'Cotización enviada'); await esperar(600);
  ok(op('Club Deportivo Los Andes').etapa === 'Cotización enviada' && /etapa:Nueva>Cotización enviada:Sean Duarte:/.test(hist(andes.id)), '«Mover a…» cambia la etapa y queda en el historial con quién lo hizo');
  const jorge = op('Colegio San Jorge');
  await p.locator(`.crm-card[data-id="${jorge.id}"]`).dragTo(p.locator('.crm-col[data-etapa="Contactada"]')); await esperar(600);
  ok(op('Colegio San Jorge').etapa === 'Contactada' && /etapa:Nueva>Contactada:Sean Duarte/.test(hist(jorge.id)), 'arrastrar la tarjeta a otra columna también la mueve');

  // ── Seguimiento: registrar el contacto y la próxima acción ──
  await p.click('[data-crm="seguimiento"]'); await esperar(200);
  const seg = await texto('#crm-cuerpo');
  ok(/Vencidas · 1.*Colegio San Jorge/.test(seg) && /Próximos 7 días · 2/.test(seg) && /Sin próxima acción · 1.*Club Atlético Norte/.test(seg), 'seguimiento agrupa vencidas, próximos 7 días y sin próxima acción');
  await p.click('#crm-cuerpo tr:has-text("Colegio San Jorge") button:has-text("Registrar contacto")');
  await p.selectOption('#crm-at', 'whatsapp'); await p.fill('#crm-ad', 'Pidió muestras de tela'); await p.fill('#crm-apa', 'Llevar muestras'); await p.fill('#crm-apf', dia(3));
  await p.click('#crm-capa-contacto button:has-text("Guardar")'); await esperar(600);
  const j2 = op('Colegio San Jorge');
  ok(j2.proxima_fecha === dia(3) && j2.proxima_accion === 'Llevar muestras' && /whatsapp:->-:Sean Duarte:Pidió muestras de tela/.test(hist(jorge.id)), 'el contacto queda en el historial y mueve la próxima acción');
  ok(!/Vencidas/.test(await texto('#crm-cuerpo')) && /Seguimiento\s*$/.test((await texto('[data-crm="seguimiento"]')).trim()), 'ya no hay seguimientos vencidos');

  // ── Perdida: exige motivo ──
  await p.click('[data-crm="embudo"]'); await esperar(200);
  const norte = op('Club Atlético Norte');
  await p.selectOption(`.crm-card[data-id="${norte.id}"] select`, 'Perdida'); await esperar(200);
  ok(await p.isVisible('#crm-capa-motivo'), 'al pasar a Perdida pide el motivo');
  await p.click('#crm-capa-motivo button:has-text("Marcar perdida")'); await esperar(200);
  ok(op('Club Atlético Norte').etapa === 'Nueva' && /motivo/.test(p.dialogos.pop() || ''), 'sin motivo no la marca perdida');
  await p.selectOption('#crm-mot', 'Precio'); await p.fill('#crm-mot-det', 'otra marca $2.000 menos por prenda');
  await p.click('#crm-capa-motivo button:has-text("Marcar perdida")'); await esperar(600);
  const n2 = op('Club Atlético Norte');
  ok(n2.etapa === 'Perdida' && n2.motivo_perdida === 'Precio: otra marca $2.000 menos por prenda' && n2.cerrada_at && /etapa:Nueva>Perdida:Sean Duarte:Motivo: Precio: otra marca/.test(hist(norte.id)), 'perdida con motivo, fecha de cierre e historial');

  // ── Ganada: enlazar una venta ya registrada ──
  await p.selectOption(`.crm-card[data-id="${andes.id}"] select`, 'Ganada'); await esperar(300);
  const opciones = await p.$$eval('#crm-elegir-venta button', bs => bs.map(x => x.textContent.replace(/\s+/g, ' ')));
  ok(/COT 1500 · CLUB DEPORTIVO LOS ANDES.*mismo club/.test(opciones[0] || ''), 'al ganar propone primero la venta del mismo club (' + opciones[0] + ')');
  if (FOTOS) await p.locator('#crm-capa-ganar .capa-caja').screenshot({ path: path.join(FOTOS, 'prospeccion_ganada.png') });
  await p.click('#crm-elegir-venta button:has-text("COT 1500")'); await esperar(700);
  const a3 = op('Club Deportivo Los Andes');
  ok(a3.etapa === 'Ganada' && a3.cot === '1500' && a3.cerrada_at && /etapa:Cotización enviada>Ganada:Sean Duarte:.*nota:->-:Sean Duarte:Venta enlazada: COT 1500/.test(hist(andes.id)), 'ganada y enlazada a la COT 1500 (' + hist(andes.id) + ')');

  // ── Ganada: registrar la venta nueva desde la oportunidad ──
  await p.selectOption(`.crm-card[data-id="${jorge.id}"] select`, 'Ganada'); await esperar(300);
  await p.click('#crm-capa-ganar button:has-text("Registrar la venta ahora")'); await esperar(300);
  ok(await p.isVisible('#view-nuevo') && await p.inputValue('#f-cliente') === 'COLEGIO SAN JORGE' && await p.inputValue('#f-cantidad') === '60' && await p.inputValue('#f-vendedor') === "Javiera D'Orival"
    && await p.inputValue('#f-canal') === 'Heat' && await p.inputValue('#f-subcanal') === 'Instagram' && /queda Ganada/.test(await texto('#f-crm-aviso')),
    'Nuevo pedido llega precargado (cliente, cantidad, vendedora, canal Heat / Instagram) y avisa que la oportunidad se enlaza');
  ok(op('Colegio San Jorge').etapa === 'Contactada', 'mientras no se guarde la venta, la oportunidad sigue en su etapa');
  await p.fill('#f-cot', '1502'); await p.fill('#f-total', '1190000');
  await p.click('#view-nuevo button:has-text("Guardar pedido")'); await esperar(1500);
  const j3 = op('Colegio San Jorge');
  ok(psql(`select cliente || '|' || total from pedidos where cot = '1502'`) === 'COLEGIO SAN JORGE|1190000' && j3.etapa === 'Ganada' && j3.cot === '1502' && /Venta registrada: COT 1502/.test(hist(jorge.id)),
    'al guardar el pedido la oportunidad queda Ganada con su COT (' + JSON.stringify({ etapa: j3.etapa, cot: j3.cot }) + ')');
  ok(await p.evaluate(() => CRM_VENTA_DESDE === null) && (await texto('#f-crm-aviso')).trim() === '', 'el enlace se usa una sola vez');

  // ── No se puede enlazar la misma venta a dos oportunidades ──
  await p.click('nav button:has-text("Prospección")'); await esperar(400);
  const est = op('Academia Estancada');
  await p.evaluate(id => crmAbrir(id), est.id);
  await p.selectOption('#crm-etapa', 'Ganada'); await p.fill('#crm-cot', '1500'); await p.click('#crm-guardar'); await esperar(300);
  ok(/ya está enlazada a «Club Deportivo Los Andes»/.test(await texto('#crm-form-alerta')) && op('Academia Estancada').etapa === 'En negociación', 'una COT ya enlazada no se enlaza a otra oportunidad');
  await p.click('#crm-capa-ficha .close-btn');

  // ── Indicadores ──
  await p.click('[data-crm="indicadores"]'); await esperar(300);
  const ind = await texto('#crm-ind-kpis');
  ok(/Creadas\s*3/.test(ind) && /Ganadas\s*2/.test(ind) && /Tasa de cierre\s*67%\s*2 ganadas de 3 cerradas/.test(ind) && /Vendido real\s*\$3\.000\.000\s*neto de 2 ventas enlazadas/.test(ind) && /Ticket promedio\s*\$1\.500\.000/.test(ind),
    'últimos 90 días: 3 creadas, 2 ganadas, tasa 67 %, vendido real $3 MM y ticket $1,5 MM (' + ind + ')');
  const conv = await texto('#crm-embudo-conv');
  ok(/Nueva\s*3\s*100%/.test(conv) && /Contactada\s*2\s*67% de la anterior/.test(conv) && /Cotización enviada\s*2\s*100% de la anterior/.test(conv) && /Ganada\s*2/.test(conv),
    'embudo de conversión desde el historial: 3 → 2 → 2 → 2 → 2 (' + conv + ')');
  const vend = await texto('#crm-tabla-vend');
  ok(/Sean Duarte\s*1\s*\$800\.000\s*2\s*1\s*1\s*50%\s*\$2\.000\.000\s*\$2\.000\.000\s*0\s*0/.test(vend) && /Javiera D'Orival\s*0\s*\$0\s*1\s*1\s*0\s*100%\s*\$1\.000\.000\s*\$1\.000\.000\s*1\s*0/.test(vend),
    'por vendedor: abiertas, creadas, ganadas, perdidas, tasa, estimado, real y contactos (' + vend + ')');
  ok(/Referido.*Evento \/ torneo.*Heat \/ Instagram/.test(await texto('#crm-tabla-origen')) && /Precio\s*1\s*\$500\.000/.test(await texto('#crm-motivos')) && /WhatsApp\s*1/.test(await texto('#crm-actividad')),
    'por origen, motivos de pérdida y actividad del equipo');
  ok(/Estancadas.*Academia Estancada\s*En negociación\s*20/.test(await texto('#crm-cuerpo')), 'lista las estancadas con sus días');
  if (FOTOS) await p.screenshot({ path: path.join(FOTOS, 'prospeccion_indicadores.png'), fullPage: true });
  await p.click('#crm-cuerpo .canal-chip:has-text("Todo")'); await esperar(200);
  ok(/Creadas\s*4/.test(await texto('#crm-ind-kpis')), 'con «Todo» cuenta también la creada hace 120 días');
  await p.click('#crm-cuerpo .canal-chip:has-text("Mes pasado")'); await esperar(200);
  ok(/Creadas\s*\d/.test(await texto('#crm-ind-kpis')) && p.errores.length === 0, 'cambiar el período no da errores');

  // ── Filtro por vendedor ──
  await p.click('#crm-cuerpo .canal-chip:has-text("Últimos 90 días")'); await esperar(200);
  await p.selectOption('#crm-fv', "Javiera D'Orival"); await esperar(200);
  ok(/Oportunidades abiertas\s*0/.test(await texto('#crm-kpis')) && /Ganadas\s*1/.test(await texto('#crm-ind-kpis')), 'el filtro por vendedor recalcula KPIs e indicadores');
  await p.selectOption('#crm-fv', ''); await esperar(200);

  // ── Lista, búsqueda, CSV y archivar ──
  await p.click('[data-crm="lista"]'); await esperar(200);
  ok((await p.$$('#crm-tabla tbody tr')).length === 4, 'la lista muestra las 4 oportunidades');
  await p.fill('#crm-q', 'andes'); await esperar(200);
  ok((await p.$$('#crm-tabla tbody tr')).length === 1 && await p.inputValue('#crm-q') === 'andes', 'buscar filtra sin perder lo escrito');
  await p.fill('#crm-q', ''); await esperar(200);
  const [descarga] = await Promise.all([p.waitForEvent('download'), p.click('button:has-text("Descargar CSV")')]);
  const csv = fs.readFileSync(await descarga.path(), 'utf8');
  ok(/^﻿id;club;pedido;etapa/.test(csv) && /Club Deportivo Los Andes;40 kits de fútbol temporada 2027;Ganada/.test(csv) && /"Precio: otra marca \$2\.000 menos por prenda"|Precio: otra marca/.test(csv) && descarga.suggestedFilename().startsWith('prospeccion_'),
    'el CSV trae todas las columnas (abre bien en Excel)');
  await p.click('#crm-tabla tr:has-text("Academia Estancada")'); await esperar(200);
  await p.click('#crm-capa-ficha button:has-text("Archivar")'); await esperar(600);
  ok(op('Academia Estancada').activa === false && (await p.$$('#crm-tabla tbody tr')).length === 3, 'archivar la saca de la lista (no se borra)');
  await p.click('#crm-capa-ficha .close-btn');
  await p.check('#crm-cuerpo input[type=checkbox]'); await esperar(200);
  ok((await p.$$('#crm-tabla tbody tr')).length === 4 && /Archivada/.test(await texto('#crm-tabla')), '«Ver archivadas» la muestra marcada');
  await p.click('[data-crm="embudo"]'); await esperar(200);
  ok(!/Academia Estancada/.test(await texto('#crm-cuerpo')), 'la archivada no aparece en el embudo');
  ok(p.errores.length === 0, 'sin errores en la página' + (p.errores.length ? ': ' + p.errores.join(' / ') : ''));

  // ── Un vendedor nuevo entra y queda elegido en «Nuevo pedido» ──
  const sv = await abrir(null, { usuario: 'sebastian.lazo', nombre: 'Sebastián Lazo', rol: 'ventas', roles: ['ventas'] });
  await sv.waitForFunction(() => VENDEDORES_PLAN.length > 0, null, { timeout: 10000 }); await sv.waitForTimeout(800);
  ok(await sv.inputValue('#f-vendedor') === 'Sebastián Lazo' && /Sebasti/.test(await sv.textContent('#header-user'))
    && !(await sv.evaluate(() => [...document.querySelectorAll('nav button')].some(b => b.textContent.trim() === 'Gastos' && getComputedStyle(b).display !== 'none'))) && sv.errores.length === 0,
    'Sebastián Lazo (perfil Vendedor) entra a Ventas, queda elegido como vendedor en «Nuevo pedido» y no ve Gastos');
  await sv.evaluate(() => showView('prospeccion')); await sv.waitForTimeout(600);
  ok(await sv.evaluate(() => crmVendedorDefecto()) === 'Sebastián Lazo', 'y en Prospección sus oportunidades nuevas parten a su nombre');

  // ── Celular ──
  const m = await abrir({ width: 390, height: 844 });
  await m.click('nav button:has-text("Prospección")'); await m.waitForTimeout(600);
  const ancho = await m.evaluate(() => document.documentElement.scrollWidth);
  ok(ancho <= 392 && await m.isVisible('.crm-col[data-etapa="Nueva"]'), 'celular: el embudo se desliza dentro de su recuadro sin desbordar la página (' + ancho + ' px)');
  if (FOTOS) await m.screenshot({ path: path.join(FOTOS, 'prospeccion_celular.png') });
  await m.evaluate(id => crmAbrir(id), jorge.id); await m.waitForTimeout(200);
  const caja = await m.locator('#crm-capa-ficha .capa-caja').boundingBox();
  ok(caja && caja.width >= 389 && m.errores.length === 0, 'celular: la ficha ocupa la pantalla completa');
  if (FOTOS) await m.screenshot({ path: path.join(FOTOS, 'prospeccion_celular_ficha.png') });

  await b.close();
  for (const db of [BASE, OTRA]) psql(`drop database if exists ${db}`, 'postgres');
  console.log(fallas ? `\n${fallas} FALLA(S)` : '\nTodo OK');
  process.exit(fallas ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
