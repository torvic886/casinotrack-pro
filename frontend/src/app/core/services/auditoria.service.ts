// src/app/core/services/auditoria.service.ts

import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { ApiService } from './api.service';

export interface Auditoria {
  id: number;
  accion: string;
  usuario_id: number;
  usuario_nombre?: string;
  tabla_afectada: string;
  registro_afectado_id: number | null;
  datos_anteriores: any;
  datos_nuevos: any;
  ip_address: string;
  user_agent: string;
  timestamp: string;
}

@Injectable({
  providedIn: 'root'
})
export class AuditoriaService {
  private apiService = inject(ApiService);
  private endpoint = '/auditoria';

  // ==================== LISTAR AUDITORÍAS ====================
  
  getAuditorias(params?: {
    skip?: number;
    limit?: number;
    fecha_desde?: string;
    fecha_hasta?: string;
    usuario_id?: number;
    accion?: string;
    tabla_afectada?: string;
  }): Observable<Auditoria[]> {
    return this.apiService.get<Auditoria[]>(this.endpoint, params);
  }

  // ==================== OBTENER POR ID ====================
  
  getAuditoria(id: number): Observable<Auditoria> {
    return this.apiService.get<Auditoria>(`${this.endpoint}/${id}`);
  }

  // ==================== AUDITORÍAS POR USUARIO ====================
  
  getAuditoriasPorUsuario(usuarioId: number): Observable<Auditoria[]> {
    return this.apiService.get<Auditoria[]>(`${this.endpoint}/usuario/${usuarioId}`);
  }

  // ==================== ESTADÍSTICAS ====================
  
  getEstadisticas(): Observable<any> {
    return this.apiService.get<any>(`${this.endpoint}/estadisticas`);
  }
}