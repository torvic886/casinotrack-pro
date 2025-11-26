// src/app/features/dashboard/dashboard.component.ts

import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { AuthService } from '../../core/services/auth.service';
import { DashboardService } from '../../core/services/dashboard.service';
import { 
  ResumenDashboard,
  TopMaquina,
  GraficoRecaudo,
  Alerta 
} from '../../shared/models/dashboard.model';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterLink],
  template: `
    <div class="space-y-6">
      
      <!-- HEADER -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p class="mt-1 text-sm text-gray-600">
            Bienvenido de nuevo, <strong>{{ currentUser()?.nombre_completo }}</strong>
          </p>
        </div>
        <div class="text-sm text-gray-500">
          {{ currentDate | date:'fullDate':'':'es' }}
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

      @if (!isLoading() && resumen(); as res) {
        
        <!-- ALERTAS -->
        @if (alertas().length > 0) {
          <div class="space-y-3">
            @for (alerta of alertas(); track alerta.fecha) {
              <div 
                [class.alert-danger]="alerta.nivel === 'danger'"
                [class.alert-warning]="alerta.nivel === 'warning'"
                [class.alert-info]="alerta.nivel === 'info'"
              >
                <div class="flex items-start">
                  <svg class="h-5 w-5 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd" />
                  </svg>
                  <div class="ml-3 flex-1">
                    <p class="text-sm font-medium">{{ alerta.mensaje }}</p>
                    @if (alerta.maquina_nombre) {
                      <p class="text-xs mt-1 opacity-75">
                        Máquina: <a [routerLink]="['/maquinas', alerta.maquina_id]" class="underline">{{ alerta.maquina_nombre }}</a>
                      </p>
                    }
                  </div>
                </div>
              </div>
            }
          </div>
        }

        <!-- CARDS DE MÉTRICAS -->
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          
          <!-- Total Máquinas -->
          <div class="card border-l-4 border-primary-500">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-sm font-medium text-gray-600">Total Máquinas</p>
                <p class="mt-2 text-3xl font-bold text-gray-900">{{ res.total_maquinas }}</p>
              </div>
              <div class="p-3 bg-primary-100 rounded-full">
                <svg class="h-8 w-8 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
                </svg>
              </div>
            </div>
            <div class="mt-4 flex items-center text-sm">
              <span class="text-success-600 font-medium">● {{ res.maquinas_activas }}</span>
              <span class="text-gray-500 ml-2">Activas</span>
            </div>
          </div>

          <!-- Recaudos del Mes -->
          <div class="card border-l-4 border-success-500">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-sm font-medium text-gray-600">Recaudos del Mes</p>
                <p class="mt-2 text-3xl font-bold text-gray-900">{{ res.total_recaudos_mes }}</p>
              </div>
              <div class="p-3 bg-success-100 rounded-full">
                <svg class="h-8 w-8 text-success-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                </svg>
              </div>
            </div>
            <p class="mt-4 text-xs text-gray-500">
              Registrados en {{ currentDate | date:'MMMM':'':'es' }}
            </p>
          </div>

          <!-- Utilidad Total -->
          <div class="card border-l-4 border-warning-500">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-sm font-medium text-gray-600">Utilidad Total Mes</p>
                <p class="mt-2 text-2xl font-bold text-gray-900">
                  $ {{ res.utilidad_total_mes | number:'1.0-0' }}
                </p>
              </div>
              <div class="p-3 bg-warning-100 rounded-full">
                <svg class="h-8 w-8 text-warning-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
            </div>
            <p class="mt-4 text-xs text-gray-500">
              Promedio: $ {{ res.promedio_utilidad_maquina | number:'1.0-0' }}
            </p>
          </div>

          <!-- Requieren Reinicio -->
          <div class="card border-l-4 border-danger-500">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-sm font-medium text-gray-600">Requieren Reinicio</p>
                <p class="mt-2 text-3xl font-bold text-gray-900">
                  {{ res.maquinas_requieren_reinicio }}
                </p>
              </div>
              <div class="p-3 bg-danger-100 rounded-full">
                <svg class="h-8 w-8 text-danger-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
              </div>
            </div>
            <p class="mt-4 text-xs text-gray-500">
              Después de 3 recaudos
            </p>
          </div>
        </div>

        <!-- GRÁFICO Y TOP MÁQUINAS -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
          
          <!-- Gráfico de Recaudos (últimos 7 días) -->
          <div class="card">
            <h2 class="text-xl font-bold text-gray-900 mb-4">Recaudos Últimos 7 Días</h2>
            @if (graficoRecaudos().length > 0) {
              <div class="space-y-3">
                @for (dato of graficoRecaudos(); track dato.fecha) {
                  <div class="flex items-center">
                    <div class="w-24 text-xs text-gray-600">
                      {{ dato.fecha | date:'dd/MM' }}
                    </div>
                    <div class="flex-1">
                      <div class="flex items-center">
                        <div 
                          class="bg-primary-500 h-8 rounded transition-all"
                          [style.width.%]="calcularAnchoGrafico(dato.utilidad_total)"
                        ></div>
                        <span class="ml-3 text-sm font-medium text-gray-900">
                          $ {{ dato.utilidad_total | number:'1.0-0' }}
                        </span>
                      </div>
                      <p class="text-xs text-gray-500 mt-1">
                        {{ dato.total_recaudos }} recaudos
                      </p>
                    </div>
                  </div>
                }
              </div>
            } @else {
              <p class="text-sm text-gray-500 text-center py-8">
                No hay datos de recaudos en los últimos 7 días
              </p>
            }
          </div>

          <!-- Top Máquinas -->
          <div class="card">
            <h2 class="text-xl font-bold text-gray-900 mb-4">Top 5 Máquinas</h2>
            @if (topMaquinas().length > 0) {
              <div class="space-y-4">
                @for (maquina of topMaquinas(); track maquina.maquina_id; let i = $index) {
                  <div class="flex items-center">
                    <div class="flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center font-bold text-sm"
                         [class.bg-warning-500]="i === 0"
                         [class.text-white]="i === 0"
                         [class.bg-gray-200]="i > 0"
                         [class.text-gray-700]="i > 0">
                      {{ i + 1 }}
                    </div>
                    <div class="ml-3 flex-1">
                      <a 
                        [routerLink]="['/maquinas', maquina.maquina_id]"
                        class="text-sm font-medium text-gray-900 hover:text-primary-600"
                      >
                        {{ maquina.maquina_nombre }}
                      </a>
                      <div class="flex items-center space-x-4 text-xs text-gray-500 mt-1">
                        <span>{{ maquina.total_recaudos }} recaudos</span>
                        <span>Prom: $ {{ maquina.utilidad_promedio | number:'1.0-0' }}</span>
                      </div>
                    </div>
                    <div class="text-right">
                      <p class="text-sm font-bold text-success-600">
                        $ {{ maquina.utilidad_total | number:'1.0-0' }}
                      </p>
                    </div>
                  </div>
                }
              </div>
            } @else {
              <p class="text-sm text-gray-500 text-center py-8">
                No hay datos de máquinas disponibles
              </p>
            }
          </div>
        </div>

        <!-- ESTADO DE MÁQUINAS -->
        <div class="card">
          <h2 class="text-xl font-bold text-gray-900 mb-4">Estado de las Máquinas</h2>
          <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            
            <div class="text-center p-6 bg-warning-50 rounded-lg">
              <p class="text-sm text-gray-600 mb-2">Pendientes</p>
              <p class="text-4xl font-bold text-warning-600">{{ res.maquinas_pendientes }}</p>
              <p class="text-xs text-gray-500 mt-2">Sin recaudos</p>
            </div>

            <div class="text-center p-6 bg-blue-50 rounded-lg">
              <p class="text-sm text-gray-600 mb-2">En Progreso</p>
              <p class="text-4xl font-bold text-blue-600">{{ res.maquinas_en_progreso }}</p>
              <p class="text-xs text-gray-500 mt-2">1-2 recaudos</p>
            </div>

            <div class="text-center p-6 bg-danger-50 rounded-lg">
              <p class="text-sm text-gray-600 mb-2">Completas</p>
              <p class="text-4xl font-bold text-danger-600">{{ res.maquinas_requieren_reinicio }}</p>
              <p class="text-xs text-gray-500 mt-2">3 recaudos (requieren reinicio)</p>
            </div>
          </div>
        </div>

        <!-- ACCESOS RÁPIDOS -->
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          
          <a routerLink="/recaudos/registrar" class="card hover:shadow-lg transition-shadow cursor-pointer">
            <div class="flex items-center">
              <div class="p-3 bg-primary-100 rounded-lg">
                <svg class="h-6 w-6 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
                </svg>
              </div>
              <div class="ml-4">
                <h3 class="text-lg font-semibold text-gray-900">Registrar Recaudo</h3>
                <p class="text-sm text-gray-600">Nuevo registro</p>
              </div>
            </div>
          </a>

          <a routerLink="/reportes/generar" class="card hover:shadow-lg transition-shadow cursor-pointer">
            <div class="flex items-center">
              <div class="p-3 bg-success-100 rounded-lg">
                <svg class="h-6 w-6 text-success-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
              <div class="ml-4">
                <h3 class="text-lg font-semibold text-gray-900">Generar Reporte</h3>
                <p class="text-sm text-gray-600">PDF o Excel</p>
              </div>
            </div>
          </a>

          <a routerLink="/maquinas" class="card hover:shadow-lg transition-shadow cursor-pointer">
            <div class="flex items-center">
              <div class="p-3 bg-warning-100 rounded-lg">
                <svg class="h-6 w-6 text-warning-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
                </svg>
              </div>
              <div class="ml-4">
                <h3 class="text-lg font-semibold text-gray-900">Ver Máquinas</h3>
                <p class="text-sm text-gray-600">Gestionar máquinas</p>
              </div>
            </div>
          </a>
        </div>

      }

    </div>
  `,
  styles: []
})
export class DashboardComponent implements OnInit {
  private authService = inject(AuthService);
  private dashboardService = inject(DashboardService);
  
