-- =====================================================
-- Schema para el Sistema de Asistencia con Reconocimiento Facial
-- Ejecutar en el SQL Editor de Supabase
-- =====================================================

-- 1. Activar la extensión pgvector (permite guardar y comparar vectores)
create extension if not exists vector;

-- 2. Tabla de empleados
-- vector_facial usa 128 dimensiones porque el modelo "Facenet" de DeepFace
-- genera vectores de ese tamaño. Si cambias de modelo, ajusta este número.
create table if not exists empleados (
    id serial primary key,
    nombre text not null,
    vector_facial vector(128) not null,
    fecha_registro timestamp default now()
);

-- 3. Tabla de asistencia (registros de entrada/salida)
create table if not exists asistencia (
    id serial primary key,
    empleado_id integer references empleados(id) on delete cascade,
    tipo text check (tipo in ('entrada', 'salida')) not null,
    timestamp timestamp default now()
);

-- 4. Función para buscar el empleado más parecido a un vector dado
-- El operador <-> calcula distancia euclidiana directamente en la BD.
-- Devuelve SIEMPRE el más cercano; el umbral se evalúa después en el backend.
create or replace function match_empleado(query_embedding vector(128))
returns table (id int, nombre text, distancia float)
language sql stable
as $$
    select id, nombre, (vector_facial <-> query_embedding) as distancia
    from empleados
    order by vector_facial <-> query_embedding
    limit 1;
$$;

-- 5. (Opcional) Índice para acelerar búsquedas si tienes muchos empleados
-- Solo necesario con cientos/miles de registros, no es urgente al inicio.
-- create index on empleados using ivfflat (vector_facial vector_l2_ops) with (lists = 100);