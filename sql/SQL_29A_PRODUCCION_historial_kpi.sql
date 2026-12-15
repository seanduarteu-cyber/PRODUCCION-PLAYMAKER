-- SQL 29A · base de PRODUCCIÓN (ygcsqrylpibhofvetdyh) · SQL Editor → New query → pegar todo → Run
-- Historial para los KPIs de producción (Gerencia › KPIs de producción: tiempos promedio por área, espera, plazo,
-- rehacer). A los 90 días de su ingreso, de cada pedido terminado se borra el detalle (etapas, pendientes…). Desde este
-- SQL, Planificación copia antes sus etapas (fechas reales y plan) y sus pendientes a dos tablas nuevas, para medir los
-- tiempos mes a mes sin perder historia. Si no logra copiarlas, ese día no borra ese pedido (lo intenta al día siguiente).
-- LO ÚNICO QUE TOCA: crea plan_kpi_etapas y plan_kpi_pendientes. No cambia ni borra datos. Se puede volver a correr.

begin;

do $$
begin
  if to_regclass('public.planificacion_etapas') is null then
    raise exception 'No es la base de PRODUCCIÓN (falta la tabla planificacion_etapas). No se cambió nada.';
  end if;
end $$;

-- una fila por etapa de cada pedido archivado
create table if not exists public.plan_kpi_etapas (
  id bigserial primary key,
  planificacion_id bigint not null,
  cot text,
  cliente text,
  prendas integer,
  tipo text,
  requiere_sublimacion boolean,
  requiere_estampado boolean,
  fecha_ingreso date,
  fecha_entrega_cliente date,
  etapa text not null,
  estado text,
  fecha_limite date,
  dias_asignados integer,
  fecha_inicio_real timestamptz,
  fecha_termino_real timestamptz,
  responsable text,
  archivado_at timestamptz not null default now(),
  unique (planificacion_id, etapa)
);
create index if not exists plan_kpi_etapas_termino on public.plan_kpi_etapas (fecha_termino_real);
comment on table public.plan_kpi_etapas is 'Etapas de los pedidos terminados, copiadas antes de la limpieza de los 90 días (KPIs de producción)';

-- una fila por pendiente (prendas o piezas por rehacer) de cada pedido archivado
create table if not exists public.plan_kpi_pendientes (
  id bigserial primary key,
  pendiente_id bigint unique,
  planificacion_id bigint,
  cot text,
  tipo_pendiente text,
  tipo_prenda text,
  cantidad integer,
  detectado_en text,
  etapa text,
  estado text,
  creado_at timestamptz,
  archivado_at timestamptz not null default now()
);
create index if not exists plan_kpi_pendientes_creado on public.plan_kpi_pendientes (creado_at);
comment on table public.plan_kpi_pendientes is 'Pendientes de los pedidos terminados, copiados antes de la limpieza de los 90 días (KPIs de producción)';

alter table public.plan_kpi_etapas enable row level security;
alter table public.plan_kpi_pendientes enable row level security;
-- se leen y se agregan; no se borran desde los sistemas
drop policy if exists plan_kpi_etapas_leer on public.plan_kpi_etapas;
create policy plan_kpi_etapas_leer on public.plan_kpi_etapas for select to anon, authenticated using (true);
drop policy if exists plan_kpi_etapas_guardar on public.plan_kpi_etapas;
create policy plan_kpi_etapas_guardar on public.plan_kpi_etapas for insert to anon, authenticated with check (true);
drop policy if exists plan_kpi_etapas_actualizar on public.plan_kpi_etapas;
create policy plan_kpi_etapas_actualizar on public.plan_kpi_etapas for update to anon, authenticated using (true) with check (true);
drop policy if exists plan_kpi_pendientes_leer on public.plan_kpi_pendientes;
create policy plan_kpi_pendientes_leer on public.plan_kpi_pendientes for select to anon, authenticated using (true);
drop policy if exists plan_kpi_pendientes_guardar on public.plan_kpi_pendientes;
create policy plan_kpi_pendientes_guardar on public.plan_kpi_pendientes for insert to anon, authenticated with check (true);
drop policy if exists plan_kpi_pendientes_actualizar on public.plan_kpi_pendientes;
create policy plan_kpi_pendientes_actualizar on public.plan_kpi_pendientes for update to anon, authenticated using (true) with check (true);
grant select, insert, update on public.plan_kpi_etapas, public.plan_kpi_pendientes to anon, authenticated;
grant usage, select on sequence public.plan_kpi_etapas_id_seq, public.plan_kpi_pendientes_id_seq to anon, authenticated;

notify pgrst, 'reload schema';

commit;

-- Revisión: debe decir «SQL 29A listo»
select case when to_regclass('public.plan_kpi_etapas') is not null and to_regclass('public.plan_kpi_pendientes') is not null
            then 'SQL 29A listo' else 'NO se aplicó: revisa el error de arriba (¿es la base de Producción?)' end as estado;
