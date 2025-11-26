-- ===============================================
-- CASINOTRACK PRO - CREACIÓN DE TABLAS
-- Base de Datos: PostgreSQL 16
-- Zona Horaria: America/Bogota
-- ===============================================

-- Establecer zona horaria
SET timezone = 'America/Bogota';

-- ===============================================
-- TABLA: usuarios
-- Almacena usuarios del sistema (admin y usuarios normales)
-- ===============================================
CREATE TABLE usuarios (
  id SERIAL PRIMARY KEY,
  username VARCHAR(50) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  rol VARCHAR(20) NOT NULL CHECK (rol IN ('admin', 'usuario')),
  nombre_completo VARCHAR(100),
  email VARCHAR(100),
  activo BOOLEAN DEFAULT true,
  fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  CONSTRAINT chk_username_length CHECK (LENGTH(username) >= 3)
);

-- Comentarios descriptivos
COMMENT ON TABLE usuarios IS 'Usuarios del sistema con roles de administrador y usuario';
COMMENT ON COLUMN usuarios.password_hash IS 'Password hasheado con bcrypt';
COMMENT ON COLUMN usuarios.rol IS 'Rol del usuario: admin (control total) o usuario (limitado)';
COMMENT ON COLUMN usuarios.activo IS 'Usuario activo (true) o desactivado (false)';

-- ===============================================
-- TABLA: maquinas
-- Almacena información de cada máquina tragamonedas
-- ===============================================
CREATE TABLE maquinas (
  id SERIAL PRIMARY KEY,
  nombre VARCHAR(100) UNIQUE NOT NULL,
  contador_in INTEGER DEFAULT 0 CHECK (contador_in >= 0),
  contador_out INTEGER DEFAULT 0 CHECK (contador_out >= 0),
  numero_recaudos SMALLINT DEFAULT 0 CHECK (numero_recaudos IN (0, 1, 2, 3)),
  activa BOOLEAN DEFAULT true,
  fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  fecha_ultimo_recaudo DATE,
  
  CONSTRAINT chk_nombre_length CHECK (LENGTH(nombre) >= 2),
  CONSTRAINT chk_in_mayor_out CHECK (contador_in >= contador_out)
);

COMMENT ON TABLE maquinas IS 'Máquinas tragamonedas del casino';
COMMENT ON COLUMN maquinas.contador_in IS 'Contador de dinero ingresado (billetero)';
COMMENT ON COLUMN maquinas.contador_out IS 'Contador de dinero pagado (premios)';
COMMENT ON COLUMN maquinas.numero_recaudos IS 'Número de recaudos en el ciclo actual (0-3). Se reinicia a 0 después de 3';
COMMENT ON COLUMN maquinas.activa IS 'Máquina activa (true) o desactivada (false)';

-- ===============================================
-- TABLA: recaudos
-- Almacena cada recaudo registrado por máquina
-- ===============================================
CREATE TABLE recaudos (
  id SERIAL PRIMARY KEY,
  maquina_id INTEGER NOT NULL REFERENCES maquinas(id) ON DELETE RESTRICT,
  fecha_recaudo DATE NOT NULL,
  numero_recaudo SMALLINT NOT NULL CHECK (numero_recaudo IN (1, 2, 3)),
  
  -- Contadores del recaudo anterior (para calcular diferencia incremental)
  contador_in_anterior INTEGER DEFAULT 0,
  contador_out_anterior INTEGER DEFAULT 0,
  diferencia_anterior INTEGER DEFAULT 0,
  
  -- Contadores actuales
  contador_in_actual INTEGER NOT NULL,
  contador_out_actual INTEGER NOT NULL,
  diferencia_actual INTEGER NOT NULL,
  
  -- Diferencia incremental (lo que se usa para calcular utilidad)
  diferencia_incremental INTEGER NOT NULL,
  
  -- Cálculos de utilidad
  utilidad_bruta REAL NOT NULL,
  gasto_energia_aplicado REAL DEFAULT 0,
  utilidad_neta REAL NOT NULL,
  utilidad_f REAL NOT NULL,
  utilidad_j REAL NOT NULL,
  
  -- Metadatos
  va_en_tabla2 BOOLEAN DEFAULT false,
  usuario_id INTEGER REFERENCES usuarios(id) ON DELETE SET NULL,
  fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  CONSTRAINT chk_contadores_positivos CHECK (
    contador_in_actual >= 0 AND 
    contador_out_actual >= 0
  ),
  CONSTRAINT chk_in_mayor_out CHECK (contador_in_actual >= contador_out_actual),
  CONSTRAINT chk_utilidad_bruta_positiva CHECK (utilidad_bruta >= 0)
);

