// src/app/features/recaudos/historial-recaudos/historial-recaudos.component.ts

import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { RecaudosService } from '../../../core/services/recaudos.service';
import { Recaudo } from '../../../shared/models/recaudo.model';

@Component({
  selector: 'app-historial-recaudos',
  standalone: true,
  imports: [CommonModule, RouterLink, FormsModule],
  template: `
    <div class="space-y-6">
      
      <!-- HEADER -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">Historial de Recaudos</h1>
          <p class="mt-1 text-sm text-gray-600">
            Consulta todos los recaudos registrados
          </p>
        </div>
        <a routerLink="/recaudos/registrar" class="btn-primary">
          <svg class="inline-block h-5 w-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
          </svg>
          Nuevo Recaudo
        </a>
      </div>

      <!-- FILTROS -->
      <div class="card">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label class="label">Fecha Desde</label>
            <input
              type="date"
              [(ngModel)]="fechaDesde"
              (ngModelChange)="aplicarFiltros()"
              class="input"
            />
          </div>
          <div>
            <label class="label">Fecha Hasta</label>
            <input
              type="date"
              [(ngModel)]="fechaHasta"
              (ngModelChange)="aplicarFiltros()"
              class="input"
            />
          </div>
          <div class="flex items-end">
            <button
              (click)="limpiarFiltros()"
              class="btn-secondary w-full"
            >
              Limpiar Filtros
            </button>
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
          @if (recaudosFiltrados().length === 0) {
            <div class="text-center py-12">
              <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
              <h3 class="mt-2 text-sm font-medium text-gray-900">No hay recaudos</h3>
              <p class="mt-1 text-sm text-gray-500">
                {{ fechaDesde || fechaHasta ? 'No se encontraron recaudos con los filtros aplicados.' : 'Comienza registrando un nuevo recaudo.' }}
              </p>
            </div>
          } @else {
            <div class="overflow-x-auto">
              <table class="table">
                <thead>
                  <tr>
                    <th>Fecha</th>
                    <th>Máquina</th>
                    <th>Recaudo #</th>
                    <th>Dif. Incremental</th>
                    <th>Utilidad Bruta</th>
                    <th>Utilidad F</th>
                    <th>Tabla</th>
                    <th>Acciones</th>
                  </tr>
                </thead>
                <tbody>
                  @for (recaudo of recaudosFiltrados(); track recaudo.id) {
                    <tr>
                      <td class="font-medium">
                        {{ recaudo.fecha_recaudo | date:'dd/MM/yyyy' }}
                      </td>
                      <td>{{ recaudo.maquina_nombre || 'Máquina ' + recaudo.maquina_id }}</td>
                      <td>
                        <span class="badge badge-info">#{{ recaudo.numero_recaudo }}</span>
                      </td>
                      <td class="font-semibold">
                        {{ recaudo.diferencia_incremental | number }}
                      </td>
                      <td class="text-success-600 font-semibold">
                        $ {{ recaudo.utilidad_bruta | number:'1.0-0' }}
                      </td>
                      <td class="text-primary-600 font-semibold">
                        $ {{ recaudo.utilidad_f | number:'1.0-0' }}
                      </td>
                      <td>
                        @if (recaudo.va_en_tabla2) {
                          <span class="badge badge-warning">Tabla 2</span>
                        } @else {
                          <span class="badge bg-gray-100 text-gray-800">Tabla 1</span>
                        }
                      </td>
                      <td>
                        <a
                          [routerLink]="['/recaudos', recaudo.id]"
                          class="text-primary-600 hover:text-primary-900"
                          title="Ver detalles"
                        >
                          <svg class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                          </svg>
                        </a>
                      </td>
                    </tr>
                  }
                </tbody>
              </table>
            </div>

            <!-- Resumen -->
            <div class="bg-gray-50 px-6 py-4 border-t border-gray-200">
              <div class="flex justify-between items-center">
                <p class="text-sm text-gray-700">
                  Mostrando <span class="font-medium">{{ recaudosFiltrados().length }}</span> de 
                  <span class="font-medium">{{ recaudos().length }}</span> recaudos
                </p>
                <div class="text-sm">
                  <span class="text-gray-600">Total Utilidad F: </span>
                  <span class="font-bold text-success-600">
                    $ {{ calcularTotalUtilidadF() | number:'1.0-0' }}
                  </span>
                </div>
              </div>
            </div>
          }
        </div>
      }

    </div>
  `,
  styles: []
})
export class HistorialRecaudosComponent implements OnInit {
  private recaudosService = inject(RecaudosService);

  recaudos = signal<Recaudo[]>([]);
  recaudosFiltrados = signal<Recaudo[]>([]);
  isLoading = signal(true);

  fechaDesde = '';
  fechaHasta = '';

  ngOnInit(): void {
    this.cargarRecaudos();
  }

  cargarRecaudos(): void {
    this.isLoading.set(true);
    this.recaudosService.getRecaudos().subscribe({
      next: (data) => {
        this.recaudos.set(data);
        this.aplicarFiltros();
        this.isLoading.set(false);
      },
      error: (error) => {
        console.error('Error al cargar recaudos:', error);
        this.isLoading.set(false);
      }
    });
  }

  aplicarFiltros(): void {
    let resultado = this.recaudos();

    if (this.fechaDesde) {
      resultado = resultado.filter(r => r.fecha_recaudo >= this.fechaDesde);
    }

    if (this.fechaHasta) {
      resultado = resultado.filter(r => r.fecha_recaudo <= this.fechaHasta);
    }

    this.recaudosFiltrados.set(resultado);
  }

  limpiarFiltros(): void {
    this.fechaDesde = '';
    this.fechaHasta = '';
    this.aplicarFiltros();
  }

  calcularTotalUtilidadF(): number {
    return this.recaudosFiltrados().reduce((sum, r) => sum + r.utilidad_f, 0);
  }
}