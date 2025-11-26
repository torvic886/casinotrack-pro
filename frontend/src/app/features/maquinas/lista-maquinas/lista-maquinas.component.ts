// src/app/features/maquinas/lista-maquinas/lista-maquinas.component.ts

import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { MaquinasService } from '@core/services/maquinas.service';
import { AuthService } from '@core/services/auth.service';
import { Maquina } from '@shared/models/maquina.model';
//import { ToastService } from '../../../shared/components/toast/toast.service';


@Component({
  selector: 'app-lista-maquinas',
  standalone: true,
  imports: [CommonModule, RouterLink, FormsModule],
  template: `
    <div class="space-y-6">
      
      <!-- HEADER -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">Máquinas</h1>
          <p class="mt-1 text-sm text-gray-600">
            Gestión de máquinas del casino
          </p>
        </div>
        @if (isAdmin()) {
          <a 
            routerLink="/maquinas/crear" 
            class="btn-primary"
          >
            <svg class="inline-block h-5 w-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
            </svg>
            Nueva Máquina
          </a>
        }
      </div>

      <!-- FILTROS Y BÚSQUEDA -->
      <div class="card">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          
          <!-- Búsqueda -->
          <div>
            <label class="label">Buscar por nombre</label>
            <input
              type="text"
              [(ngModel)]="searchTerm"
              (ngModelChange)="onSearch()"
              placeholder="Ej: Maquina 1"
              class="input"
            />
          </div>

          <!-- Filtro por estado -->
          <div>
            <label class="label">Estado del ciclo</label>
            <select
              [(ngModel)]="filtroEstado"
              (ngModelChange)="onFilterChange()"
              class="input"
            >
              <option value="">Todos</option>
              <option value="pendiente">Pendiente</option>
              <option value="en_progreso">En Progreso</option>
              <option value="completo">Completo</option>
            </select>
          </div>

          <!-- Filtro activas/inactivas -->
          <div>
            <label class="label">Mostrar</label>
            <select
              [(ngModel)]="filtroActivo"
              (ngModelChange)="onFilterChange()"
              class="input"
            >
              <option value="">Todas</option>
              <option value="true">Solo Activas</option>
              <option value="false">Solo Inactivas</option>
            </select>
          </div>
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

      <!-- TABLA -->
      @if (!isLoading()) {
        <div class="card overflow-hidden p-0">
          @if (maquinasFiltradas().length === 0) {
            <div class="text-center py-12">
              <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4" />
              </svg>
              <h3 class="mt-2 text-sm font-medium text-gray-900">No hay máquinas</h3>
              <p class="mt-1 text-sm text-gray-500">
                {{ searchTerm || filtroEstado || filtroActivo ? 'No se encontraron resultados con los filtros aplicados.' : 'Comienza creando una nueva máquina.' }}
              </p>
            </div>
          } @else {
            <div class="overflow-x-auto">
              <table class="table">
                <thead>
                  <tr>
                    <th>Nombre</th>
                    <th>Contador IN</th>
                    <th>Contador OUT</th>
                    <th>Diferencia</th>
                    <th>Recaudos</th>
                    <th>Estado Ciclo</th>
                    <th>Estado</th>
                    <th>Acciones</th>
                  </tr>
                </thead>
                <tbody>
                  @for (maquina of maquinasFiltradas(); track maquina.id) {
                    <tr>
                      <!-- Nombre -->
                      <td class="font-medium text-gray-900">
                        {{ maquina.nombre }}
                      </td>

                      <!-- Contador IN -->
                      <td class="text-gray-700">
                        {{ maquina.contador_in | number }}
                      </td>

                      <!-- Contador OUT -->
                      <td class="text-gray-700">
                        {{ maquina.contador_out | number }}
                      </td>

                      <!-- Diferencia -->
                      <td>
                        <span [class]="maquina.diferencia_actual >= 0 ? 'text-success-600 font-semibold' : 'text-danger-600 font-semibold'">
                          {{ maquina.diferencia_actual | number }}
                        </span>
                      </td>

                      <!-- Recaudos -->
                      <td>
                        <span class="font-medium">
                          {{ maquina.numero_recaudos }}/3
                        </span>
                      </td>

                      <!-- Estado Ciclo -->
                      <td>
                        @switch (maquina.estado_ciclo) {
                          @case ('pendiente') {
                            <span class="badge badge-warning">Pendiente</span>
                          }
                          @case ('en_progreso') {
                            <span class="badge badge-info">En Progreso</span>
                          }
                          @case ('completo') {
                            <span class="badge badge-danger">Completo</span>
                          }
                        }
                      </td>

                      <!-- Estado Activo -->
                      <td>
                        @if (maquina.activa) {
                          <span class="badge badge-success">Activa</span>
                        } @else {
                          <span class="badge bg-gray-100 text-gray-800">Inactiva</span>
                        }
                      </td>

                      <!-- Acciones -->
                      <td>
                        <div class="flex items-center space-x-2">
                          <a
                            [routerLink]="['/maquinas', maquina.id]"
                            class="text-primary-600 hover:text-primary-900"
                            title="Ver detalles"
                          >
                            <svg class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                            </svg>
                          </a>

                          @if (isAdmin()) {
                            <a
                              [routerLink]="['/maquinas', maquina.id, 'editar']"
                              class="text-warning-600 hover:text-warning-900"
                              title="Editar"
                            >
                              <svg class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                              </svg>
                            </a>

                            <button
                              (click)="confirmarEliminar(maquina)"
                              class="text-danger-600 hover:text-danger-900"
                              title="Eliminar"
                            >
                              <svg class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                              </svg>
                            </button>
                          }
                        </div>
                      </td>
                    </tr>
                  }
                </tbody>
              </table>
            </div>

            <!-- Resumen -->
            <div class="bg-gray-50 px-6 py-4 border-t border-gray-200">
              <p class="text-sm text-gray-700">
                Mostrando <span class="font-medium">{{ maquinasFiltradas().length }}</span> de 
                <span class="font-medium">{{ maquinas().length }}</span> máquinas
              </p>
            </div>
          }
        </div>
      }

      <!-- MODAL DE CONFIRMACIÓN -->
      @if (maquinaAEliminar()) {
        <div class="fixed inset-0 bg-gray-900 bg-opacity-50 z-50 flex items-center justify-center p-4">
          <div class="bg-white rounded-lg shadow-xl max-w-md w-full p-6 animate-fade-in">
            <div class="flex items-center mb-4">
              <div class="flex-shrink-0 h-10 w-10 rounded-full bg-danger-100 flex items-center justify-center">
                <svg class="h-6 w-6 text-danger-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
              </div>
              <h3 class="ml-3 text-lg font-medium text-gray-900">
                Confirmar Eliminación
              </h3>
            </div>
            <p class="text-sm text-gray-600 mb-6">
              ¿Está seguro que desea eliminar la máquina <strong>{{ maquinaAEliminar()!.nombre }}</strong>?
              Esta acción no se puede deshacer.
            </p>
            <div class="flex justify-end space-x-3">
              <button
                (click)="cancelarEliminar()"
                [disabled]="isDeleting()"
                class="btn-secondary"
              >
                Cancelar
              </button>
              <button
                (click)="eliminarMaquina()"
                [disabled]="isDeleting()"
                class="btn-danger"
              >
                @if (isDeleting()) {
                  <svg class="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                } @else {
                  Eliminar
                }
              </button>
            </div>
          </div>
        </div>
      }

    </div>
  `,
  styles: []
})
export class ListaMaquinasComponent implements OnInit {
  private maquinasService = inject(MaquinasService);
  private authService = inject(AuthService);
 // private toast = inject(ToastService);


