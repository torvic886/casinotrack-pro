// src/app/core/services/recaudos.service.ts

import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { ApiService } from './api.service';
import { 
  Recaudo, 
  RecaudoCalculoRequest, 
  RecaudoCalculoResponse,
  RecaudoCreateRequest 
} from '../../shared/models/recaudo.model';

@Injectable({
  providedIn: 'root'
})
export class RecaudosService {
  private apiService = inject(ApiService);
  private endpoint = '/recaudos';

  // ==================== CALCULAR RECAUDO (PREVIEW) ====================
  
  calcularRecaudo(data: RecaudoCalculoRequest): Observable<RecaudoCalculoResponse> {
    return this.apiService.post<RecaudoCalculoResponse>(`${this.endpoint}/calcular`, data);
  }

  // ==================== REGISTRAR RECAUDO ====================
  
  registrarRecaudo(data: RecaudoCreateRequest): Observable<Recaudo> {
    return this.apiService.post<Recaudo>(this.endpoint, data);
  }

  // ==================== LISTAR RECAUDOS ====================
  
  getRecaudos(params?: {
    skip?: number;
    limit?: number;
    fecha_desde?: string;
    fecha_hasta?: string;
  }): Observable<Recaudo[]> {
    return this.apiService.get<Recaudo[]>(this.endpoint, params);
  }

  // ==================== OBTENER POR ID ====================
  
  getRecaudo(id: number): Observable<Recaudo> {
    return this.apiService.get<Recaudo>(`${this.endpoint}/${id}`);
  }

  // ==================== RECAUDOS POR MÁQUINA ====================
  
  getRecaudosPorMaquina(maquinaId: number): Observable<Recaudo[]> {
    return this.apiService.get<Recaudo[]>(`${this.endpoint}/maquina/${maquinaId}/historial`);
  }

  // ==================== RECAUDOS POR FECHA ====================
  
  getRecaudosPorFecha(fecha: string): Observable<Recaudo[]> {
    return this.apiService.get<Recaudo[]>(`${this.endpoint}/fecha/${fecha}`);
  }
}