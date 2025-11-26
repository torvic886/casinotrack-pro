-- ===============================================
-- CASINOTRACK PRO - DATOS INICIALES
-- Seed data para inicializar el sistema
-- ===============================================

-- ===============================================
-- 1. USUARIOS INICIALES
-- ===============================================

-- Usuario Administrador (password: admin123)
-- Hash generado con bcrypt, rounds=12
INSERT INTO usuarios (username, password_hash, rol, nombre_completo, email, activo) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5lk3v8n3u6r.e', 'admin', 'Administrador del Sistema', 'admin@casinotrack.com', true);

-- Usuario Normal de prueba (password: usuario123)
INSERT INTO usuarios (username, password_hash, rol, nombre_completo, email, activo) VALUES
('usuario', '$2b$12$K3VmVlnQZr6x.VnZJ.H0yO5vH6rH0qKxz3Y7P8lX9nZ6u1Y2qK7.u', 'usuario', 'Usuario de Prueba', 'usuario@casinotrack.com', true);

-- ===============================================
-- 2. CONFIGURACIONES INICIALES (AÑO 2024)
-- ===============================================

-- GastoEnergia: $40,000 por máquina (Tabla 1)
INSERT INTO configuraciones (nombre, valor, descripcion, tipo, anio_vigencia) VALUES
('GastoEnergia', 40000.00, 'Gasto de energía eléctrica por máquina. Se descuenta a cada máquina de la Tabla 1.', 'descuento', 2024);

-- GastoTransporte: $30,000 (total Tabla 1)
INSERT INTO configuraciones (nombre, valor, descripcion, tipo, anio_vigencia) VALUES
('GastoTransporte', 30000.00, 'Gasto de transporte para recaudo. Se descuenta una sola vez del total de Tabla 1.', 'descuento', 2024);

-- Nombre del Casino (configurable)
INSERT INTO configuraciones (nombre, valor, descripcion, tipo, anio_vigencia) VALUES
('NombreCasino', 0, 'Mi Casino', 'general', 2024);

-- URL del logo (opcional, si el admin sube uno)
INSERT INTO configuraciones (nombre, valor, descripcion, tipo, anio_vigencia) VALUES
('LogoURL', 0, '/assets/images/logo-default.svg', 'general', 2024);

-- Umbral de alerta de bajo rendimiento (30% debajo del promedio)
INSERT INTO configuraciones (nombre, valor, descripcion, tipo, anio_vigencia) VALUES
('UmbralBajoRendimiento', 0.30, 'Umbral para alertar bajo rendimiento (0.30 = 30% debajo del promedio)', 'sistema', 2024);

-- ===============================================
-- 3. CONFIGURACIONES INICIALES (AÑO 2025)
-- ===============================================

-- Configuraciones para el año actual (2025)
-- El admin puede modificarlas cuando sea necesario

INSERT INTO configuraciones (nombre, valor, descripcion, tipo, anio_vigencia) VALUES
('GastoEnergia', 40000.00, 'Gasto de energía eléctrica por máquina. Se descuenta a cada máquina de la Tabla 1.', 'descuento', 2025);

INSERT INTO configuraciones (nombre, valor, descripcion, tipo, anio_vigencia) VALUES
('GastoTransporte', 30000.00, 'Gasto de transporte para recaudo. Se descuenta una sola vez del total de Tabla 1.', 'descuento', 2025);

INSERT INTO configuraciones (nombre, valor, descripcion, tipo, anio_vigencia) VALUES
('NombreCasino', 0, 'Mi Casino', 'general', 2025);

INSERT INTO configuraciones (nombre, valor, descripcion, tipo, anio_vigencia) VALUES
('LogoURL', 0, '/assets/images/logo-default.svg', 'general', 2025);

INSERT INTO configuraciones (nombre, valor, descripcion, tipo, anio_vigencia) VALUES
('UmbralBajoRendimiento', 0.30, 'Umbral para alertar bajo rendimiento (0.30 = 30% debajo del promedio)', 'sistema', 2025);

-- ===============================================
-- 4. MÁQUINAS DE EJEMPLO (OPCIONAL - COMENTADO)
-- ===============================================
-- Descomenta estas líneas si quieres crear máquinas de prueba

/*
INSERT INTO maquinas (nombre, activa) VALUES
('Máquina 01', true),
('Máquina 02', true),
('Máquina 03', true),
('Máquina 04', true),
('Máquina 05', true),
('Máquina 06', true),
('Máquina 07', true),
('Máquina 08', true),
('Máquina 09', true),
('Máquina 10', true);
*/

-- ===============================================
-- 5. REGISTRO INICIAL EN AUDITORÍA
-- ===============================================

INSERT INTO auditoria (usuario_id, accion, tabla_afectada, datos_nuevos, ip_address, timestamp) 
SELECT 
  id,
  'inicializacion_sistema',
  'sistema',
  jsonb_build_object(
    'version', '1.0.0',
    'descripcion', 'Inicialización del sistema CasinoTrack Pro',
    'configuraciones_creadas', 10,
    'usuarios_creados', 2
  ),
  '127.0.0.1',
  CURRENT_TIMESTAMP
