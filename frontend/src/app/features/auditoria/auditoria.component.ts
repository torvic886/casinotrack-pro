// src/app/features/auditoria/auditoria.component.ts

import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { AuditoriaService, Auditoria } from '../../core/services/auditoria.service';

@Component({
  selector: 'app-auditoria',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="space-y-6">
      
      <!-- HEADER -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">Auditoría del Sistema</h1>
          <p class="mt-1 text-sm text-gray-600">
            Registro de todas las acciones realizadas en el sistema
          </p>
        </div>
        <button
          (click)="cargarAuditorias()"
          class="btn-primary"
          [disabled]="isLoading()"
        >
          <svg class="inline-block h-5 w-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
          </svg>
          Actualizar
        </button>
      </div>

      <!-- FILTROS -->
      <div class="card">
        <h3 class="text-lg font-semibold text-gray-900 mb-4">Filtros</h3>
        <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
          
          <!-- Fecha Desde -->
          <div>
            <label class="label">Fecha Desde</label>
            <input
              type="date"
              [(ngModel)]="filtros.fecha_desde"
              (ngModelChange)="aplicarFiltros()"
              class="input"
            />
          </div>

          <!-- Fecha Hasta -->
          <div>
            <label class="label">Fecha Hasta</label>
            <input
              type="date"
              [(ngModel)]="filtros.fecha_hasta"
              (ngModelChange)="aplicarFiltros()"
              class="input"
            />
          </div>

          <!-- Acción -->
          <div>
            <label class="label">Acción</label>
            <select
              [(ngModel)]="filtros.accion"
              (ngModelChange)="aplicarFiltros()"
              class="input"
            >
              <option value="">Todas</option>
              <option value="login">Login</option>
              <option value="logout">Logout</option>
              <option value="crear_usuario">Crear Usuario</option>
              <option value="editar_usuario">Editar Usuario</option>
              <option value="eliminar_usuario">Eliminar Usuario</option>
              <option value="crear_maquina">Crear Máquina</option>
              <option value="editar_maquina">Editar Máquina</option>
              <option value="eliminar_maquina">Eliminar Máquina</option>
              <option value="registrar_recaudo">Registrar Recaudo</option>
              <option value="generar_reporte">Generar Reporte</option>
              <option value="modificar_configuracion">Modificar Configuración</option>
              <option value="reiniciar_contadores">Reiniciar Contadores</option>
            </select>
          </div>

          <!-- Tabla Afectada -->
          <div>
            <label class="label">Tabla</label>
            <select
              [(ngModel)]="filtros.tabla_afectada"
              (ngModelChange)="aplicarFiltros()"
              class="input"
            >
              <option value="">Todas</option>
              <option value="usuario">Usuarios</option>
              <option value="maquina">Máquinas</option>
              <option value="recaudo">Recaudos</option>
              <option value="reporte_guardado">Reportes</option>
              <option value="configuracion">Configuraciones</option>
              <option value="historial_contador">Historial Contadores</option>
            </select>
          </div>
        </div>

        <div class="mt-4 flex justify-end">
          <button
            (click)="limpiarFiltros()"
            class="btn-secondary btn-sm"
          >
            Limpiar Filtros
          </button>
        </div>
      </div>

      <!-- LOADING -->
      @if (isLoading()) {
        <div class="flex justify-center items-center py-12">
          <svg class="animate-spin h-10 w-10 text-primary-600" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
        </div>
      }

      <!-- TABLA DE AUDITORÍA -->
      @if (!isLoading()) {
        <div class="card overflow-hidden p-0">
          @if (auditoriasFiltradas().length === 0) {
            <div class="text-center py-12">
              <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              <h3 class="mt-2 text-sm font-medium text-gray-900">No hay registros</h3>
              <p class="mt-1 text-sm text-gray-500">
                No se encontraron registros de auditoría con los filtros aplicados
              </p>
            </div>
          } @else {
            <div class="overflow-x-auto">
              <table class="table">
                <thead>
                  <tr>
                    <th>Fecha/Hora</th>
                    <th>Usuario</th>
                    <th>Acción</th>
                    <th>Tabla</th>
                    <th>Registro ID</th>
                    <th>IP</th>
                    <th>Detalles</th>
                  </tr>
                </thead>
                <tbody>
                  @for (auditoria of auditoriasFiltradas(); track auditoria.id) {
                    <tr>
                      <!-- Fecha/Hora -->
                      <td class="whitespace-nowrap">
                        <div class="text-sm font-medium text-gray-900">
                          {{ auditoria.timestamp | date:'dd/MM/yyyy' }}
                        </div>
                        <div class="text-xs text-gray-500">
                          {{ auditoria.timestamp | date:'HH:mm:ss' }}
                        </div>
                      </td>

                      <!-- Usuario -->
                      <td>
                        <span class="text-sm font-medium text-gray-900">
                          {{ auditoria.usuario_nombre || 'Usuario #' + auditoria.usuario_id }}
                        </span>
                      </td>

                      <!-- Acción -->
                      <td>
                        <span 
                          class="badge"
                          [class.badge-success]="esAccionCrear(auditoria.accion)"
                          [class.badge-warning]="esAccionModificar(auditoria.accion)"
                          [class.badge-danger]="esAccionEliminar(auditoria.accion)"
                          [class.badge-info]="esAccionOtra(auditoria.accion)"
                        >
                          {{ formatearAccion(auditoria.accion) }}
                        </span>
                      </td>

                      <!-- Tabla -->
                      <td class="text-sm text-gray-700">
                        {{ formatearTabla(auditoria.tabla_afectada) }}
                      </td>

                      <!-- Registro ID -->
                      <td class="text-sm text-gray-700">
                        {{ auditoria.registro_afectado_id || '-' }}
                      </td>

                      <!-- IP -->
                      <td class="text-xs text-gray-500">
                        {{ auditoria.ip_address }}
                      </td>

                      <!-- Detalles -->
                      <td>
                        <button
                          (click)="verDetalles(auditoria)"
                          class="text-primary-600 hover:text-primary-900"
                          title="Ver detalles"
                        >
                          <svg class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                          </svg>
                        </button>
                      </td>
                    </tr>
                  }
                </tbody>
              </table>
            </div>

            <!-- Resumen -->
            <div class="bg-gray-50 px-6 py-4 border-t border-gray-200">
              <p class="text-sm text-gray-700">
                Mostrando <span class="font-medium">{{ auditoriasFiltradas().length }}</span> de 
                <span class="font-medium">{{ auditorias().length }}</span> registros
              </p>
            </div>
          }
        </div>
      }

      <!-- MODAL DE DETALLES -->
      @if (auditoriaSeleccionada()) {
        <div class="fixed inset-0 bg-gray-900 bg-opacity-50 z-50 flex items-center justify-center p-4">
          <div class="bg-white rounded-lg shadow-xl max-w-3xl w-full max-h-[80vh] overflow-y-auto">
            <div class="p-6">
              <div class="flex items-center justify-between mb-6">
                <h3 class="text-xl font-bold text-gray-900">Detalles de Auditoría</h3>
                <button
                  (click)="cerrarDetalles()"
                  class="text-gray-400 hover:text-gray-600"
                >
                  <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>

              @if (auditoriaSeleccionada(); as auditoria) {
                <div class="space-y-6">
                  
                  <!-- Información General -->
                  <div class="grid grid-cols-2 gap-4">
                    <div>
                      <p class="text-sm text-gray-600">Fecha y Hora</p>
                      <p class="font-medium text-gray-900">
                        {{ auditoria.timestamp | date:'dd/MM/yyyy HH:mm:ss' }}
                      </p>
                    </div>
                    <div>
                      <p class="text-sm text-gray-600">Usuario</p>
                      <p class="font-medium text-gray-900">
                        {{ auditoria.usuario_nombre || 'Usuario #' + auditoria.usuario_id }}
                      </p>
                    </div>
                    <div>
                      <p class="text-sm text-gray-600">Acción</p>
                      <p class="font-medium text-gray-900">
                        {{ formatearAccion(auditoria.accion) }}
                      </p>
                    </div>
                    <div>
                      <p class="text-sm text-gray-600">Tabla Afectada</p>
                      <p class="font-medium text-gray-900">
                        {{ formatearTabla(auditoria.tabla_afectada) }}
                      </p>
                    </div>
                    <div>
                      <p class="text-sm text-gray-600">Registro ID</p>
                      <p class="font-medium text-gray-900">
                        {{ auditoria.registro_afectado_id || 'N/A' }}
                      </p>
                    </div>
                    <div>
                      <p class="text-sm text-gray-600">IP</p>
                      <p class="font-medium text-gray-900">
                        {{ auditoria.ip_address }}
                      </p>
                    </div>
                  </div>

                  <!-- User Agent -->
                  <div>
                    <p class="text-sm text-gray-600 mb-1">Navegador</p>
                    <p class="text-xs text-gray-500 font-mono bg-gray-50 p-2 rounded">
                      {{ auditoria.user_agent }}
                    </p>
                  </div>

                  <!-- Datos Anteriores -->
                  @if (auditoria.datos_anteriores && Object.keys(auditoria.datos_anteriores).length > 0) {
                    <div>
                      <p class="text-sm font-semibold text-gray-900 mb-2">Datos Anteriores</p>
                      <pre class="text-xs bg-gray-50 p-4 rounded overflow-auto max-h-64">{{ auditoria.datos_anteriores | json }}</pre>
                    </div>
                  }

                  <!-- Datos Nuevos -->
                  @if (auditoria.datos_nuevos && Object.keys(auditoria.datos_nuevos).length > 0) {
                    <div>
                      <p class="text-sm font-semibold text-gray-900 mb-2">Datos Nuevos</p>
                      <pre class="text-xs bg-gray-50 p-4 rounded overflow-auto max-h-64">{{ auditoria.datos_nuevos | json }}</pre>
                    </div>
                  }

                </div>
              }

              <div class="mt-6 flex justify-end">
                <button
                  (click)="cerrarDetalles()"
                  class="btn-secondary"
                >
                  Cerrar
                </button>
              </div>
            </div>
          </div>
        </div>
      }

    </div>
  `,
  styles: []
})
export class AuditoriaComponent implements OnInit {
  private auditoriaService = inject(AuditoriaService);

  auditorias = signal<Auditoria[]>([]);
  auditoriasFiltradas = signal<Auditoria[]>([]);
  auditoriaSeleccionada = signal<Auditoria | null>(null);
  
  isLoading = signal(true);

  filtros = {
    fecha_desde: '',
    fecha_hasta: '',
    accion: '',
    tabla_afectada: ''
  };
Object: any;

  ngOnInit(): void {
    this.cargarAuditorias();
  }

  cargarAuditorias(): void {
    this.isLoading.set(true);
    
    const params: any = {};
    if (this.filtros.fecha_desde) params.fecha_desde = this.filtros.fecha_desde;
    if (this.filtros.fecha_hasta) params.fecha_hasta = this.filtros.fecha_hasta;
    if (this.filtros.accion) params.accion = this.filtros.accion;
    if (this.filtros.tabla_afectada) params.tabla_afectada = this.filtros.tabla_afectada;

    this.auditoriaService.getAuditorias(params).subscribe({
      next: (data) => {
        this.auditorias.set(data);
        this.aplicarFiltros();
        this.isLoading.set(false);
      },
      error: (error) => {
        console.error('Error al cargar auditorías:', error);
        this.isLoading.set(false);
      }
    });
  }

  aplicarFiltros(): void {
    let resultado = this.auditorias();

    if (this.filtros.fecha_desde) {
      resultado = resultado.filter(a => 
        a.timestamp >= this.filtros.fecha_desde
      );
    }

    if (this.filtros.fecha_hasta) {
      resultado = resultado.filter(a => 
        a.timestamp <= this.filtros.fecha_hasta + 'T23:59:59'
      );
    }

    if (this.filtros.accion) {
      resultado = resultado.filter(a => a.accion === this.filtros.accion);
    }

    if (this.filtros.tabla_afectada) {
      resultado = resultado.filter(a => a.tabla_afectada === this.filtros.tabla_afectada);
    }

    this.auditoriasFiltradas.set(resultado);
  }

  limpiarFiltros(): void {
    this.filtros = {
      fecha_desde: '',
      fecha_hasta: '',
      accion: '',
      tabla_afectada: ''
    };
    this.cargarAuditorias();
  }

  verDetalles(auditoria: Auditoria): void {
    this.auditoriaSeleccionada.set(auditoria);
  }

  cerrarDetalles(): void {
    this.auditoriaSeleccionada.set(null);
  }

  formatearAccion(accion: string): string {
    return accion
      .split('_')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
      .join(' ');
  }

  formatearTabla(tabla: string): string {
    const tablas: any = {
      'usuario': 'Usuarios',
      'maquina': 'Máquinas',
      'recaudo': 'Recaudos',
      'reporte_guardado': 'Reportes',
      'configuracion': 'Configuraciones',
      'historial_contador': 'Historial Contadores',
      'auditoria': 'Auditoría'
    };
    return tablas[tabla] || tabla;
  }

  esAccionCrear(accion: string): boolean {
    return accion.includes('crear') || accion.includes('registrar');
  }

  esAccionModificar(accion: string): boolean {
    return accion.includes('editar') || accion.includes('modificar') || accion.includes('actualizar');
  }

  esAccionEliminar(accion: string): boolean {
    return accion.includes('eliminar') || accion.includes('borrar');
  }

  esAccionOtra(accion: string): boolean {
    return !this.esAccionCrear(accion) && 
           !this.esAccionModificar(accion) && 
           !this.esAccionEliminar(accion);
  }
}