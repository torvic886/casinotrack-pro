-- ===============================================
-- CASINOTRACK PRO - CREACIÓN DE ÍNDICES
-- Optimización de consultas frecuentes
-- ===============================================

-- ===============================================
-- ÍNDICES TABLA: usuarios
-- ===============================================
-- Búsqueda por username (login)
CREATE INDEX idx_usuarios_username ON usuarios(username);

-- Búsqueda por email
CREATE INDEX idx_usuarios_email ON usuarios(email);

-- Filtrar usuarios activos
CREATE INDEX idx_usuarios_activo ON usuarios(activo);

-- Búsqueda por rol
CREATE INDEX idx_usuarios_rol ON usuarios(rol);

-- ===============================================
-- ÍNDICES TABLA: maquinas
-- ===============================================
-- Búsqueda por nombre (muy frecuente)
CREATE INDEX idx_maquinas_nombre ON maquinas(nombre);

-- Filtrar máquinas activas (consulta más común)
CREATE INDEX idx_maquinas_activa ON maquinas(activa);

-- Ordenar por fecha de último recaudo
CREATE INDEX idx_maquinas_fecha_ultimo_recaudo ON maquinas(fecha_ultimo_recaudo DESC);

-- Filtrar por número de recaudos (detectar máquinas en recaudo 3)
CREATE INDEX idx_maquinas_numero_recaudos ON maquinas(numero_recaudos);

-- Índice compuesto: máquinas activas ordenadas por nombre
CREATE INDEX idx_maquinas_activa_nombre ON maquinas(activa, nombre);

-- ===============================================
-- ÍNDICES TABLA: recaudos
-- ===============================================
-- Búsqueda por máquina (historial de una máquina específica)
CREATE INDEX idx_recaudos_maquina_id ON recaudos(maquina_id);

-- Búsqueda por fecha (recaudos de un día específico)
CREATE INDEX idx_recaudos_fecha ON recaudos(fecha_recaudo DESC);

-- Búsqueda por número de recaudo
CREATE INDEX idx_recaudos_numero ON recaudos(numero_recaudo);

-- Búsqueda por usuario que registró
CREATE INDEX idx_recaudos_usuario_id ON recaudos(usuario_id);

-- Ordenar por fecha de registro
CREATE INDEX idx_recaudos_fecha_registro ON recaudos(fecha_registro DESC);

-- Índice compuesto: recaudos de una máquina ordenados por fecha
CREATE INDEX idx_recaudos_maquina_fecha ON recaudos(maquina_id, fecha_recaudo DESC);

-- Índice compuesto: recaudos por máquina y número de recaudo
CREATE INDEX idx_recaudos_maquina_numero ON recaudos(maquina_id, numero_recaudo);

-- Filtrar recaudos de Tabla 2
CREATE INDEX idx_recaudos_tabla2 ON recaudos(va_en_tabla2) WHERE va_en_tabla2 = true;

-- ===============================================
-- ÍNDICES TABLA: configuraciones
-- ===============================================
-- Búsqueda por nombre de configuración
CREATE INDEX idx_configuraciones_nombre ON configuraciones(nombre);

-- Búsqueda por año de vigencia (más reciente primero)
CREATE INDEX idx_configuraciones_anio ON configuraciones(anio_vigencia DESC);

-- Búsqueda por tipo
CREATE INDEX idx_configuraciones_tipo ON configuraciones(tipo);

-- Índice compuesto: configuración específica de un año
CREATE INDEX idx_configuraciones_nombre_anio ON configuraciones(nombre, anio_vigencia DESC);

-- Ordenar por fecha de modificación
CREATE INDEX idx_configuraciones_fecha_mod ON configuraciones(fecha_modificacion DESC);

-- ===============================================
-- ÍNDICES TABLA: reportes_guardados
-- ===============================================
-- Búsqueda por fecha de reporte
CREATE INDEX idx_reportes_fecha_reporte ON reportes_guardados(fecha_reporte DESC);

-- Búsqueda por número de recaudo
CREATE INDEX idx_reportes_numero_recaudo ON reportes_guardados(numero_recaudo);

-- Ordenar por fecha de generación
CREATE INDEX idx_reportes_fecha_generacion ON reportes_guardados(fecha_generacion DESC);

-- Búsqueda por usuario que generó
CREATE INDEX idx_reportes_usuario_id ON reportes_guardados(usuario_id);

-- Índice compuesto: reportes por fecha y número
CREATE INDEX idx_reportes_fecha_numero ON reportes_guardados(fecha_reporte DESC, numero_recaudo);

-- Índice GIN para búsquedas en JSON de máquinas
CREATE INDEX idx_reportes_maquinas_tabla1_gin ON reportes_guardados USING GIN (maquinas_tabla1);
CREATE INDEX idx_reportes_maquinas_tabla2_gin ON reportes_guardados USING GIN (maquinas_tabla2);