FROM usuarios WHERE username = 'admin';

-- ===============================================
-- VERIFICACIÓN DE DATOS
-- ===============================================

-- Mostrar resumen de datos iniciales
DO $$
DECLARE
  total_usuarios INTEGER;
  total_configuraciones INTEGER;
  total_maquinas INTEGER;
BEGIN
  SELECT COUNT(*) INTO total_usuarios FROM usuarios;
  SELECT COUNT(*) INTO total_configuraciones FROM configuraciones;
  SELECT COUNT(*) INTO total_maquinas FROM maquinas;
  
  RAISE NOTICE '================================================';
  RAISE NOTICE 'CASINOTRACK PRO - DATOS INICIALES CREADOS';
  RAISE NOTICE '================================================';
  RAISE NOTICE 'Usuarios creados: %', total_usuarios;
  RAISE NOTICE 'Configuraciones creadas: %', total_configuraciones;
  RAISE NOTICE 'Máquinas creadas: %', total_maquinas;
  RAISE NOTICE '================================================';
  RAISE NOTICE 'CREDENCIALES DE ACCESO:';
  RAISE NOTICE '================================================';
  RAISE NOTICE 'Admin:';
  RAISE NOTICE '  Username: admin';
  RAISE NOTICE '  Password: admin123';
  RAISE NOTICE '  Email: admin@casinotrack.com';
  RAISE NOTICE '';
  RAISE NOTICE 'Usuario:';
  RAISE NOTICE '  Username: usuario';
  RAISE NOTICE '  Password: usuario123';
  RAISE NOTICE '  Email: usuario@casinotrack.com';
  RAISE NOTICE '================================================';
  RAISE NOTICE 'IMPORTANTE: Cambiar las contraseñas en producción';
  RAISE NOTICE '================================================';
END $$;

-- ===============================================
-- FUNCIONES ÚTILES DEL SISTEMA
-- ===============================================

-- Función para obtener configuración vigente
CREATE OR REPLACE FUNCTION get_configuracion_vigente(
  p_nombre VARCHAR,
  p_anio INTEGER DEFAULT EXTRACT(YEAR FROM CURRENT_DATE)::INTEGER
)
RETURNS REAL AS $$
DECLARE
  v_valor REAL;
BEGIN
  SELECT valor INTO v_valor
  FROM configuraciones
  WHERE nombre = p_nombre
    AND anio_vigencia = p_anio
  LIMIT 1;
  
  IF v_valor IS NULL THEN
    RAISE EXCEPTION 'No existe configuración % para el año %', p_nombre, p_anio;
  END IF;
  
  RETURN v_valor;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION get_configuracion_vigente IS 'Obtiene el valor de una configuración para un año específico';

-- Función para verificar si una fecha es domingo
CREATE OR REPLACE FUNCTION es_domingo(p_fecha DATE)
RETURNS BOOLEAN AS $$
BEGIN
  -- En PostgreSQL: 0=Domingo, 1=Lunes, ..., 6=Sábado
  RETURN EXTRACT(DOW FROM p_fecha) = 0;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION es_domingo IS 'Verifica si una fecha es domingo (día de recaudo)';

-- Función para calcular utilidad según número de recaudo
CREATE OR REPLACE FUNCTION calcular_utilidad(
  p_diferencia_incremental INTEGER,
  p_gasto_energia REAL,
  p_aplica_gasto_energia BOOLEAN DEFAULT true
)
RETURNS TABLE(
  utilidad_bruta REAL,
  utilidad_neta REAL,
  utilidad_f REAL,
  utilidad_j REAL
) AS $$
BEGIN
  -- Utilidad bruta = Diferencia_Incremental × 10
  utilidad_bruta := p_diferencia_incremental * 10.0;
  
  -- Utilidad neta = Bruta - GastoEnergia (si aplica)
  IF p_aplica_gasto_energia THEN
    utilidad_neta := utilidad_bruta - p_gasto_energia;
  ELSE
    utilidad_neta := utilidad_bruta;
  END IF;
  
  -- Dividir en dos partes iguales
  utilidad_f := utilidad_neta / 2.0;
  utilidad_j := utilidad_neta / 2.0;
  
  RETURN NEXT;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION calcular_utilidad IS 'Calcula utilidad_bruta, utilidad_neta, utilidad_f y utilidad_j según las reglas de negocio';

-- Función para obtener el próximo domingo
CREATE OR REPLACE FUNCTION proximo_domingo(p_fecha DATE DEFAULT CURRENT_DATE)
RETURNS DATE AS $$
DECLARE
  v_dia_semana INTEGER;
  v_dias_hasta_domingo INTEGER;
