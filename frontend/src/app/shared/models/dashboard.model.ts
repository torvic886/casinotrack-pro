export interface ResumenDashboard {
  total_maquinas: number;
  maquinas_activas: number;
  maquinas_pendientes: number;
  maquinas_en_progreso: number;
  maquinas_requieren_reinicio: number;
  total_recaudos_mes: number;
  utilidad_total_mes: number;
  promedio_utilidad_maquina: number;
  fecha_ultimo_recaudo: string | null;
  proximo_recaudo_estimado: string | null;
}

export interface TopMaquina {
  maquina_id: number;
  maquina_nombre: string;
  total_recaudos: number;
  utilidad_promedio: number;
  utilidad_total: number;
  ultimo_recaudo: string | null;
}

export interface GraficoRecaudo {
  fecha: string;
  total_recaudos: number;
  utilidad_total: number;
  cantidad_maquinas: number;
}

export interface Alerta {
  tipo: 'bajo_rendimiento' | 'requiere_reinicio' | 'inactividad' | 'error';
  nivel: 'info' | 'warning' | 'danger';
  mensaje: string;
  maquina_id?: number;
  maquina_nombre?: string;
  fecha: string;
}

export interface ComparativaPeriodo {
  periodo: string;
  total_recaudos: number;
  utilidad_total: number;
  promedio_utilidad: number;
  maquinas_activas: number;
  mejor_maquina: string;
  peor_maquina: string;
}