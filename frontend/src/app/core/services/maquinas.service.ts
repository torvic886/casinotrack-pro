// src/app/features/maquinas/services/maquinas.service.ts

import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { ApiService } from '@core/services/api.service';
import { Maquina, MaquinaSimple, MaquinaCreate, MaquinaUpdate, EstadisticasMaquina } from '../../shared/models/maquina.model';
// '../../shared/models/maquina.model';

@Injectable({
  providedIn: 'root'
})
export class MaquinasService {
  private apiService = inject(ApiService);
  private endpoint = '/maquinas';

  // ==================== LISTAR TODAS ====================
  
  getMaquinas(params?: {
    skip?: number;
    limit?: number;
    activas_solo?: boolean;
  }): Observable<Maquina[]> {
    return this.apiService.get<Maquina[]>(this.endpoint, params);
  }

  // ==================== LISTAR SIMPLES ====================
  
  getMaquinasSimple(): Observable<MaquinaSimple[]> {
    return this.apiService.get<MaquinaSimple[]>(`${this.endpoint}/simple`);
  }

  // ==================== OBTENER POR ID ====================
  
  getMaquina(id: number): Observable<Maquina> {
    return this.apiService.get<Maquina>(`${this.endpoint}/${id}`);
  }

  // ==================== CREAR ====================
  
  createMaquina(data: MaquinaCreate): Observable<Maquina> {
    return this.apiService.post<Maquina>(this.endpoint, data);
  }

  // ==================== ACTUALIZAR ====================
  
  updateMaquina(id: number, data: MaquinaUpdate): Observable<Maquina> {
    return this.apiService.put<Maquina>(`${this.endpoint}/${id}`, data);
  }

  // ==================== ELIMINAR ====================
  
  deleteMaquina(id: number): Observable<{ message: string }> {
    return this.apiService.delete<{ message: string }>(`${this.endpoint}/${id}`);
  }

  // ==================== ESTADÍSTICAS ====================
  
  getEstadisticas(id: number): Observable<EstadisticasMaquina> {
    return this.apiService.get<EstadisticasMaquina>(`${this.endpoint}/${id}/estadisticas`);
  }

  // ==================== REINICIAR CONTADORES ====================
  
  reiniciarContadores(id: number): Observable<{ message: string }> {
    return this.apiService.post<{ message: string }>(`${this.endpoint}/${id}/reiniciar`, {});
  }
}