BEGIN
  -- Obtener día de la semana (0=Domingo)
  v_dia_semana := EXTRACT(DOW FROM p_fecha);
  
  -- Si ya es domingo, retornar el siguiente domingo
  IF v_dia_semana = 0 THEN
    RETURN p_fecha + INTERVAL '7 days';
  END IF;
  
  -- Calcular días hasta el próximo domingo
  v_dias_hasta_domingo := 7 - v_dia_semana;
  
  RETURN p_fecha + (v_dias_hasta_domingo || ' days')::INTERVAL;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION proximo_domingo IS 'Calcula la fecha del próximo domingo a partir de una fecha dada';

-- ===============================================
-- TRIGGERS PARA AUDITORÍA AUTOMÁTICA
-- ===============================================

-- Trigger para auditar cambios en configuraciones
CREATE OR REPLACE FUNCTION trigger_auditoria_configuraciones()
RETURNS TRIGGER AS $$
BEGIN
  IF TG_OP = 'UPDATE' THEN
    INSERT INTO auditoria (
      usuario_id,
      accion,
      tabla_afectada,
      registro_afectado_id,
      datos_anteriores,
      datos_nuevos,
      timestamp
    ) VALUES (
      NEW.usuario_modificacion_id,
      'modificar_configuracion',
      'configuraciones',
      NEW.id,
      row_to_json(OLD),
      row_to_json(NEW),
      CURRENT_TIMESTAMP
    );
  END IF;
  
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER auditoria_configuraciones_trigger
AFTER UPDATE ON configuraciones
FOR EACH ROW
EXECUTE FUNCTION trigger_auditoria_configuraciones();

-- Trigger para auditar reinicio de contadores
CREATE OR REPLACE FUNCTION trigger_auditoria_reinicio_contadores()
RETURNS TRIGGER AS $$
BEGIN
  IF TG_OP = 'UPDATE' AND OLD.numero_recaudos = 3 AND NEW.numero_recaudos = 0 THEN
    INSERT INTO auditoria (
      accion,
      tabla_afectada,
      registro_afectado_id,
      datos_anteriores,
      datos_nuevos,
      timestamp
    ) VALUES (
      'reinicio_contadores',
      'maquinas',
      NEW.id,
      jsonb_build_object(
        'nombre', OLD.nombre,
        'contador_in', OLD.contador_in,
        'contador_out', OLD.contador_out,
        'numero_recaudos', OLD.numero_recaudos
      ),
      jsonb_build_object(
        'nombre', NEW.nombre,
        'contador_in', NEW.contador_in,
        'contador_out', NEW.contador_out,
        'numero_recaudos', NEW.numero_recaudos
      ),
      CURRENT_TIMESTAMP
    );
  END IF;
  
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER auditoria_reinicio_trigger
AFTER UPDATE ON maquinas
FOR EACH ROW
EXECUTE FUNCTION trigger_auditoria_reinicio_contadores();

-- ===============================================
-- VISTAS ÚTILES PARA REPORTES
-- ===============================================

-- Vista: Resumen de máquinas con su estado actual
CREATE OR REPLACE VIEW vista_resumen_maquinas AS
SELECT 
  m.id,
  m.nombre,
  m.contador_in,
  m.contador_out,
  m.contador_in - m.contador_out AS diferencia_actual,
  m.numero_recaudos,
  CASE 
    WHEN m.numero_recaudos = 0 THEN 'Pendiente Recaudo 1'
    WHEN m.numero_recaudos = 1 THEN 'Pendiente Recaudo 2'
    WHEN m.numero_recaudos = 2 THEN 'Pendiente Recaudo 3'
    WHEN m.numero_recaudos = 3 THEN 'Completado (Reinicio pendiente)'
  END AS estado_ciclo,
  m.fecha_ultimo_recaudo,
  m.activa,
  COALESCE(
    (SELECT SUM(r.utilidad_neta) 
     FROM recaudos r 
     WHERE r.maquina_id = m.id 
       AND r.fecha_recaudo >= CURRENT_DATE - INTERVAL '30 days'
    ), 0
  ) AS utilidad_ultimo_mes
FROM maquinas m;

COMMENT ON VIEW vista_resumen_maquinas IS 'Resumen del estado actual de todas las máquinas';

-- Vista: Recaudos con información completa
CREATE OR REPLACE VIEW vista_recaudos_completos AS
SELECT 
  r.id,
  r.fecha_recaudo,
  r.numero_recaudo,
  m.nombre AS nombre_maquina,
  r.contador_in_actual,
  r.contador_out_actual,
  r.diferencia_actual,
  r.diferencia_incremental,
  r.utilidad_bruta,
  r.gasto_energia_aplicado,
  r.utilidad_neta,
  r.utilidad_f,
  r.utilidad_j,
  r.va_en_tabla2,
  u.nombre_completo AS registrado_por,
  r.fecha_registro
FROM recaudos r
JOIN maquinas m ON r.maquina_id = m.id
LEFT JOIN usuarios u ON r.usuario_id = u.id
ORDER BY r.fecha_recaudo DESC, m.nombre;

COMMENT ON VIEW vista_recaudos_completos IS 'Recaudos con información de máquina y usuario';

-- ===============================================
-- FIN DE SEED DATA
-- ===============================================