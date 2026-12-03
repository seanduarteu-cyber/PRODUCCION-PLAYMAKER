-- SQL 27A · base de VENTAS (nnisdusdujcpkrbjqnhe) · SQL Editor → New query → pegar todo → Run
-- Prospección de clientes (CRM) dentro de Ventas: oportunidades por etapa, seguimientos y su historial, para medir
-- los indicadores comerciales (conversión por etapa, tasa de cierre, ciclo de venta, por vendedor y por origen).
--
--   crm_oportunidades   cada prospecto: club, qué busca, etapa, vendedor, monto y prendas estimadas, contacto,
--                       origen y campaña, próxima acción y su fecha, motivo de pérdida y la venta enlazada (COT)
--   crm_actividades     llamadas, WhatsApp, correos, reuniones, cotizaciones y notas de cada oportunidad; los
--                       cambios de etapa se anotan solos (con quién y cuándo) para medir el embudo y los tiempos
--
-- Acceso como las demás tablas de Ventas (la página entra con la llave pública y el usuario Playmaker). Las
-- oportunidades no se borran: se archivan (activa = false). Las actividades no se borran ni se editan.
-- LO ÚNICO QUE TOCA: crea estas dos tablas, su función y su disparador. No cambia nada de lo que ya existe.
-- Se puede volver a correr.

begin;

do $$
begin
  if to_regclass('public.pedidos') is null then
    raise exception 'No es la base de VENTAS (falta la tabla pedidos). No se cambió nada.';
  end if;
end $$;

create table if not exists public.crm_oportunidades (
  id bigserial primary key,
  club text not null check (length(trim(club)) between 1 and 200),
  pedido text not null default '',                       -- qué busca (ej.: 40 kits de fútbol para la temporada)
  etapa text not null default 'Nueva'
    check (etapa in ('Nueva', 'Contactada', 'Cotización enviada', 'En negociación', 'Ganada', 'Perdida')),
  vendedor text not null default '',
  monto numeric check (monto is null or monto >= 0),     -- venta neta estimada (sin IVA)
  prendas integer check (prendas is null or prendas >= 0),
  contacto text not null default '',
  telefono text not null default '',
  email text not null default '',
  origen text not null default '',                       -- cómo llegó (Referido, Heat / Instagram, evento…)
  campana text not null default '',
  proxima_accion text not null default '',
  proxima_fecha date,
  notas text not null default '',
  motivo_perdida text not null default '',
  cot text,                                              -- la venta de Ventas (pedidos.cot) cuando se gana
  activa boolean not null default true,                  -- se archiva en vez de borrar
  creado_por text not null default '',
  actualizado_por text not null default '',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  etapa_at timestamptz not null default now(),           -- desde cuándo está en su etapa
  cerrada_at timestamptz                                 -- cuándo se ganó o se perdió
);
create index if not exists crm_oportunidades_etapa on public.crm_oportunidades (etapa);
create index if not exists crm_oportunidades_vendedor on public.crm_oportunidades (vendedor);

create table if not exists public.crm_actividades (
  id bigserial primary key,
  oportunidad_id bigint not null references public.crm_oportunidades (id) on delete cascade,
  tipo text not null check (tipo in ('llamada', 'whatsapp', 'correo', 'reunion', 'visita', 'cotizacion', 'nota', 'etapa')),
  detalle text not null default '',
  etapa_de text,
  etapa_a text,
  usuario text not null default '',
  fecha timestamptz not null default now()
);
create index if not exists crm_actividades_oportunidad on public.crm_actividades (oportunidad_id);

-- historial de etapas: al crear y al cambiar de etapa queda una actividad «etapa» (de → a, quién y cuándo)
create or replace function public.crm_oportunidad_etapa() returns trigger
language plpgsql set search_path = public as $$ -- SQL27A
begin
  if tg_op = 'INSERT' then
    new.etapa_at := now();
    if new.etapa in ('Ganada', 'Perdida') then new.cerrada_at := now(); end if;
    return new;
  end if;
  new.updated_at := now();
  if new.etapa is distinct from old.etapa then
    new.etapa_at := now();
    new.cerrada_at := case when new.etapa in ('Ganada', 'Perdida') then now() else null end;
  end if;
  return new;
end $$;

create or replace function public.crm_oportunidad_historial() returns trigger
language plpgsql set search_path = public as $$ -- SQL27A
begin
  if tg_op = 'INSERT' then
    insert into crm_actividades (oportunidad_id, tipo, detalle, etapa_de, etapa_a, usuario)
    values (new.id, 'etapa', 'Oportunidad creada', null, new.etapa, coalesce(nullif(new.creado_por, ''), new.actualizado_por));
  elsif new.etapa is distinct from old.etapa then
    insert into crm_actividades (oportunidad_id, tipo, detalle, etapa_de, etapa_a, usuario)
    values (new.id, 'etapa', case when new.etapa = 'Perdida' and new.motivo_perdida <> '' then 'Motivo: ' || new.motivo_perdida else '' end,
            old.etapa, new.etapa, new.actualizado_por);
  end if;
  return null;
end $$;

drop trigger if exists crm_oportunidad_etapa on public.crm_oportunidades;
create trigger crm_oportunidad_etapa before insert or update on public.crm_oportunidades
  for each row execute function public.crm_oportunidad_etapa();
drop trigger if exists crm_oportunidad_historial on public.crm_oportunidades;
create trigger crm_oportunidad_historial after insert or update on public.crm_oportunidades
  for each row execute function public.crm_oportunidad_historial();

-- acceso como las demás tablas de Ventas
alter table public.crm_oportunidades enable row level security;
alter table public.crm_actividades enable row level security;
drop policy if exists crm_oportunidades_todo on public.crm_oportunidades;
create policy crm_oportunidades_todo on public.crm_oportunidades for all to anon, authenticated using (true) with check (true);
drop policy if exists crm_actividades_todo on public.crm_actividades;
create policy crm_actividades_todo on public.crm_actividades for all to anon, authenticated using (true) with check (true);
-- sin «delete»: las oportunidades se archivan; las actividades solo se agregan
revoke delete, truncate on public.crm_oportunidades, public.crm_actividades from anon, authenticated;
revoke update on public.crm_actividades from anon, authenticated;
grant select, insert, update on public.crm_oportunidades to anon, authenticated;
grant select, insert on public.crm_actividades to anon, authenticated;
grant usage, select on sequence public.crm_oportunidades_id_seq, public.crm_actividades_id_seq to anon, authenticated;

notify pgrst, 'reload schema';

commit;

-- Revisión: debe decir «SQL 27A listo»
select case when to_regclass('public.crm_oportunidades') is not null and to_regclass('public.crm_actividades') is not null
            then 'SQL 27A listo' else 'NO se aplicó: revisa el error de arriba (¿es la base de Ventas?)' end as estado;
