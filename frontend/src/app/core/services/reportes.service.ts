// src/app/core/services/reportes.service.ts

import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { ApiService } from './api.service';
import { 
  ReporteGuardado,
  ReportePreviewRequest,
  ReportePreviewResponse,
  ReporteCreateRequest
} from '../../shared/models/reporte.model';

@Injectable({
  providedIn: 'root'
})
export class ReportesService {
  private apiService = inject(ApiService);
  private endpoint = '/reportes';

  // ==================== PREVIEW DEL REPORTE ====================
  
  generarPreview(data: ReportePreviewRequest): Observable<ReportePreviewResponse> {
    return this.apiService.post<ReportePreviewResponse>(`${this.endpoint}/preview`, data);
  }

  // ==================== CREAR Y GUARDAR REPORTE ====================
  
  crearReporte(data: ReporteCreateRequest): Observable<ReporteGuardado> {
    return this.apiService.post<ReporteGuardado>(this.endpoint, data);
  }

  // ==================== LISTAR REPORTES ====================
  
  getReportes(params?: {
    skip?: number;
    limit?: number;
    fecha_desde?: string;
    fecha_hasta?: string;
  }): Observable<ReporteGuardado[]> {
    return this.apiService.get<ReporteGuardado[]>(this.endpoint, params);
  }

  // ==================== OBTENER POR ID ====================
  
  getReporte(id: number): Observable<ReporteGuardado> {
    return this.apiService.get<ReporteGuardado>(`${this.endpoint}/${id}`);
  }

  // ==================== EXPORTAR PDF ====================
  
  exportarPDF(id: number): Observable<Blob> {
    return this.apiService.downloadFile(`${this.endpoint}/${id}/exportar-pdf`);
  }

  // ==================== EXPORTAR EXCEL ====================
  
  exportarExcel(id: number): Observable<Blob> {
    return this.apiService.downloadFile(`${this.endpoint}/${id}/exportar-excel`);
  }
}