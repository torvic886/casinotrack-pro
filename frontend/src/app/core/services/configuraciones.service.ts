// src/app/core/services/configuraciones.service.ts

import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { ApiService } from './api.service';
import { 
  Configuracion,
  ConfiguracionUpdate,
  ConfiguracionDescuentosUpdate
} from '../../shared/models/reporte.model';

@Injectable({
  providedIn: 'root'
})
export class ConfiguracionesService {
  private apiService = inject(ApiService);
  private endpoint = '/configuraciones';

  // ==================== LISTAR TODAS ====================
  
  getConfiguraciones(): Observable<Configuracion[]> {
    return this.apiService.get<Configuracion[]>(this.endpoint);
  }

  // ==================== CONFIGURACIONES VIGENTES ====================
  
  getConfiguracionesVigentes(anio?: number): Observable<Configuracion[]> {
    return this.apiService.get<Configuracion[]>(`${this.endpoint}/vigentes`, { anio });
  }

  // ==================== OBTENER POR ID ====================
  
  getConfiguracion(id: number): Observable<Configuracion> {
    return this.apiService.get<Configuracion>(`${this.endpoint}/${id}`);
  }

  // ==================== ACTUALIZAR ====================
  
  updateConfiguracion(id: number, data: ConfiguracionUpdate): Observable<Configuracion> {
    return this.apiService.put<Configuracion>(`${this.endpoint}/${id}`, data);
  }

  // ==================== ACTUALIZAR DESCUENTOS ====================
  
  updateDescuentos(data: ConfiguracionDescuentosUpdate): Observable<any> {
    return this.apiService.put<any>(`${this.endpoint}/descuentos/actualizar`, data);
  }
}