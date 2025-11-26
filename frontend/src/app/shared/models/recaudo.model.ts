// src/app/shared/models/recaudo.model.ts

export interface Recaudo {
  id: number;
  maquina_id: number;
  maquina_nombre?: string;
  fecha_recaudo: string;
  numero_recaudo: number;
  contador_in_anterior: number;
  contador_out_anterior: number;
  diferencia_anterior: number;
  contador_in_actual: number;
  contador_out_actual: number;
  diferencia_actual: number;
  diferencia_incremental: number;
  utilidad_bruta: number;
  gasto_energia_aplicado: number;
  utilidad_neta: number;
  utilidad_f: number;
  utilidad_j: number;
  va_en_tabla2: boolean;
  usuario_id: number;
  usuario_nombre?: string;
  fecha_registro: string;
}

export interface RecaudoCalculoRequest {
  maquina_id: number;
  contador_in_actual: number;
  contador_out_actual: number;
  fecha_recaudo: string;
  va_en_tabla2?: boolean;
}

export interface RecaudoCalculoResponse {
  maquina_nombre: string;
  numero_recaudo: number;
  contador_in_anterior: number;
  contador_out_anterior: number;
  diferencia_anterior: number;
  contador_in_actual: number;
  contador_out_actual: number;
  diferencia_actual: number;
  diferencia_incremental: number;
  utilidad_bruta: number;
  gasto_energia_aplicado: number;
  utilidad_neta: number;
  utilidad_f: number;
  utilidad_j: number;
  puede_proceder: boolean;
  mensaje?: string;
  alertas?: string[];
}

export interface RecaudoCreateRequest {
  maquina_id: number;
  contador_in_actual: number;
  contador_out_actual: number;
  fecha_recaudo: string;
  va_en_tabla2?: boolean;
}