COMMENT ON TABLE recaudos IS 'Registro de cada recaudo realizado por máquina';
COMMENT ON COLUMN recaudos.numero_recaudo IS 'Número del recaudo en el ciclo: 1 (inicio), 2 o 3 (último antes de reinicio)';
COMMENT ON COLUMN recaudos.diferencia_incremental IS 'Diferencia usada para calcular utilidad: R1=diferencia, R2=(dif_R2-dif_R1), R3=(dif_R3-dif_R2)';
COMMENT ON COLUMN recaudos.utilidad_bruta IS 'Diferencia_incremental × 10';
COMMENT ON COLUMN recaudos.gasto_energia_aplicado IS 'Valor de GastoEnergia descontado (solo Tabla 1)';
COMMENT ON COLUMN recaudos.utilidad_neta IS 'Utilidad_bruta - gasto_energia_aplicado';
COMMENT ON COLUMN recaudos.utilidad_f IS 'Utilidad_neta ÷ 2 (SE MUESTRA EN REPORTE)';
COMMENT ON COLUMN recaudos.utilidad_j IS 'Utilidad_neta ÷ 2 (NO SE MUESTRA, guardado para consultas)';
COMMENT ON COLUMN recaudos.va_en_tabla2 IS 'Indica si esta máquina fue seleccionada para Tabla 2 en algún reporte';

-- ===============================================
-- TABLA: configuraciones
-- Almacena configuraciones del sistema por año
-- ===============================================
CREATE TABLE configuraciones (
  id SERIAL PRIMARY KEY,
  nombre VARCHAR(100) NOT NULL,
  valor REAL NOT NULL,
  descripcion TEXT,
  tipo VARCHAR(50),
  anio_vigencia INTEGER NOT NULL,
  fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  usuario_modificacion_id INTEGER REFERENCES usuarios(id) ON DELETE SET NULL,
  
  CONSTRAINT unique_config_anio UNIQUE (nombre, anio_vigencia),
  CONSTRAINT chk_valor_positivo CHECK (valor >= 0),
  CONSTRAINT chk_anio_valido CHECK (anio_vigencia >= 2020 AND anio_vigencia <= 2100)
);

COMMENT ON TABLE configuraciones IS 'Configuraciones del sistema versionadas por año';
COMMENT ON COLUMN configuraciones.nombre IS 'Nombre de la configuración: GastoEnergia, GastoTransporte, etc.';
COMMENT ON COLUMN configuraciones.valor IS 'Valor numérico de la configuración';
COMMENT ON COLUMN configuraciones.anio_vigencia IS 'Año en que aplica esta configuración';

-- ===============================================
-- TABLA: reportes_guardados
-- Almacena reportes generados con toda su información
-- ===============================================
CREATE TABLE reportes_guardados (
  id SERIAL PRIMARY KEY,
  fecha_reporte DATE NOT NULL,
  numero_recaudo SMALLINT NOT NULL CHECK (numero_recaudo IN (1, 2, 3)),
  fecha_generacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  -- Datos de Tabla 1
  maquinas_tabla1 JSONB NOT NULL,
  subtotal_tabla1 REAL NOT NULL,
  gasto_transporte_aplicado REAL,
  total_tabla1 REAL NOT NULL,
  
  -- Datos de Tabla 2
  maquinas_tabla2 JSONB NOT NULL,
  total_tabla2 REAL NOT NULL,
  
  -- Total General
  total_general REAL NOT NULL,
  
  -- Configuraciones usadas
  gasto_energia_vigente REAL NOT NULL,
  gasto_transporte_vigente REAL NOT NULL,
  
  -- JSON completo del reporte
  datos_completos JSONB NOT NULL,
  
  usuario_id INTEGER REFERENCES usuarios(id) ON DELETE SET NULL,
  
  CONSTRAINT chk_totales_positivos CHECK (
    subtotal_tabla1 >= 0 AND
    total_tabla1 >= 0 AND
    total_tabla2 >= 0 AND
    total_general >= 0
  )
);

