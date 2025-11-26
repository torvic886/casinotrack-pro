// src/app/core/services/usuarios.service.ts

import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { ApiService } from './api.service';
import { 
  Usuario,
  UsuarioCreate,
  UsuarioUpdate,
  CambiarPasswordRequest
} from '../../shared/models/usuario.model';

@Injectable({
  providedIn: 'root'
})
export class UsuariosService {
  private apiService = inject(ApiService);
  private endpoint = '/usuarios';

  // ==================== LISTAR TODOS ====================
  
  getUsuarios(params?: {
    skip?: number;
    limit?: number;
    activos_solo?: boolean;
  }): Observable<Usuario[]> {
    return this.apiService.get<Usuario[]>(this.endpoint, params);
  }

  // ==================== OBTENER POR ID ====================
  
  getUsuario(id: number): Observable<Usuario> {
    return this.apiService.get<Usuario>(`${this.endpoint}/${id}`);
  }

  // ==================== CREAR ====================
  
  createUsuario(data: UsuarioCreate): Observable<Usuario> {
    return this.apiService.post<Usuario>(this.endpoint, data);
  }

  // ==================== ACTUALIZAR ====================
  
  updateUsuario(id: number, data: UsuarioUpdate): Observable<Usuario> {
    return this.apiService.put<Usuario>(`${this.endpoint}/${id}`, data);
  }

  // ==================== ELIMINAR ====================
  
  deleteUsuario(id: number): Observable<{ message: string }> {
    return this.apiService.delete<{ message: string }>(`${this.endpoint}/${id}`);
  }

  // ==================== CAMBIAR PASSWORD ====================
  
  cambiarPassword(data: CambiarPasswordRequest): Observable<{ message: string }> {
    return this.apiService.post<{ message: string }>(`${this.endpoint}/cambiar-password`, data);
  }
}