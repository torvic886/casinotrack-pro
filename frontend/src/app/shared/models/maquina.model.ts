// src/app/shared/models/maquina.model.ts

export interface Maquina {
  id: number;
  nombre: string;
  contador_in: number;
  contador_out: number;
  diferencia_actual: number;
  numero_recaudos: number;
  estado_ciclo: 'pendiente' | 'en_progreso' | 'completo';
  proximo_recaudo: number;
  activa: boolean;
  fecha_creacion: string;
  fecha_ultimo_recaudo: string | null;
  requiere_reinicio: boolean;
  puede_recaudar: boolean;
  porcentaje_pago: number;
}

export interface MaquinaSimple {
  id: number;
  nombre: string;
  activa: boolean;
  estado_ciclo: string;
  numero_recaudos: number;
}

export interface MaquinaCreate {
  nombre: string;
}

export interface MaquinaUpdate {
  nombre?: string;
  activa?: boolean;
}

export interface EstadisticasMaquina {
  maquina: Maquina;
  total_recaudos: number;
  utilidad_promedio: number;
  utilidad_total: number;
  mejor_recaudo: number;
  peor_recaudo: number;
  tendencia: 'ascendente' | 'descendente' | 'estable';
  ultimo_recaudo: any | null;
  historial_ciclos: number;
}