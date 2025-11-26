// src/app/features/recaudos/detalle-recaudo/detalle-recaudo.component.ts

import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { RecaudosService } from '../../../core/services/recaudos.service';
import { Recaudo } from '../../../shared/models/recaudo.model';

@Component({
  selector: 'app-detalle-recaudo',
  standalone: true,
  imports: [CommonModule, RouterLink],
  template: `
    <div class="space-y-6">
      
      <!-- HEADER -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">Detalle del Recaudo</h1>
          <p class="mt-1 text-sm text-gray-600">
            Información completa del recaudo registrado
          </p>
        </div>
        <a routerLink="/recaudos/historial" class="btn-secondary">
          <svg class="inline-block h-5 w-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
          Volver al Historial
        </a>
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

      @if (!isLoading() && recaudo(); as rec) {
        
        <!-- INFORMACIÓN GENERAL -->
        <div class="card">
          <h2 class="text-xl font-bold text-gray-900 mb-4">Información General</h2>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <p class="text-sm text-gray-600">Máquina</p>
              <p class="text-lg font-semibold text-gray-900">
                {{ rec.maquina_nombre || 'Máquina ' + rec.maquina_id }}
              </p>
            </div>
            <div>
              <p class="text-sm text-gray-600">Número de Recaudo</p>
              <span class="inline-block mt-1 badge badge-info text-lg">#{{ rec.numero_recaudo }}</span>
            </div>
            <div>
              <p class="text-sm text-gray-600">Fecha del Recaudo</p>
              <p class="text-lg font-semibold text-gray-900">
                {{ rec.fecha_recaudo | date:'fullDate' }}
              </p>
            </div>
            <div>
              <p class="text-sm text-gray-600">Ubicación en Reporte</p>
              @if (rec.va_en_tabla2) {
                <span class="inline-block mt-1 badge badge-warning text-lg">Tabla 2</span>
              } @else {
                <span class="inline-block mt-1 badge bg-gray-100 text-gray-800 text-lg">Tabla 1</span>
              }
            </div>
          </div>
        </div>

        <!-- CONTADORES -->
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          
          <!-- Contadores Anteriores -->
          <div class="card">
            <h2 class="text-xl font-bold text-gray-900 mb-4">Contadores Anteriores</h2>
            <div class="space-y-4">
              <div class="bg-blue-50 p-4 rounded-lg text-center">
                <p class="text-xs text-gray-600 mb-1">IN Anterior</p>
                <p class="text-3xl font-bold text-blue-600">
                  {{ rec.contador_in_anterior | number }}
                </p>
              </div>
              <div class="bg-orange-50 p-4 rounded-lg text-center">
                <p class="text-xs text-gray-600 mb-1">OUT Anterior</p>
                <p class="text-3xl font-bold text-orange-600">
                  {{ rec.contador_out_anterior | number }}
                </p>
              </div>
              <div class="bg-gray-50 p-4 rounded-lg text-center">
                <p class="text-xs text-gray-600 mb-1">Diferencia Anterior</p>
                <p class="text-3xl font-bold text-gray-900">
                  {{ rec.diferencia_anterior | number }}
                </p>
              </div>
            </div>
          </div>

          <!-- Contadores Actuales -->
          <div class="card">
            <h2 class="text-xl font-bold text-gray-900 mb-4">Contadores Actuales</h2>
            <div class="space-y-4">
              <div class="bg-blue-100 p-4 rounded-lg text-center">
                <p class="text-xs text-gray-600 mb-1">IN Actual</p>
                <p class="text-3xl font-bold text-blue-700">
                  {{ rec.contador_in_actual | number }}
                </p>
              </div>
              <div class="bg-orange-100 p-4 rounded-lg text-center">
                <p class="text-xs text-gray-600 mb-1">OUT Actual</p>
                <p class="text-3xl font-bold text-orange-700">
                  {{ rec.contador_out_actual | number }}
                </p>
              </div>
              <div class="bg-gray-100 p-4 rounded-lg text-center">
                <p class="text-xs text-gray-600 mb-1">Diferencia Actual</p>
                <p class="text-3xl font-bold text-gray-900">
                  {{ rec.diferencia_actual | number }}
                </p>
              </div>
            </div>
          </div>
        </div>

        <!-- CÁLCULOS DE UTILIDAD -->
        <div class="card bg-gradient-to-r from-success-50 to-success-100 border border-success-200">
          <h2 class="text-xl font-bold text-gray-900 mb-6">💰 Cálculos de Utilidad</h2>
          <div class="space-y-4">
            <div class="flex justify-between items-center pb-3 border-b border-success-200">
              <span class="text-gray-700">Diferencia Incremental</span>
              <span class="text-2xl font-bold text-primary-600">
                {{ rec.diferencia_incremental | number }}
              </span>
            </div>
            <div class="flex justify-between items-center pb-3 border-b border-success-200">
              <span class="text-gray-700">Utilidad Bruta (× 10)</span>
              <span class="text-2xl font-bold text-success-600">
                $ {{ rec.utilidad_bruta | number:'1.0-0' }}
              </span>
            </div>
            <div class="flex justify-between items-center pb-3 border-b border-success-200">
              <span class="text-gray-700">Gasto Energía</span>
              <span class="text-2xl font-bold text-danger-600">
                -$ {{ rec.gasto_energia_aplicado | number:'1.0-0' }}
              </span>
            </div>
            <div class="flex justify-between items-center pb-3 border-b-2 border-success-300">
              <span class="text-lg font-semibold text-gray-900">Utilidad Neta</span>
              <span class="text-3xl font-bold text-success-700">
                $ {{ rec.utilidad_neta | number:'1.0-0' }}
              </span>
            </div>
            <div class="grid grid-cols-2 gap-4 pt-2">
              <div class="bg-white p-4 rounded-lg text-center">
                <p class="text-sm text-gray-600 mb-2">Utilidad F (50%)</p>
                <p class="text-2xl font-bold text-success-600">
                  $ {{ rec.utilidad_f | number:'1.0-0' }}
                </p>
                <p class="text-xs text-gray-500 mt-1">Se muestra en reportes</p>
              </div>
              <div class="bg-white p-4 rounded-lg text-center">
                <p class="text-sm text-gray-600 mb-2">Utilidad J (50%)</p>
                <p class="text-2xl font-bold text-gray-600">
                  $ {{ rec.utilidad_j | number:'1.0-0' }}
                </p>
                <p class="text-xs text-gray-500 mt-1">Solo en base de datos</p>
              </div>
            </div>
          </div>
        </div>

        <!-- INFORMACIÓN DE REGISTRO -->
        <div class="card bg-gray-50">
          <h2 class="text-xl font-bold text-gray-900 mb-4">Información de Registro</h2>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
            <div>
              <span class="text-gray-600">Registrado por:</span>
              <span class="ml-2 font-medium text-gray-900">
                {{ rec.usuario_nombre || 'Usuario #' + rec.usuario_id }}
              </span>
            </div>
            <div>
              <span class="text-gray-600">Fecha de registro:</span>
              <span class="ml-2 font-medium text-gray-900">
                {{ rec.fecha_registro | date:'dd/MM/yyyy HH:mm' }}
              </span>
            </div>
          </div>
        </div>

      }

    </div>
  `,
  styles: []
})
export class DetalleRecaudoComponent implements OnInit {
  private recaudosService = inject(RecaudosService);
  private route = inject(ActivatedRoute);

  recaudo = signal<Recaudo | null>(null);
  isLoading = signal(true);

  ngOnInit(): void {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    if (id) {
      this.cargarRecaudo(id);
    }
  }

  cargarRecaudo(id: number): void {
    this.recaudosService.getRecaudo(id).subscribe({
      next: (data) => {
        this.recaudo.set(data);
        this.isLoading.set(false);
      },
      error: (error) => {
        console.error('Error al cargar recaudo:', error);
        this.isLoading.set(false);
      }
    });
  }
}