// src/app/features/maquinas/detalle-maquina/detalle-maquina.component.ts

import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { MaquinasService } from '@core/services/maquinas.service';
import { AuthService } from '@core/services/auth.service';
import { EstadisticasMaquina } from '@shared/models/maquina.model';

@Component({
  selector: 'app-detalle-maquina',
  standalone: true,
  imports: [CommonModule, RouterLink],
  template: `
    <div class="space-y-6">
      <!-- HEADER -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">
            {{ estadisticas()?.maquina?.nombre || 'Cargando...' }}
          </h1>
          <p class="mt-1 text-sm text-gray-600">
            Información detallada y estadísticas de la máquina
          </p>
        </div>
        <div class="flex space-x-3">
          <a routerLink="/maquinas" class="btn-secondary">
            <svg class="inline-block h-5 w-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
            </svg>
            Volver
          </a>
          @if (isAdmin() && estadisticas()) {
            <a 
              [routerLink]="['/maquinas', estadisticas()!.maquina.id, 'editar']" 
              class="btn-primary"
            >
              <svg class="inline-block h-5 w-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
              </svg>
              Editar
            </a>
          }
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

      @if (!isLoading() && estadisticas(); as stats) {
        
        <!-- CARDS DE ESTADO -->
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          
          <!-- Estado -->
          <div class="card border-l-4" [class.border-success-500]="stats.maquina.activa" [class.border-gray-400]="!stats.maquina.activa">
            <p class="text-sm font-medium text-gray-600">Estado</p>
            @if (stats.maquina.activa) {
              <span class="mt-2 badge badge-success text-lg">Activa</span>
            } @else {
              <span class="mt-2 badge bg-gray-100 text-gray-800 text-lg">Inactiva</span>
            }
          </div>

          <!-- Ciclo -->
          <div class="card border-l-4" 
               [class.border-warning-500]="stats.maquina.estado_ciclo === 'pendiente'"
               [class.border-blue-500]="stats.maquina.estado_ciclo === 'en_progreso'"
               [class.border-danger-500]="stats.maquina.estado_ciclo === 'completo'">
            <p class="text-sm font-medium text-gray-600">Estado del Ciclo</p>
            <p class="mt-2 text-2xl font-bold text-gray-900">
              {{ stats.maquina.numero_recaudos }}/3
            </p>
            @switch (stats.maquina.estado_ciclo) {
              @case ('pendiente') {
                <span class="mt-1 badge badge-warning">Pendiente</span>
              }
              @case ('en_progreso') {
                <span class="mt-1 badge badge-info">En Progreso</span>
              }
              @case ('completo') {
                <span class="mt-1 badge badge-danger">Completo</span>
              }
            }
          </div>

          <!-- Total Recaudos -->
          <div class="card border-l-4 border-primary-500">
            <p class="text-sm font-medium text-gray-600">Total Recaudos</p>
            <p class="mt-2 text-2xl font-bold text-gray-900">
              {{ stats.total_recaudos }}
            </p>
            <p class="mt-1 text-xs text-gray-500">Registrados</p>
          </div>

          <!-- Ciclos Completos -->
          <div class="card border-l-4 border-success-500">
            <p class="text-sm font-medium text-gray-600">Ciclos Completos</p>
            <p class="mt-2 text-2xl font-bold text-gray-900">
              {{ stats.historial_ciclos }}
            </p>
            <p class="mt-1 text-xs text-gray-500">Finalizados</p>
          </div>
        </div>

        <!-- CONTADORES ACTUALES -->
        <div class="card">
          <h2 class="text-xl font-bold text-gray-900 mb-4">Contadores Actuales</h2>
          <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            
            <div class="text-center p-4 bg-blue-50 rounded-lg">
              <p class="text-sm text-gray-600 mb-2">Contador IN</p>
              <p class="text-3xl font-bold text-blue-600">
                {{ stats.maquina.contador_in | number }}
              </p>
            </div>

            <div class="text-center p-4 bg-orange-50 rounded-lg">
              <p class="text-sm text-gray-600 mb-2">Contador OUT</p>
              <p class="text-3xl font-bold text-orange-600">
                {{ stats.maquina.contador_out | number }}
              </p>
            </div>

            <div class="text-center p-4 rounded-lg"
                 [class.bg-success-50]="stats.maquina.diferencia_actual >= 0"
                 [class.bg-danger-50]="stats.maquina.diferencia_actual < 0">
              <p class="text-sm text-gray-600 mb-2">Diferencia Actual</p>
              <p class="text-3xl font-bold"
                 [class.text-success-600]="stats.maquina.diferencia_actual >= 0"
                 [class.text-danger-600]="stats.maquina.diferencia_actual < 0">
                {{ stats.maquina.diferencia_actual | number }}
              </p>
            </div>
          </div>

          <!-- Porcentaje de pago -->
          <div class="mt-6 p-4 bg-gray-50 rounded-lg">
            <div class="flex items-center justify-between mb-2">
              <span class="text-sm font-medium text-gray-700">Porcentaje de Pago</span>
              <span class="text-lg font-bold text-primary-600">
                {{ stats.maquina.porcentaje_pago | number:'1.2-2' }}%
              </span>
            </div>
            <div class="w-full bg-gray-200 rounded-full h-2">
              <div 
                class="bg-primary-600 h-2 rounded-full transition-all duration-500"
                [style.width.%]="stats.maquina.porcentaje_pago"
              ></div>
            </div>
          </div>
        </div>

        <!-- ESTADÍSTICAS DE UTILIDAD -->
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          
          <!-- Utilidades -->
          <div class="card">
            <h2 class="text-xl font-bold text-gray-900 mb-4">Estadísticas de Utilidad</h2>
            <div class="space-y-4">
              <div class="flex justify-between items-center pb-3 border-b">
                <span class="text-sm text-gray-600">Utilidad Total</span>
                <span class="text-lg font-bold text-success-600">
                  $ {{ stats.utilidad_total | number:'1.0-0' }}
                </span>
              </div>
              <div class="flex justify-between items-center pb-3 border-b">
                <span class="text-sm text-gray-600">Utilidad Promedio</span>
                <span class="text-lg font-bold text-primary-600">
                  $ {{ stats.utilidad_promedio | number:'1.0-0' }}
                </span>
              </div>
              <div class="flex justify-between items-center pb-3 border-b">
                <span class="text-sm text-gray-600">Mejor Recaudo</span>
                <span class="text-lg font-bold text-success-600">
                  $ {{ stats.mejor_recaudo | number:'1.0-0' }}
                </span>
              </div>
              <div class="flex justify-between items-center">
                <span class="text-sm text-gray-600">Peor Recaudo</span>
                <span class="text-lg font-bold text-danger-600">
                  $ {{ stats.peor_recaudo | number:'1.0-0' }}
                </span>
              </div>
            </div>
          </div>

          <!-- Información adicional -->
          <div class="card">
            <h2 class="text-xl font-bold text-gray-900 mb-4">Información General</h2>
            <div class="space-y-3">
              <div class="flex justify-between">
                <span class="text-sm text-gray-600">Fecha de Creación</span>
                <span class="text-sm font-medium text-gray-900">
                  {{ stats.maquina.fecha_creacion | date:'dd/MM/yyyy' }}
                </span>
              </div>
              <div class="flex justify-between">
                <span class="text-sm text-gray-600">Último Recaudo</span>
                <span class="text-sm font-medium text-gray-900">
                  {{ stats.maquina.fecha_ultimo_recaudo ? (stats.maquina.fecha_ultimo_recaudo | date:'dd/MM/yyyy') : 'Sin recaudos' }}
                </span>
              </div>
              <div class="flex justify-between">
                <span class="text-sm text-gray-600">Próximo Recaudo</span>
                <span class="text-sm font-medium text-primary-600">
                  #{{ stats.maquina.proximo_recaudo }}
                </span>
              </div>
              <div class="flex justify-between">
                <span class="text-sm text-gray-600">Requiere Reinicio</span>
                @if (stats.maquina.requiere_reinicio) {
                  <span class="badge badge-danger">SÍ</span>
                } @else {
                  <span class="badge badge-success">NO</span>
                }
              </div>
              <div class="flex justify-between">
                <span class="text-sm text-gray-600">Puede Recaudar</span>
                @if (stats.maquina.puede_recaudar) {
                  <span class="badge badge-success">SÍ</span>
                } @else {
                  <span class="badge badge-danger">NO</span>
                }
              </div>
            </div>

            <!-- Tendencia -->
            <div class="mt-6 p-4 rounded-lg"
                 [class.bg-success-50]="stats.tendencia === 'ascendente'"
                 [class.bg-gray-50]="stats.tendencia === 'estable'"
                 [class.bg-danger-50]="stats.tendencia === 'descendente'">
              <div class="flex items-center justify-between">
                <span class="text-sm font-medium text-gray-700">Tendencia</span>
                <div class="flex items-center">
                  @switch (stats.tendencia) {
                    @case ('ascendente') {
                      <svg class="h-5 w-5 text-success-600 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
                      </svg>
                      <span class="text-sm font-semibold text-success-600">Ascendente</span>
                    }
                    @case ('estable') {
                      <svg class="h-5 w-5 text-gray-600 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 12h14" />
                      </svg>
                      <span class="text-sm font-semibold text-gray-600">Estable</span>
                    }
                    @case ('descendente') {
                      <svg class="h-5 w-5 text-danger-600 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 17h8m0 0V9m0 8l-8-8-4 4-6-6" />
                      </svg>
                      <span class="text-sm font-semibold text-danger-600">Descendente</span>
                    }
                  }
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- ÚLTIMO RECAUDO -->
        @if (stats.ultimo_recaudo) {
          <div class="card bg-gradient-to-r from-primary-50 to-primary-100 border border-primary-200">
            <h2 class="text-xl font-bold text-gray-900 mb-4">Último Recaudo Registrado</h2>
            <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div>
                <p class="text-xs text-gray-600">Fecha</p>
                <p class="text-sm font-semibold text-gray-900">
                  {{ stats.ultimo_recaudo.fecha_recaudo | date:'dd/MM/yyyy' }}
                </p>
              </div>
              <div>
                <p class="text-xs text-gray-600">Número</p>
                <p class="text-sm font-semibold text-gray-900">
                  #{{ stats.ultimo_recaudo.numero_recaudo }}
                </p>
              </div>
              <div>
                <p class="text-xs text-gray-600">Diferencia Incremental</p>
                <p class="text-sm font-semibold text-gray-900">
                  {{ stats.ultimo_recaudo.diferencia_incremental | number }}
                </p>
              </div>
              <div>
                <p class="text-xs text-gray-600">Utilidad F</p>
                <p class="text-sm font-semibold text-success-600">
                  $ {{ stats.ultimo_recaudo.utilidad_f | number:'1.0-0' }}
                </p>
              </div>
            </div>
          </div>
        }

      }

    </div>
  `,
  styles: []
})
export class DetalleMaquinaComponent implements OnInit {
  private maquinasService = inject(MaquinasService);
  private authService = inject(AuthService);
  private route = inject(ActivatedRoute);

  estadisticas = signal<EstadisticasMaquina | null>(null);
  isLoading = signal(true);

  ngOnInit(): void {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    if (id) {
      this.cargarEstadisticas(id);
    }
  }

  cargarEstadisticas(id: number): void {
    this.maquinasService.getEstadisticas(id).subscribe({
      next: (data) => {
        this.estadisticas.set(data);
        this.isLoading.set(false);
      },
      error: (error) => {
        console.error('Error al cargar estadísticas:', error);
        this.isLoading.set(false);
      }
    });
  }

  isAdmin(): boolean {
    return this.authService.isAdmin();
  }
}