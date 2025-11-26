// src/app/core/services/chat-ia.service.ts

import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { ApiService } from './api.service';

export interface ChatRequest {
  pregunta: string;
  contexto_adicional?: any;
}

export interface ChatResponse {
  respuesta: string;
  metadata?: any;
}

export interface AnalisisMaquina {
  maquina_nombre: string;
  analisis: string;
  recomendaciones: string[];
  metricas_clave: any;
}

export interface MaquinaBajoRendimiento {
  maquina_id: number;
  maquina_nombre: string;
  utilidad_actual: number;
  utilidad_promedio: number;
  porcentaje_rendimiento: number;
  analisis: string;
  recomendaciones: string[];
}

export interface AnalisisTendencia {
  periodo: string;
  tendencia: string;
  prediccion: string;
  recomendaciones: string[];
  datos_historicos: any;
}

@Injectable({
  providedIn: 'root'
})
export class ChatIaService {
  private apiService = inject(ApiService);
  private endpoint = '/chat-ia';

  // ==================== CONSULTA GENERAL ====================
  
  consultarIA(data: ChatRequest): Observable<ChatResponse> {
    return this.apiService.post<ChatResponse>(`${this.endpoint}/consultar`, data);
  }

  // ==================== ANALIZAR MÁQUINA ====================
  
  analizarMaquina(nombreMaquina: string): Observable<AnalisisMaquina> {
    return this.apiService.post<AnalisisMaquina>(`${this.endpoint}/analizar-maquina/${nombreMaquina}`, {});
  }

  // ==================== DETECTAR BAJO RENDIMIENTO ====================
  
  detectarBajoRendimiento(): Observable<MaquinaBajoRendimiento[]> {
    return this.apiService.get<MaquinaBajoRendimiento[]>(`${this.endpoint}/detectar-bajo-rendimiento`);
  }

  // ==================== ANALIZAR TENDENCIA ====================
  
  analizarTendencia(params?: {
    periodo?: string;
    maquina_id?: number;
  }): Observable<AnalisisTendencia> {
    return this.apiService.get<AnalisisTendencia>(`${this.endpoint}/analizar-tendencia`, params);
  }

  // ==================== OBTENER CONTEXTO DEL SISTEMA ====================
  
  getContextoSistema(): Observable<any> {
    return this.apiService.get<any>(`${this.endpoint}/contexto-sistema`);
  }

  // ==================== TEST CONEXIÓN ====================
  
  testConexion(): Observable<any> {
    return this.apiService.get<any>(`${this.endpoint}/test-conexion`);
  }
}