  currentUser = this.authService.currentUser;
  currentDate = new Date();

  isLoading = signal(true);
  resumen = signal<ResumenDashboard | null>(null);
  topMaquinas = signal<TopMaquina[]>([]);
  graficoRecaudos = signal<GraficoRecaudo[]>([]);
  alertas = signal<Alerta[]>([]);

  ngOnInit(): void {
    this.cargarDatos();
  }

  cargarDatos(): void {
    this.isLoading.set(true);

    // Cargar resumen
    this.dashboardService.getResumen().subscribe({
      next: (data) => {
        this.resumen.set(data);
        this.isLoading.set(false);
      },
      error: (error) => {
        console.error('Error al cargar resumen:', error);
        this.isLoading.set(false);
      }
    });

    // Cargar top máquinas
    this.dashboardService.getTopMaquinas({ limit: 5, orden: 'utilidad_total' }).subscribe({
      next: (data) => this.topMaquinas.set(data),
      error: (error) => console.error('Error al cargar top máquinas:', error)
    });

    // Cargar gráfico de recaudos
    this.dashboardService.getGraficoRecaudos({ dias: 7 }).subscribe({
      next: (data) => this.graficoRecaudos.set(data),
      error: (error) => console.error('Error al cargar gráfico:', error)
    });

    // Cargar alertas
    this.dashboardService.getAlertas().subscribe({
      next: (data) => this.alertas.set(data),
      error: (error) => console.error('Error al cargar alertas:', error)
    });
  }

  calcularAnchoGrafico(utilidad: number): number {
    const maxUtilidad = Math.max(...this.graficoRecaudos().map(d => d.utilidad_total), 1);
    return (utilidad / maxUtilidad) * 100;
  }
}