  maquinas = signal<Maquina[]>([]);
  maquinasFiltradas = signal<Maquina[]>([]);
  isLoading = signal(true);
  
  searchTerm = '';
  filtroEstado = '';
  filtroActivo = '';

  maquinaAEliminar = signal<Maquina | null>(null);
  isDeleting = signal(false);

  ngOnInit(): void {
    this.cargarMaquinas();
  }

  cargarMaquinas(): void {
    this.isLoading.set(true);
    this.maquinasService.getMaquinas().subscribe({
      next: (data) => {
        this.maquinas.set(data);
        this.aplicarFiltros();
        this.isLoading.set(false);
      },
      error: (error) => {
        console.error('Error al cargar máquinas:', error);
        this.isLoading.set(false);
      }
    });
  }

  aplicarFiltros(): void {
    let resultado = this.maquinas();

    // Filtro por búsqueda
    if (this.searchTerm) {
      const term = this.searchTerm.toLowerCase();
      resultado = resultado.filter(m => 
        m.nombre.toLowerCase().includes(term)
      );
    }

    // Filtro por estado del ciclo
    if (this.filtroEstado) {
      resultado = resultado.filter(m => m.estado_ciclo === this.filtroEstado);
    }

    // Filtro por activo/inactivo
    if (this.filtroActivo === 'true') {
      resultado = resultado.filter(m => m.activa === true);
    } else if (this.filtroActivo === 'false') {
      resultado = resultado.filter(m => m.activa === false);
    }

    this.maquinasFiltradas.set(resultado);
  }

  onSearch(): void {
    this.aplicarFiltros();
  }

  onFilterChange(): void {
    this.aplicarFiltros();
  }

  confirmarEliminar(maquina: Maquina): void {
    this.maquinaAEliminar.set(maquina);
  }

  cancelarEliminar(): void {
    this.maquinaAEliminar.set(null);
  }

  eliminarMaquina(): void {
    const maquina = this.maquinaAEliminar();
    if (!maquina) return;

    this.isDeleting.set(true);
    this.maquinasService.deleteMaquina(maquina.id).subscribe({
      next: () => {
        // Remover de la lista
        this.maquinas.update(lista => lista.filter(m => m.id !== maquina.id));
        this.aplicarFiltros();
        this.isDeleting.set(false);
        this.maquinaAEliminar.set(null);
      },
      error: (error) => {
        console.error('Error al eliminar máquina:', error);
        //this.toast.showError(error.message || 'Error al eliminar la máquina');
        alert(error.message || 'Error al eliminar la máquina');
        this.isDeleting.set(false);
      }
    });
  }

  isAdmin(): boolean {
    return this.authService.isAdmin();
  }
}