-- ===============================================
-- ÍNDICES TABLA: historial_contadores
-- ===============================================
-- Búsqueda por máquina
CREATE INDEX idx_historial_maquina_id ON historial_contadores(maquina_id);

-- Ordenar por fecha de snapshot
CREATE INDEX idx_historial_fecha_snapshot ON historial_contadores(fecha_snapshot DESC);

-- Índice compuesto: historial de una máquina ordenado por fecha
CREATE INDEX idx_historial_maquina_fecha ON historial_contadores(maquina_id, fecha_snapshot DESC);

-- ===============================================
-- ÍNDICES TABLA: auditoria
-- ===============================================
-- Búsqueda por usuario
CREATE INDEX idx_auditoria_usuario_id ON auditoria(usuario_id);

-- Búsqueda por acción
CREATE INDEX idx_auditoria_accion ON auditoria(accion);

-- Búsqueda por tabla afectada
CREATE INDEX idx_auditoria_tabla_afectada ON auditoria(tabla_afectada);

-- Ordenar por timestamp (más reciente primero)
CREATE INDEX idx_auditoria_timestamp ON auditoria(timestamp DESC);

-- Índice compuesto: auditoría de un usuario ordenada por fecha
CREATE INDEX idx_auditoria_usuario_timestamp ON auditoria(usuario_id, timestamp DESC);

-- Índice compuesto: auditoría de una tabla específica
CREATE INDEX idx_auditoria_tabla_timestamp ON auditoria(tabla_afectada, timestamp DESC);

-- Índice GIN para búsquedas en JSON de datos
CREATE INDEX idx_auditoria_datos_anteriores_gin ON auditoria USING GIN (datos_anteriores);
CREATE INDEX idx_auditoria_datos_nuevos_gin ON auditoria USING GIN (datos_nuevos);

-- ===============================================
-- ESTADÍSTICAS Y COMENTARIOS
-- ===============================================

-- Actualizar estadísticas para el optimizador de consultas
ANALYZE usuarios;
ANALYZE maquinas;
ANALYZE recaudos;
ANALYZE configuraciones;
ANALYZE reportes_guardados;
ANALYZE historial_contadores;
ANALYZE auditoria;

-- ===============================================
-- COMENTARIOS SOBRE ÍNDICES
-- ===============================================

COMMENT ON INDEX idx_maquinas_activa_nombre IS 'Índice compuesto para listar máquinas activas alfabéticamente';
COMMENT ON INDEX idx_recaudos_maquina_fecha IS 'Índice compuesto para historial de recaudos por máquina';
COMMENT ON INDEX idx_configuraciones_nombre_anio IS 'Índice compuesto para obtener configuración vigente';
COMMENT ON INDEX idx_reportes_maquinas_tabla1_gin IS 'Índice GIN para búsquedas rápidas en JSON de Tabla 1';
COMMENT ON INDEX idx_reportes_maquinas_tabla2_gin IS 'Índice GIN para búsquedas rápidas en JSON de Tabla 2';
COMMENT ON INDEX idx_auditoria_usuario_timestamp IS 'Índice compuesto para log de auditoría por usuario';

-- ===============================================
-- EXPLICACIÓN DE TIPOS DE ÍNDICES
-- ===============================================

/*
TIPOS DE ÍNDICES USADOS:

1. B-TREE (por defecto):
   - Usado en la mayoría de índices
   - Óptimo para comparaciones: =, <, >, <=, >=, BETWEEN
   - Soporta ORDER BY eficientemente
   - Ejemplo: idx_maquinas_nombre

2. GIN (Generalized Inverted Index):
   - Usado para columnas JSONB
   - Óptimo para búsquedas dentro de documentos JSON
   - Permite consultas como: WHERE maquinas_tabla1 @> '{"id": 5}'
   - Ejemplo: idx_reportes_maquinas_tabla1_gin

3. ÍNDICES COMPUESTOS:
   - Combinan múltiples columnas
   - Útiles cuando se filtran/ordenan por varias columnas juntas
   - El orden de las columnas importa
   - Ejemplo: idx_recaudos_maquina_fecha (maquina_id, fecha_recaudo)
   
4. ÍNDICES PARCIALES:
   - Solo indexan filas que cumplen una condición
   - Más eficientes que índices completos
   - Ejemplo: idx_recaudos_tabla2 WHERE va_en_tabla2 = true

RENDIMIENTO ESPERADO:
- Consultas por ID: O(log n) con B-tree
- Búsquedas en JSON: O(log n) con GIN
- Sin índices: O(n) escaneo completo

MANTENIMIENTO:
- PostgreSQL actualiza índices automáticamente
- VACUUM y ANALYZE mantienen estadísticas actualizadas
- Considerar REINDEX si hay degradación de rendimiento
*/

-- ===============================================
-- FIN DE CREACIÓN DE ÍNDICES
-- ===============================================