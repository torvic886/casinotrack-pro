// src/app/shared/models/reporte.model.ts

export interface Reporte {
  id: number;
  tipo_reporte: TipoReporte;
  nombre: string;
  descripcion?: string;
  fecha_generacion: string;
  fecha_inicio: string;
  fecha_fin: string;
  total_maquinas: number;
  total_recaudos: number;
  utilidad_total: number;
  recaudo_bruto_total: number;
  promedio_utilidad: number;
  usuario_id: number;
  usuario_nombre: string;
  formato: FormatoReporte;
  url_descarga?: string;
  estado: EstadoReporte;
}

export type TipoReporte = 
  | 'general' 
  | 'por_maquina' 
  | 'comparativo' 
  | 'rendimiento' 
  | 'mensual' 
  | 'anual'
  | 'personalizado';

export type FormatoReporte = 'pdf' | 'excel' | 'csv' | 'json';

export type EstadoReporte = 'generando' | 'completado' | 'error';

export interface ReporteCreate {
  tipo_reporte: TipoReporte;
  nombre: string;
  descripcion?: string;
  fecha_inicio: string;
  fecha_fin: string;
  maquinas_ids?: number[];
  formato: FormatoReporte;
  incluir_graficos?: boolean;
  incluir_estadisticas?: boolean;
  incluir_comparativas?: boolean;
}

export interface ReporteDetalle {
  id: number;
  tipo_reporte: TipoReporte;
  nombre: string;
  descripcion?: string;
  fecha_generacion: string;
  fecha_inicio: string;
  fecha_fin: string;
  datos: DatosReporte;
  usuario_id: number;
  usuario_nombre: string;
  formato: FormatoReporte;
  url_descarga?: string;
  estado: EstadoReporte;
}

export interface DatosReporte {
  resumen: ResumenReporte;
  maquinas: MaquinaReporte[];
  recaudos: RecaudoReporte[];
  graficos?: GraficoReporte[];
  estadisticas?: EstadisticasReporte;
  comparativas?: ComparativaReporte[];
}

export interface ResumenReporte {
  total_maquinas: number;
  maquinas_activas: number;
  total_recaudos: number;
  utilidad_total: number;
  recaudo_bruto_total: number;
  promedio_utilidad: number;
  mejor_maquina: string;
  peor_maquina: string;
  tendencia: 'ascendente' | 'descendente' | 'estable';
}

export interface MaquinaReporte {
  maquina_id: number;
  maquina_nombre: string;
  total_recaudos: number;
  utilidad_total: number;
  utilidad_promedio: number;
  utilidad_f: number;
  recaudo_bruto_total: number;
  mejor_recaudo: number;
  peor_recaudo: number;
  porcentaje_pago_promedio: number;
  ciclos_completados: number;
}

export interface RecaudoReporte {
  recaudo_id: number;
  maquina_nombre: string;
  fecha_recaudo: string;
  ciclo_numero: number;
  utilidad: number;
  recaudo_bruto: number;
  diferencia: number;
  porcentaje_pago: number;
}

export interface GraficoReporte {
  tipo: 'linea' | 'barra' | 'pie' | 'area';
  titulo: string;
  datos: any[];
  labels: string[];
  colores?: string[];
}

export interface EstadisticasReporte {
  mediana_utilidad: number;
  desviacion_estandar: number;
  coeficiente_variacion: number;
  rango_utilidad: {
    minimo: number;
    maximo: number;
  };
  percentiles: {
    p25: number;
    p50: number;
    p75: number;
    p90: number;
  };
}

export interface ComparativaReporte {
  periodo: string;
  total_recaudos: number;
  utilidad_total: number;
  promedio_utilidad: number;
  diferencia_porcentual: number;
  tendencia: 'mejora' | 'igual' | 'declive';
}

export interface FiltrosReporte {
  tipo_reporte?: TipoReporte;
  fecha_desde?: string;
  fecha_hasta?: string;
  usuario_id?: number;
  estado?: EstadoReporte;
  formato?: FormatoReporte;
  page?: number;
  per_page?: number;
  orden?: 'asc' | 'desc';
  orden_por?: 'fecha_generacion' | 'nombre' | 'utilidad_total';
}

export interface ReportePaginado {
  reportes: Reporte[];
  total: number;
  page: number;
  per_page: number;
  total_pages: number;
}

export interface ReporteSimple {
  id: number;
  tipo_reporte: TipoReporte;
  nombre: string;
  fecha_generacion: string;
  formato: FormatoReporte;
  estado: EstadoReporte;
}

export interface PreviewReporte {
  tipo_reporte: TipoReporte;
  fecha_inicio: string;
  fecha_fin: string;
  resumen_preliminar: ResumenReporte;
  cantidad_datos: {
    maquinas: number;
    recaudos: number;
  };
  disponible_para_generar: boolean;
  mensaje_advertencia?: string;
}

export interface ReporteGuardado {
  id: number;
  fecha_reporte: string;
  numero_recaudo: number;
  maquinas_tabla1: MaquinaReporte[];
  subtotal_tabla1: number;
  gasto_transporte_aplicado: number;
  total_tabla1: number;
  maquinas_tabla2: MaquinaReporte[];
  total_tabla2: number;
  total_general: number;
  gasto_energia_vigente: number;
  gasto_transporte_vigente: number;
  datos_completos: any;
  usuario_id: number;
  usuario_nombre?: string;
  fecha_generacion: string;
}

export interface ReportePreviewRequest {
  fecha_reporte: string;
  numero_recaudo: number;
  maquinas_tabla2_ids?: number[];
}

export interface ReportePreviewResponse {
  fecha_reporte: string;
  numero_recaudo: number;
  tabla1: {
    maquinas: MaquinaReporte[];
    subtotal: number;
    gasto_transporte: number;
    total: number;
  };
  tabla2: {
    maquinas: MaquinaReporte[];
    total: number;
  };
  total_general: number;
  gasto_energia_vigente: number;
  gasto_transporte_vigente: number;
  recaudos_incluidos: number;
}

export interface ReporteCreateRequest {
  fecha_reporte: string;
  numero_recaudo: number;
  maquinas_tabla2_ids?: number[];
}

export interface Configuracion {
  id: number;
  nombre: string;
  valor: number;
  descripcion: string;
  tipo: 'descuento' | 'general' | 'sistema';
  anio_vigencia: number;
  fecha_modificacion: string;
  usuario_modificacion_id: number;
}

export interface ConfiguracionUpdate {
  valor: number;
}

export interface ConfiguracionDescuentosUpdate {
  gasto_energia: number;
  gasto_transporte: number;
  anio: number;
}