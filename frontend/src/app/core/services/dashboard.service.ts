// src/app/core/services/dashboard.service.ts

import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { ApiService } from './api.service';
import { 
  ResumenDashboard,
  TopMaquina,
  GraficoRecaudo,
  Alerta,
  ComparativaPeriodo
} from '../../shared/models/dashboard.model';

@Injectable({
  providedIn: 'root'
})
export class DashboardService {
  private apiService = inject(ApiService);
  private endpoint = '/dashboard';

  // ==================== RESUMEN GENERAL ====================
  
  getResumen(): Observable<ResumenDashboard> {
    return this.apiService.get<ResumenDashboard>(`${this.endpoint}/resumen`);
  }

  // ==================== TOP MÁQUINAS ====================
  
  getTopMaquinas(params?: {
    limit?: number;
    orden?: 'utilidad_total' | 'utilidad_promedio' | 'total_recaudos';
  }): Observable<TopMaquina[]> {
    return this.apiService.get<TopMaquina[]>(`${this.endpoint}/top-maquinas`, params);
  }

  // ==================== GRÁFICO DE RECAUDOS ====================
  
  getGraficoRecaudos(params?: {
    dias?: number;
    fecha_desde?: string;
    fecha_hasta?: string;
  }): Observable<GraficoRecaudo[]> {
    return this.apiService.get<GraficoRecaudo[]>(`${this.endpoint}/grafico-recaudos`, params);
  }

  // ==================== ALERTAS ====================
  
  getAlertas(): Observable<Alerta[]> {
    return this.apiService.get<Alerta[]>(`${this.endpoint}/alertas`);
  }

  // ==================== COMPARATIVA DE PERÍODOS ====================
  
  getComparativaPeriodos(params?: {
    periodo?: 'semanal' | 'mensual' | 'trimestral';
  }): Observable<ComparativaPeriodo[]> {
    return this.apiService.get<ComparativaPeriodo[]>(`${this.endpoint}/comparativa-periodos`, params);
  }
}