COMMENT ON TABLE reportes_guardados IS 'Reportes generados y guardados con toda su información';
COMMENT ON COLUMN reportes_guardados.maquinas_tabla1 IS 'JSON con array de máquinas de Tabla 1: [{id, nombre, utilidad_f}]';
COMMENT ON COLUMN reportes_guardados.maquinas_tabla2 IS 'JSON con array de 2 máquinas de Tabla 2: [{id, nombre, utilidad_f}]';
COMMENT ON COLUMN reportes_guardados.subtotal_tabla1 IS 'Suma de Utilidad_F de todas las máquinas de Tabla 1';
COMMENT ON COLUMN reportes_guardados.gasto_transporte_aplicado IS 'Valor de GastoTransporte descontado (solo visual en Tabla 1)';
COMMENT ON COLUMN reportes_guardados.total_general IS 'Subtotal_Tabla1 + Total_Tabla2 (GastoTransporte NO afecta)';

-- ===============================================
-- TABLA: historial_contadores
-- Guarda snapshot de contadores antes de cada reinicio
-- ===============================================
CREATE TABLE historial_contadores (
  id SERIAL PRIMARY KEY,
  maquina_id INTEGER NOT NULL REFERENCES maquinas(id) ON DELETE CASCADE,
  fecha_snapshot TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  -- Datos del Recaudo 1
  recaudo1_in INTEGER,
  recaudo1_out INTEGER,
  recaudo1_diferencia INTEGER,
  
  -- Datos del Recaudo 2
  recaudo2_in INTEGER,
  recaudo2_out INTEGER,
  recaudo2_diferencia INTEGER,
  recaudo2_diferencia_incremental INTEGER,
  
  -- Datos del Recaudo 3
  recaudo3_in INTEGER,
  recaudo3_out INTEGER,
  recaudo3_diferencia INTEGER,
  recaudo3_diferencia_incremental INTEGER,
  
  motivo VARCHAR(50) DEFAULT 'reinicio_automatico'
);

COMMENT ON TABLE historial_contadores IS 'Snapshot de contadores antes de cada reinicio automático';
COMMENT ON COLUMN historial_contadores.motivo IS 'Razón del snapshot: reinicio_automatico, manual, etc.';

-- ===============================================
-- TABLA: auditoria
-- Log de todas las acciones críticas del sistema
-- ===============================================
CREATE TABLE auditoria (
  id SERIAL PRIMARY KEY,
  usuario_id INTEGER REFERENCES usuarios(id) ON DELETE SET NULL,
  accion VARCHAR(100) NOT NULL,
  tabla_afectada VARCHAR(50),
  registro_afectado_id INTEGER,
  datos_anteriores JSONB,
  datos_nuevos JSONB,
  ip_address VARCHAR(50),
  user_agent VARCHAR(255),
  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE auditoria IS 'Log de auditoría de todas las acciones críticas';
COMMENT ON COLUMN auditoria.accion IS 'Acción realizada: crear_maquina, registrar_recaudo, modificar_config, etc.';
COMMENT ON COLUMN auditoria.datos_anteriores IS 'JSON con datos antes del cambio';
COMMENT ON COLUMN auditoria.datos_nuevos IS 'JSON con datos después del cambio';

-- ===============================================
-- FIN DE CREACIÓN DE TABLAS
-- ===============================================